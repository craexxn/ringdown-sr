"""Integration boundaries, interruption handling and replay without fitting PySR."""

import json
from pathlib import Path

import pytest

from ringdown_sr import assessment_sources as sources
from ringdown_sr import iteration_time as costs


@pytest.fixture
def runner(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    import run_window_comparison

    return run_window_comparison


def _costs(n=0):
    return dict.fromkeys(costs.COST_FIELDS, n)


def test_native_boundary_and_provenance(runner, monkeypatch, tmp_path):
    w = runner.work
    _, cases = runner.window_sources.prepare(technical=True)
    case = {**cases[0], "seeds": [1, 2, 3, 4]}
    arrays = w.native(case)
    assert set(arrays) == {"time_s", "observed", "covariance"}
    assert arrays["covariance"].shape == (205, 205)
    report = {
        "technical": False,
        "profile": w.search.PROFILE,
        "prediction_failure_policy": w.search.WIDTH_POLICY,
        "reference_width_members": [0],
        "window_width": True,
        "seeds": case["seeds"],
        "search_calls": 4,
        "input_fingerprints": w.search._fingerprints(arrays),
        "software": {"a": 2},
        "numerical_environment": {"b": 3},
        "package_status": "failed",
        "failure_reason": w.profile.WIDTH_REASON,
        "selected_member": None,
        "selected_candidate": None,
        "selected_candidate_path": None,
        "costs": _costs(1),
        "members": [{"status": w.profile.WIDTH_STATUS}] + [{"status": "completed"}] * 3,
    }
    directory = tmp_path / "completion"
    directory.mkdir()
    for member in range(1, 5):
        worker = tmp_path / f"member-{member:02d}"
        worker.mkdir()
        (worker / "worker.log").touch()
    (directory / "raw_checksums.json").write_bytes(b"{}")
    monkeypatch.setattr(w.search, "verify_confirmed_package", lambda _: report)

    def verify():
        (directory / w.publication.REPORT).write_bytes(sources.json_bytes(report))
        return w.package(
            clock=runner.work.WindowClock(120),
            path=tmp_path,
            case=case,
            software={"a": 2},
            environment={"b": 3},
            run=False,
        )

    record = verify()
    assert record["reason"] == w.profile.WIDTH_REASON and record["candidate"] is None
    assert record["search_calls"] == 4 and record["costs"] == _costs(1)
    for key, bad in [
        ("window_width", False),
        ("input_fingerprints", {}),
        ("seeds", [4, 3, 2, 1]),
        ("technical", True),
        ("software", {}),
        ("numerical_environment", {}),
        ("selected_candidate", {"tree": "replacement"}),
    ]:
        original = report[key]
        report[key] = bad
        with pytest.raises(ValueError):
            verify()
        report[key] = original
    (worker / "worker.log").write_bytes(
        b"Failed to precompile SymbolicRegressionPythonCallExt"
    )
    with pytest.raises(ValueError, match="PythonCall extension"):
        verify()


def test_clock_guard_and_nonprefix(runner, monkeypatch, tmp_path):
    offsets = [(1.0, 2.0), (3.0, 2.0)]
    monkeypatch.setattr(
        runner.work.WindowClock, "_offsets", lambda self: offsets.pop(0)
    )
    with pytest.raises(ValueError, match="clock difference"):
        runner.work.WindowClock(120).check()
    root = tmp_path / "slots"
    (root / "second").mkdir(parents=True)
    with pytest.raises(ValueError, match="prefix"):
        runner._prefix(root, ["first", "second"], write=True)


def test_publication_gate_and_interrupted_probe(runner, tmp_path, monkeypatch):
    out = tmp_path / "probes"
    monkeypatch.setattr(runner.work, "freeze", lambda _: {"software": {}})
    starts = []

    def probe(path, case, software, *, run, clock):
        if run:
            starts.append(case["case_id"])
            path.mkdir()
            (path / "sample").write_bytes(b"test")
        assert (path / "sample").read_bytes() == b"test"
        return {
            "search_calls": 1,
            "candidate": {},
            "costs": _costs(1),
            "reason": None,
            "status": "success",
            "numerical_environment": {"x": 1},
        }

    monkeypatch.setattr(runner.work, "probe", probe)
    monkeypatch.setattr(
        runner.window_assessment,
        "assess",
        lambda case, c, reason: {"case_id": case["case_id"]},
    )
    monkeypatch.setattr(
        runner.window_plots, "plot_files", lambda case, r: {"values.csv": b"data"}
    )
    result = runner.execute("technical", out)
    assert len(starts) == result["search_calls"] == 2
    before = {p: p.stat().st_mtime_ns for p in tmp_path.rglob("*")}
    assert runner.execute("verify-technical", out) == result
    assert {p: p.stat().st_mtime_ns for p in tmp_path.rglob("*")} == before
    out.with_suffix(".zip").unlink()
    assert runner.execute("technical", out) == result and len(starts) == 2
    plot = next((out / "final").rglob("values.csv"))
    plot.write_bytes(b"changed")
    with pytest.raises(ValueError, match="plots"):
        runner.execute("verify-technical", out)
    with pytest.raises(ValueError, match="historical paths"):
        runner.execute("run", tmp_path / "other", technical_output=out)
    incomplete = tmp_path / "unfinished"
    incomplete.mkdir()
    (incomplete / "registration.json").write_text("{}")
    with pytest.raises(ValueError, match="incomplete technical"):
        runner.execute("technical", incomplete)
    assert len(starts) == 2


def test_science_reuses_only_verified_attempts_and_keeps_failures(
    runner, tmp_path, monkeypatch
):
    """Simulate the complete case order, one interruption and one withheld new package."""
    ids = [f"case-{i:02}" for i in range(80)]
    short = {"costs": _costs(2)}
    cases = [
        {"case_id": cid, "arrays": {}, "short": short, "seeds": [i]}
        for i, cid in enumerate(ids)
    ]
    manifest = {
        "technical": False,
        "case_order": ids,
        "cases": {
            cid: {"arrays": {}, "seeds": [i], "short_sha256": runner._digest(short)}
            for i, cid in enumerate(ids)
        },
    }
    starts = []

    def package(path, *, run, case, **kwargs):
        cid = case["case_id"]
        completion = path / "completion"
        if run:
            starts.append(cid)
            path.mkdir()
            if len(starts) == 3:
                raise InterruptedError("Confirmed package interrupted by signal 2")
            completion.mkdir()
            (completion / runner.publication.REPORT).write_text("{}")
            (completion / "raw_checksums.json").write_text(cid)
        assert (completion / "raw_checksums.json").read_text() == cid
        failed = cid == ids[1]
        return {
            "costs": _costs(),
            "candidate": None if failed else {"case": cid},
            "status": "failed" if failed else "success",
            "reason": "width" if failed else None,
            "search_calls": 4,
        }

    monkeypatch.setattr(runner.work, "package", package)
    monkeypatch.setattr(
        runner.window_assessment,
        "assess",
        lambda case, c, reason: {"short": short, "error": reason},
    )
    monkeypatch.setattr(
        runner.window_assessment, "summarize", lambda records: {"count": len(records)}
    )

    class Operation:
        elapsed = 0.0

    def collect(write):
        guard = runner.publication.Consumption(runner.work.WindowClock(120))
        return runner._collect(
            tmp_path,
            {
                "runtime": {"software": {}},
                "inputs": manifest,
                "gate": {"numerical_environment": {"x": 1}},
            },
            cases,
            guard,
            Operation(),
            write=write,
        )

    with pytest.raises(InterruptedError):
        collect(True)
    checkpoint = tmp_path / "status.json"
    saved = checkpoint.read_bytes()
    assert json.loads(saved)["slots_checked"] == 2
    with monkeypatch.context() as m:

        def stop(*args, **kwargs):
            raise InterruptedError("Second interruption during replay")

        m.setattr(runner.work, "package", stop)
        with pytest.raises(InterruptedError, match="Second interruption"):
            collect(True)
    assert checkpoint.read_bytes() == saved
    slots = tmp_path / "slots"
    for cid in ids[1:3]:
        (slots / cid).rename(tmp_path / cid)
    with pytest.raises(ValueError, match="last confirmed prefix"):
        collect(True)
    assert checkpoint.read_bytes() == saved and len(starts) == 3
    for cid in ids[1:3]:
        (tmp_path / cid).rename(slots / cid)
    checkpoint.write_text(json.dumps({**json.loads(saved), "chain_sha256": "0" * 64}))
    with pytest.raises(ValueError, match="attempt chain"):
        collect(True)
    assert len(starts) == 3
    checkpoint.write_bytes(saved)
    complete = collect(True)
    assert starts == [*ids[:3], *ids[2:]]
    assert complete["search_calls"] == 320 and complete["successful_packages"] == 79
    assert complete["historical_package_costs"] == _costs(160)
    assert complete["records"][1]["error"] == "width"
    assert [a["outcome"] for a in complete["attempts"][ids[2]]] == [
        "interrupted",
        "completed",
    ]
    assert collect(False) == complete and len(starts) == 81
    assert json.loads((tmp_path / "status.json").read_text())["failed"] == 1
    cases[0]["seeds"] = [999]
    with pytest.raises(ValueError, match="seeds"):
        collect(True)
    assert len(starts) == 81


def test_innovation_crosscheck_retains_coupling_across_the_boundary(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    import numpy as np
    from check_window_innovations import differences

    index = np.arange(205)
    covariance = 0.05**2 * 0.65 ** np.abs(index[:, None] - index)
    residual = np.zeros(205)
    residual[102] = 1
    native = np.linalg.solve(np.linalg.cholesky(covariance), residual)
    candidate = {
        "prediction": [0.0] * 205,
        "native_whitened_residual": native,
        "loss": float(native @ native / 205),
    }
    result = differences(residual, candidate, 0.05)
    assert result["max_absolute_whitening_difference"] < 1e-13
    assert result["absolute_loss_difference"] < 1e-13
    native[103] = 0
    assert (
        differences(residual, candidate, 0.05)["max_absolute_whitening_difference"] > 10
    )
