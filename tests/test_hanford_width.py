"""H1-only N103/N205 O and E64 contracts, with real prediction and loss replay."""

import csv

import numpy as np
import pytest
from test_confirmed_search import reseal

from ringdown_sr import confirmed_profile as profile
from ringdown_sr import confirmed_search as search
from ringdown_sr.constant_diagnostic import backend_seed
from ringdown_sr.losses import CovarianceLoss
from ringdown_sr.pilot import _write_json

SEEDS = (5, 6, 7, 8)
WIDE = "exp(1.0) - exp(1.0)"


@pytest.fixture(params=[(103, False), (103, True), (205, False), (205, True)])
def inputs(request):
    n, weighted = request.param
    return {
        "time_s": np.arange(n) / 4096,
        "observed": np.ones(n),
        "covariance": 4 * np.eye(n) if weighted else None,
    }


def test_hanford_probe_binds_its_own_plan_grid_and_ten_iterations(tmp_path, inputs):
    out = tmp_path / "probe"
    profile.prepare_hanford_width_member(out, **inputs, seed=5, technical=True)
    request, arrays, manifest = profile.verify_prepared(out)
    assert request["format"] == profile.HANFORD_WIDTH_FORMAT
    assert request["budget"]["niterations"] == 10
    assert manifest["sources"][profile.HANFORD_PLAN] == profile.HANFORD_PLAN_SHA256
    assert profile.MAIN_PLAN not in manifest["sources"]
    assert profile.WINDOW_PLAN not in manifest["sources"]
    assert set(arrays) == {k for k, v in inputs.items() if v is not None}
    request["budget"]["niterations"] = 1000
    with pytest.raises(ValueError, match="budget"):
        profile.checked_request(request)

    # Rehashed input tampering must still fail at the last sample, including j=204.
    arrays["time_s"][-1] = np.nextafter(arrays["time_s"][-1], np.inf)
    np.savez(out / "inputs.npz", **arrays)
    manifest["files"]["inputs.npz"] = profile._sha256((out / "inputs.npz").read_bytes())
    manifest["input_fingerprints"] = search._fingerprints(arrays)
    _write_json(out / "prepared.json", manifest)
    with pytest.raises(ValueError, match="Hanford requires"):
        profile.verify_prepared(out)


@pytest.mark.parametrize(
    "changes",
    [
        {"hanford_width": 1},
        {"technical": True},
        {"window_width": True},
        {"withhold_on_reference_width": False},
        {"time_s": np.arange(205) / 4096 + 1e-10},
        {"time_s": np.arange(204) / 4096, "observed": np.ones(204), "covariance": None},
    ],
)
def test_incompatible_package_cannot_begin(tmp_path, monkeypatch, changes):
    monkeypatch.setattr(profile, "run_member", lambda *a, **k: pytest.fail("worker"))
    options = {
        "time_s": np.arange(205) / 4096,
        "observed": np.ones(205),
        "covariance": np.eye(205),
        "hanford_width": True,
        "withhold_on_reference_width": True,
    }
    with pytest.raises(ValueError, match="Hanford"):
        search.run_confirmed_package(
            **{**options, **changes}, seeds=SEEDS, output=tmp_path / "invalid"
        )
    assert not (tmp_path / "invalid").exists()


def _candidate(hooks, formula):
    """Both formulas are zero, with exact loss 1 for O or 1/4 for C = 4I."""
    t, y = hooks.arrays["time_s"], hooks.arrays["observed"]
    matrix = hooks.arrays.get("covariance")
    loss, objective, extra = 1.0, None, {}
    if matrix is not None:
        loss, objective = 0.25, CovarianceLoss(matrix)
        extra = {
            "covariance": matrix,
            "native_factor": matrix / 2,
            "native_whitened": y / 2,
        }
    tree = profile.equation_tree(formula)
    zeros = np.zeros_like(t)
    proof = hooks.prediction_replay(tree, t, zeros, zeros)
    scalar = hooks.loss_replay(
        y,
        zeros,
        zeros,
        loss,
        loss,
        loss,
        loss,
        objective,
        prediction_check=proof,
        **extra,
    )
    return {
        "tree": tree,
        "display_equation": formula,
        "complexity": profile._node_count(tree),
        "loss": loss,
        "python_loss": loss,
        "julia_reimport_loss": loss,
        "prediction": zeros.tolist(),
        "residual": y.tolist(),
        "prediction_replay": proof,
        "loss_replay": scalar,
        **hooks.candidate_fields(extra, loss),
    }


