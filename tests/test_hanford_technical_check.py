"""Known-answer and corruption checks for the independent H1 worker audit."""

import hashlib
import json
from pathlib import Path

import numpy as np
import pytest


@pytest.fixture
def audit(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    import check_hanford_technical

    return check_hanford_technical


def _write(path, value):
    path.write_text(json.dumps(value, allow_nan=False))


def _build(audit, root, *, unpaired=False):
    catalog, records = {}, []
    costs = {
        "worker_wall_seconds": 2.0,
        "adapter_call_wall_seconds": 3.0,
        "cpu_user_seconds": 1.5,
        "cpu_system_seconds": 0.1,
    }
    for cid, (f, n, arm) in audit.CELLS.items():
        directory = root / "slots" / cid
        directory.mkdir(parents=True)
        t = np.arange(205) / 4096
        h = np.exp(-t / {200: 0.004, 250: 0.006}[f]) * np.cos(2 * np.pi * f * t)
        y = (-3 * h)[:n]
        if unpaired and cid == "h1-00-f200-n103-E64":
            y[1] += 1
        arrays = {"time_s": t[:n], "observed": y}
        scale = np.ones(n)
        if arm == "E64":
            scale[1::2] = 4
            arrays["covariance"] = np.diag(scale)
        np.savez(directory / "inputs.npz", **arrays)
        identity = {
            "case_id": cid,
            "block": 0,
            "gps_second": 1260703630,
            "sample_in_second": 0,
            "n": n,
            "arm": arm,
            "frequency_hz": f,
            "reference_amplitude": -3,
        }
        catalog[cid] = {
            **identity,
            "seeds": [5],
            "arrays": {
                k: {"sha256": hashlib.sha256(a.tobytes()).hexdigest()}
                for k, a in arrays.items()
            },
        }
        _write(
            directory / "request.json",
            {"seed": 5, "technical": True, "budget": {"niterations": 10}},
        )
        _write(
            directory / "outcome.json",
            dict(**costs, returncode=0, timed_out=False, status="completed"),
        )
        _write(directory / "metadata.json", {"phase": "success", "fit_wall_seconds": 1})
        choices = [
            {
                "complexity": 1,
                "prediction": [0.0] * n,
                "residual": y.tolist(),
                "loss": float(np.mean(y**2 / scale)),
            },
            *(
                {
                    "complexity": k,
                    "prediction": y.tolist(),
                    "residual": [0.0] * n,
                    "loss": 0.0,
                }
                for k in (3, 2, 2)
            ),
        ]
        _write(
            directory / "result.json",
            {
                "candidates": choices,
                "selected_index": 2,
                "callback_calls_during_fit": 123,
            },
        )
        package = {
            "costs": {**costs, "fit_wall_seconds": 1, "callback_calls_during_fit": 123},
            "selected_index": 2,
        }
        records.append(dict(**identity, package=package, candidate=choices[2]))
    inputs = {"technical": True, "case_order": list(catalog), "cases": catalog}
    _write(
        root / "registration.json",
        {"format": audit.FORMAT, "gate": None, "inputs": inputs},
    )
    (root / "final").mkdir()
    report = {
        "format": audit.FORMAT + "-results",
        "technical": True,
        "registration_sha256": hashlib.sha256(
            (root / "registration.json").read_bytes()
        ).hexdigest(),
        "search_calls": 8,
        "successful_packages": 8,
        "records": records,
        "new_package_costs": {k: v * 8 for k, v in package["costs"].items()},
    }
    _write(root / "final/results.json", report)


def test_all_candidates_signed_fits_and_native_ties(audit, tmp_path):
    _build(audit, tmp_path)
    before = {p: p.stat().st_mtime_ns for p in tmp_path.rglob("*")}
    result = audit.check(tmp_path)
    assert before == {p: p.stat().st_mtime_ns for p in tmp_path.rglob("*")}
    assert result["candidate_count"] == 32 and result["zero_native_losses"] == 24
    assert result["max_relative_loss_difference"] < 1e-14
    assert result["max_absolute_reference_difference"] < 1e-14
    assert result["costs"]["callback_calls_during_fit"] == 984
    # Naive addition produces 0.7999999999999999 instead of the recorded 0.8.
    assert result["costs"]["cpu_system_seconds"] == 0.8
    # Deliberately change a nonselected loss. This discrepancy must be reported
    # without imposing another tolerance on the independent LU calculation.
    path = tmp_path / "slots/h1-00-f250-n205-E64/result.json"
    worker = json.loads(path.read_bytes())
    worker["candidates"][0]["loss"] += 1
    _write(path, worker)
    assert audit.check(tmp_path)["max_absolute_loss_difference"] == pytest.approx(1)
    worker["selected_index"] = 3
    _write(path, worker)
    with pytest.raises(ValueError, match="selection"):
        audit.check(tmp_path)


def test_unpaired_even_when_both_separate_hashes_match(audit, tmp_path):
    _build(audit, tmp_path, unpaired=True)
    with pytest.raises(ValueError, match="prefixes"):
        audit.check(tmp_path)


def test_disallow_science_and_mismatched_costs(audit, tmp_path):
    _write(
        tmp_path / "registration.json",
        {"format": audit.FORMAT, "gate": None, "inputs": {"technical": False}},
    )
    with pytest.raises(ValueError, match="eight H1"):
        audit.check(tmp_path)
    _build(audit, tmp_path)
    _write(
        tmp_path / "slots/h1-00-f200-n103-O/metadata.json",
        {"phase": "success", "fit_wall_seconds": 0.5},
    )
    with pytest.raises(ValueError, match="cost mismatch"):
        audit.check(tmp_path)
