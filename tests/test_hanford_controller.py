"""End-to-end H1 admission, retry and publication with simulated workers only."""

import json
from pathlib import Path

import numpy as np
import pytest

from ringdown_sr import assessment_sources as sources
from ringdown_sr import iteration_time as costs


@pytest.fixture
def runner(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    import run_hanford_case

    return run_hanford_case


def _costs():
    return dict.fromkeys(costs.COST_FIELDS, 0)


@pytest.mark.parametrize("arm", ["O", "E64"])
@pytest.mark.parametrize("n", [103, 205])
def test_native_boundary_and_withheld_report(runner, monkeypatch, tmp_path, arm, n):
    w = runner.work
    case = {
        "arm": arm,
        "n": n,
        "seeds": [1, 2, 3, 4],
        "arrays": {
            "time_s": np.arange(n) / 4096,
            "observed": np.ones(n),
            "truth": np.zeros(n),
            "covariance": np.eye(n),
        },
    }
    inputs = w.native(case)
    assert set(inputs) == {"time_s", "observed"} | (
        {"covariance"} if arm == "E64" else set()
    )
    assert all(not array.flags.writeable for array in inputs.values())
    report = {
        "technical": False,
        "profile": w.search.PROFILE,
        "prediction_failure_policy": w.search.WIDTH_POLICY,
        "reference_width_members": [0],
        "hanford_width": True,
        "seeds": case["seeds"],
        "search_calls": 4,
        "input_fingerprints": w.search._fingerprints(inputs),
        "software": {"a": 2},
        "numerical_environment": {"b": 3},
        "package_status": "failed",
        "failure_reason": w.profile.WIDTH_REASON,
        "selected_member": None,
        "selected_candidate": None,
        "selected_candidate_path": None,
        "costs": _costs(),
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
    seen = []

    def pretend(**kwargs):
        seen.append(kwargs)

    monkeypatch.setattr(w.search, "run_confirmed_package", pretend)

    def verify(run=False):
        (directory / w.publication.REPORT).write_bytes(sources.json_bytes(report))
        return w.package(
            clock=runner.WindowClock(120),
            path=tmp_path,
            case=case,
            software={"a": 2},
            environment={"b": 3},
            run=run,
        )

    result = verify(True)
    assert result["candidate"] is None and result["reference_width_members"] == [0]
    assert set(seen[0]) == set(inputs) | {
        "output",
        "seeds",
        "withhold_on_reference_width",
        "hanford_width",
    }
    assert seen[0]["hanford_width"] is seen[0]["withhold_on_reference_width"] is True
    for key, bad in [
        ("hanford_width", False),
        ("input_fingerprints", {}),
        ("search_calls", 3),
        ("numerical_environment", {}),
        ("seeds", [4, 3, 2, 1]),
        ("selected_member", 1),
        ("selected_candidate", {"tree": "replacement"}),
    ]:
        old = report[key]
        report[key] = bad
        with pytest.raises(ValueError):
            verify()
        report[key] = old
    assert len(seen) == 1
    (worker / "worker.log").write_bytes(
        b"Failed to precompile SymbolicRegressionPythonCallExt"
    )
    with pytest.raises(ValueError, match="PythonCall extension"):
        verify()


@pytest.fixture
def synthetic(runner, tmp_path, monkeypatch):
    """Use a dummy archive, a deterministic surrogate package and true disk receipts."""
    files = {
        "measurements": tmp_path / "example.zip",
        "development": tmp_path / "development.zip",
    }
    for key, p in files.items():
        p.write_text(key)
    probes, starts, reads = [], [], []

    def prepare(*, technical, **kwargs):
        reads.append(technical)
        cases = [
            {
                "case_id": f"ex-{i:02}",
                "arm": "O" if i % 2 == 0 else "E64",
                "arrays": {},
                "seeds": [i],
            }
            for i in range(8 if technical else 56)
        ]
        entries = {
            case["case_id"]: runner.hanford_inputs.fingerprint(case) for case in cases
        }
        return {
            "technical": technical,
            "case_order": list(entries),
            "cases": entries,
        }, cases

    def probe(path, case, software, *, run, clock):
        if run:
            probes.append(case["case_id"])
            path.mkdir()
            (path / "sample").write_text(case["case_id"])
        assert (path / "sample").read_text() == case["case_id"]
        return {
            "search_calls": 1,
            "candidate": {},
            "costs": _costs(),
            "reason": None,
            "status": "success",
            "numerical_environment": {"x": 1},
        }

    def package(path, *, run, case, **kwargs):
        cid = case["case_id"]
        assert path.name == case["arm"].lower()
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
        failed = cid == "ex-01"
        return {
            "costs": _costs(),
            "candidate": None if failed else {"case": cid},
            "status": "failed" if failed else "success",
            "reason": "width" if failed else None,
            "search_calls": 4,
        }

    monkeypatch.setattr(runner.work, "freeze", lambda *_: {"software": {}})
    monkeypatch.setattr(runner.hanford_inputs, "prepare", prepare)
    monkeypatch.setattr(runner.work, "probe", probe)
    monkeypatch.setattr(runner.work, "package", package)
    monkeypatch.setattr(
        runner.hanford_assessment,
        "assess",
        lambda case, c, reason: {"case_id": case["case_id"], "reason": reason},
    )
    monkeypatch.setattr(
        runner.hanford_assessment, "summarize", lambda records: {"count": len(records)}
    )
    monkeypatch.setattr(
        runner.hanford_plots, "plot_files", lambda case, r: {"values.csv": b"data"}
    )
    monkeypatch.setattr(
        runner.hanford_plots,
        "summary_files",
        lambda records: {"summary.csv": b"summary"},
    )
    return files, probes, starts, reads


def test_gate_rejects_missing_or_damaged_evidence_before_reserve(
    runner, tmp_path, synthetic
):
    files, probes, starts, reads = synthetic
    tech = tmp_path / "tech"
    output = tmp_path / "trial"
    with pytest.raises(ValueError, match="commit"):
        runner.execute("run", output, technical_output=tech, **files)
    evidence = runner.execute("technical", tech, **files)
    assert evidence["search_calls"] == len(probes) == 8
    before = {p: p.stat().st_mtime_ns for p in tmp_path.rglob("*")}
    assert runner.execute("verify-technical", tech, **files) == evidence
    assert before == {p: p.stat().st_mtime_ns for p in tmp_path.rglob("*")}
    tech.with_suffix(".zip").unlink()
    args = dict(files, technical_output=tech, execution_commit="1" * 40)
    with pytest.raises(FileNotFoundError):
        runner.execute("run", output, **args)
    assert runner.execute("technical", tech, **files) == evidence
    next((tech / "final").rglob("values.csv")).write_text("different")
    with pytest.raises(ValueError, match="plots"):
        runner.execute("run", output, **args)
    assert all(reads) and not starts and not output.exists() and len(probes) == 8


def test_resume_preserves_prefix_and_all_interrupted_attempts(
    runner, tmp_path, synthetic, monkeypatch
):
    files, probes, starts, _ = synthetic
    tech = tmp_path / "tech"
    output = tmp_path / "trial"
    runner.execute("technical", tech, **files)
    args = dict(files, technical_output=tech, execution_commit="1" * 40)
    with pytest.raises(InterruptedError):
        runner.execute("run", output, **args)
    checkpoint = output / "status.json"
    saved = checkpoint.read_bytes()
    assert json.loads(saved)["slots_checked"] == 2
    with monkeypatch.context() as patch:

        def stop(*args, **kwargs):
            raise InterruptedError("Stopped during replay")

        patch.setattr(runner.work, "package", stop)
        with pytest.raises(InterruptedError, match="during replay"):
            runner.execute("run", output, **args)
    assert checkpoint.read_bytes() == saved and len(starts) == 3
    checkpoint.write_text(json.dumps({**json.loads(saved), "chain_sha256": "0" * 64}))
    with pytest.raises(ValueError, match="attempt chain"):
        runner.execute("run", output, **args)
    assert len(starts) == 3
    checkpoint.write_bytes(saved)
    complete = runner.execute("run", output, **args)
    assert complete["search_calls"] == 224 and complete["successful_packages"] == 55
    data = json.loads((output / "final/results.json").read_text())
    assert data["records"][1]["reason"] == "width"
    assert [a["outcome"] for a in data["attempts"]["ex-02"]] == [
        "interrupted",
        "completed",
    ]
    assert starts == ["ex-00", "ex-01", "ex-02"] + [f"ex-{i:02}" for i in range(2, 56)]
    before = {p: p.stat().st_mtime_ns for p in tmp_path.rglob("*")}
    assert runner.execute("verify", output, **args) == complete
    assert before == {p: p.stat().st_mtime_ns for p in tmp_path.rglob("*")}
    assert len(starts) == 57 and len(probes) == 8