def _simulate(directory, *, deadline):
    """Stand in for the native invocation only. Exercise the real read-only verifier."""
    hooks = profile.WorkerHooks(directory)
    seed = hooks.request["seed"]
    rows = [_candidate(hooks, "0.0")]
    if seed == SEEDS[0]:
        rows.append(_candidate(hooks, WIDE))
    withheld = hooks.withheld_front(rows)
    status, filename = withheld or ("completed", "result.json")
    if "covariance" in hooks.arrays:
        np.savez(directory / "native_factor.npz", lower=hooks.arrays["covariance"] / 2)
    front = directory / "pysr/search"
    front.mkdir(parents=True)
    with (front / "hall_of_fame.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["Complexity", "Loss", "Equation"])
        writer.writerows(
            (r["complexity"], r["loss"], r["display_equation"]) for r in rows
        )
    _write_json(
        directory / filename,
        {
            "format": profile.symbolic.FORMAT,
            "evaluation_scope": "fitted_samples_only",
            "selection": "withheld"
            if withheld
            else "minimum_training_loss_then_complexity",
            "selected_index": None if withheld else 0,
            "candidates": rows,
            "rng": {"python_seed": seed, "backend_seed": backend_seed(seed)},
            "callback_calls_during_fit": 17,
            "timing_seconds": {"fit_including_jit_and_python_exports": 2.0},
        },
    )
    metadata = profile.read(directory, "metadata_initial.json")
    metadata.update(
        phase=profile.WIDTH_STATUS if withheld else "success",
        worker_provenance=metadata["provenance"],
        worker_adapter_source_sha256=metadata["adapter_source_sha256"],
        fit_wall_seconds=2.0,
    )
    _write_json(directory / "metadata.json", metadata)
    _write_json(directory / "native_runtime.json", {"fixture": True})
    _write_json(
        directory / "backend_sources.json",
        profile.native.configuration()["reviewed_backend_sources"],
    )
    _write_json(
        directory / "outcome.json",
        {
            "format": profile.HANFORD_WIDTH_FORMAT,
            "status": status,
            "returncode": 0,
            "timed_out": False,
            "worker_wall_seconds": 3.0,
            "adapter_call_wall_seconds": 3.0,
            "cpu_user_seconds": 2.0,
            "cpu_system_seconds": 0.25,
        },
    )
    _write_json(directory / "member_checksums.json", profile._inventory(directory))
    return profile.verify_member(directory)


def test_entire_hanford_package_withheld_and_replayed(tmp_path, monkeypatch, inputs):
    # Isolate native bookkeeping from the actual replay of the synthetic front.
    monkeypatch.setattr(
        search,
        "freeze_software",
        lambda _: {"software_commit": "a" * 40, "source_sha256": {}},
    )
    provenance = {
        "git": {"available": True, "commit": "a" * 40, "dirty": False, "changes": []},
        "python_source_sha256": {},
        "python_source_set_sha256": search.sources.sha256(
            search.sources.json_bytes({})
        ),
        "project_file_sha256": {},
    }
    monkeypatch.setattr(search, "_provenance", lambda: provenance)
    monkeypatch.setattr(
        profile.symbolic, "_initial_metadata", lambda: {"provenance": provenance}
    )
    monkeypatch.setattr(profile.native, "validate_runtime", lambda _: None)
    monkeypatch.setattr(
        profile,
        "numerical_environment",
        lambda *args, completed: {"verified": completed},
    )
    monkeypatch.setattr(
        profile, "_native_completion", lambda *args: {"callback_calls_during_fit": 17}
    )
    monkeypatch.setattr(profile, "run_member", _simulate)
    out = tmp_path / "package"
    search.run_confirmed_package(
        **inputs,
        seeds=SEEDS,
        output=out,
        withhold_on_reference_width=True,
        hanford_width=True,
    )
    report = search.verify_confirmed_package(out)
    assert report["hanford_width"] is True and "window_width" not in report
    assert report["reference_width_members"] == [0]
    assert report["package_status"] == "failed"
    assert report["selected_candidate"] is report["selected_member"] is None
    assert report["costs"]["callback_calls_during_fit"] == 4 * 17
    assert report["members"][0]["width_evidence"]["candidate_indices"] == [1]
    assert [r["seed"] for r in report["members"]] == list(SEEDS)
    for r in report["members"]:
        assert r["format"] == profile.HANFORD_WIDTH_FORMAT
        assert r["requested_iterations"] == 1000
    assert all(r["status"] == "completed" for r in report["members"][1:])

    preparation = profile.read(out, "preparation.json")
    del preparation["hanford_width"]
    _write_json(out / "preparation.json", preparation)
    reseal(out)
    with pytest.raises(ValueError, match="policy or budget"):
        search.verify_confirmed_package(out)

    # A retained width finding never excuses a contradicted last prediction.
    first = out / "member-01"
    saved = profile.read(first, profile.WIDTH_FRONT)
    saved["candidates"][1]["prediction"][-1] = 1.0
    _write_json(first / profile.WIDTH_FRONT, saved)
    _write_json(first / "member_checksums.json", profile._inventory(first))
    with pytest.raises(ValueError, match="wide enclosure"):
        profile.verify_member(first)
