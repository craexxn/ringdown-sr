"""Checks of the technical inventory and original evidence boundary."""

import hashlib
from pathlib import Path
from unittest.mock import Mock, call

import numpy as np
import pytest


@pytest.fixture
def windows(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    import window_sources

    return window_sources


def test_technical_inventory_without_historical_data(windows, monkeypatch):
    monkeypatch.setattr(
        windows, "_replay", lambda *args: pytest.fail("Historical replay")
    )
    manifest, cases = windows.prepare(technical=True)
    assert manifest["history"] is None
    assert manifest["seed_table_sha256"] == windows.inputs.SEEDS_SHA256
    assert manifest["case_order"] == [
        "signal_200_4ms-technical-ar1",
        "signal_250_6ms-technical-ar1",
    ]
    assert [c["case_id"] for c in cases] == manifest["case_order"]
    for case, seed, noise_seed, sigma in zip(
        cases,
        [159810800, 1270129815],
        [1429806109, 277587312],
        [0.05, float.fromhex("0x1.e67c7fb9465c8p-5")],
        strict=True,
    ):
        bound = manifest["cases"][case["case_id"]]
        assert bound["noise_seed"] == noise_seed
        assert bound["seeds"] == case["seeds"] == [seed]
        assert bound["short_sha256"] is case["short"] is None
        assert case["noise"] == "ar1"
        a = case["arrays"]
        assert bound["arrays"] == {
            k: windows.sources.fingerprint(v) for k, v in a.items()
        }
        assert not any(v.flags.writeable for v in a.values())
        assert a["covariance_true"].shape == (205, 205)
        noise = windows.verify_window_pairing.noise_window(
            noise_seed, 205, 0.65, sigma / 0.05
        )
        np.testing.assert_array_equal(a["noise"], noise)
        np.testing.assert_array_equal(a["observed"], a["signal"] + noise)
        np.testing.assert_array_equal(a["main_time_s"], a["full_time_s"][:1024])
        assert bound["arrays"]["full_time_s"]["sha256"] == windows.grid.FULL_SHA256
        for axis, n in (("main", 1024), ("support", 1024), ("endpoint", 2)):
            assert a[f"{axis}_time_s"].shape == a[f"{axis}_truth"].shape == (n,)


def test_disjoint_modes(windows, tmp_path):
    with pytest.raises(ValueError, match="five historical"):
        windows.prepare(technical=True, source=tmp_path)
    with pytest.raises(ValueError, match="five historical"):
        windows.prepare(technical=False, source=tmp_path)
    with pytest.raises(ValueError, match="five historical"):
        windows.prepare(technical=1)


def test_audit_covers_every_row_and_order(windows, monkeypatch):
    rows = [{"case": i, "digest": "a"} for i in range(80)]
    expected = "case,digest\n" + "".join(f"{i},a\n" for i in range(80))
    monkeypatch.setattr(
        windows, "BLOCKS_SHA256", hashlib.sha256(expected.encode()).hexdigest()
    )
    windows._check_audit(rows)
    for wrong in (rows[::-1], rows[:-1], [*rows[:-1], {"case": 79, "digest": "b"}]):
        with pytest.raises(ValueError, match=r"blocks\.csv"):
            windows._check_audit(wrong)


def test_replay_checks_all_revisions_and_transfer_members(
    windows, tmp_path, monkeypatch
):
    science, source, continuation, original, controller, matrix = (
        tmp_path / name
        for name in (
            "science",
            "science/results/002",
            "continuation",
            "original",
            "controller",
            "matrix",
        )
    )
    for path in (source, continuation, original, controller, matrix):
        path.mkdir(parents=True)
    plan = {"id": 1}
    bindings = {"plan_sha256": windows._digest(plan)}
    execution = {"source": 2}
    payload = [{"id": 3}, {"execution": execution}, {"plan": plan}, bindings, execution]
    members = {}
    for name, value in zip(windows.MEMBERS, payload, strict=True):
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(windows.sources.json_bytes(value))
        members[name] = windows._digest(value)
    monkeypatch.setattr(windows, "MEMBERS", members)
    checkout, files, run = Mock(), Mock(), Mock()
    monkeypatch.setattr(windows.legacy, "_git", lambda *args: str(science).encode())
    monkeypatch.setattr(windows.legacy, "_checkout", checkout)
    monkeypatch.setattr(windows.legacy, "_file_digests", files)
    monkeypatch.setattr(windows.subprocess, "run", run)
    for name in ("UV_PROJECT_ENVIRONMENT", "PYTHONPATH", "PYTHON_JULIACALL_PROJECT"):
        monkeypatch.setenv(name, "new-checkout")
    args = source, continuation, original, controller, matrix
    assert windows._replay(*args) == (payload[0], payload[1], plan, bindings)
    assert checkout.call_args_list == 2 * [
        call(science, windows.legacy.SCIENCE),
        call(original, windows.legacy.CONTINUATION),
        call(controller, windows.MATRIX_COMMIT),
    ]
    assert files.call_count == 2
    run.assert_called_once()
    (cmd,) = run.call_args.args
    assert cmd == [
        "bash",
        controller / windows.WRAPPER,
        "verify",
        "--source",
        source,
        "--continuation",
        continuation,
        "--original-controller",
        original,
        "--output",
        matrix,
    ]
    opts = run.call_args.kwargs
    assert opts["cwd"] == science and opts["check"]
    assert "new-checkout" not in opts["env"].values()

    # Even successful subprocess completion cannot mask a changed input file.
    for name in members:
        path = tmp_path / name
        saved = path.read_bytes()
        run.side_effect = lambda *a, file=path, **k: file.write_bytes(
            file.read_bytes() + b"\n"
        )
        with pytest.raises(ValueError, match="transfer SHA-256"):
            windows._replay(*args)
        run.reset_mock()
        with pytest.raises(ValueError, match="transfer SHA-256"):
            windows._replay(*args)
        run.assert_not_called()
        path.write_bytes(saved)

    path = matrix / "inputs.json"
    target = path.rename(tmp_path / "elsewhere.json")
    path.symlink_to(target)
    with pytest.raises(ValueError, match="redirected"):
        windows._replay(*args)
    run.assert_not_called()
