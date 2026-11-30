"""Check that only corroborated native clock failures permit a whole-case retry."""

import importlib
from pathlib import Path

import pytest
import test_confirmed_profile as native_records
import test_main_study_runner as native_boundary

from ringdown_sr import assessment_publication as publication
from ringdown_sr import assessment_sources as sources
from ringdown_sr import confirmed_profile as profile
from ringdown_sr import confirmed_search as search
from ringdown_sr import main_study as study
from ringdown_sr.pilot import _write_json

boundary = native_boundary.boundary
run_package = search.run_confirmed_package


def guard():
    return publication.Consumption(publication.Deadline(120))


@pytest.fixture
def source(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    return importlib.import_module("main_study_resume_source")


@pytest.fixture
def clock_case(boundary, tmp_path, source, monkeypatch):
    """Use the original case, package preparation and transaction at a fake worker."""
    software = {**boundary.software, "source_sha256": {}}
    boundary.prepared.manifest["software"] = software
    provenance = {
        "git": {
            "available": True,
            "commit": software["software_commit"],
            "dirty": False,
            "changes": [],
        },
        "python_source_sha256": {},
        "project_file_sha256": {},
        "python_source_set_sha256": sources.sha256(sources.json_bytes({})),
    }
    monkeypatch.setattr(search, "run_confirmed_package", run_package)
    monkeypatch.setattr(search, "freeze_software", lambda consumed: software)
    monkeypatch.setattr(search, "_provenance", lambda: provenance)
    monkeypatch.setattr(profile.symbolic, "_provenance", lambda: provenance)
    case_id = next(iter(boundary.cases))
    root = tmp_path / case_id

    def clock_failure(worker, *, deadline):
        metadata = profile.read(worker, "metadata_initial.json")
        environment = native_records.python_environment()
        message = (
            source.CLOCK_ERROR
            + "\nStacktrace:\n @ Main.SearchBudgetClock SearchBudgetClock.jl:90"
        )
        metadata.update(
            phase="failed",
            failed_during="replay",
            error=message,
            fit_wall_seconds=0.001,
            worker_provenance=provenance,
            worker_adapter_source_sha256=metadata["adapter_source_sha256"],
            environment=environment,
            confirmed_blas_control=profile.checked_environment(environment)[1],
            julia_version=profile.tomllib.loads(
                (profile.ROOT / "julia/Manifest.toml").read_text()
            )["julia_version"],
            symbolic_regression_version="2.5.1",
        )
        _write_json(worker / "metadata.json", metadata)
        _write_json(worker / "native_runtime.json", native_records.native_runtime())
        _write_json(
            worker / "backend_sources.json",
            profile.native.configuration()["reviewed_backend_sources"],
        )
        _write_json(
            worker / "search_invocation.json", profile.native.invocation_record(1000)
        )
        (worker / "worker.log").write_text("juliacall." + message)
        raise ValueError("Unclassified worker failure or integrity violation.")

    monkeypatch.setattr(profile, "run_member", clock_failure)
    with pytest.raises(ValueError, match="Unclassified worker failure"):
        study._run_case(boundary.prepared, case_id, {}, root)
    worker = root / "symbolic/ordinary/member-01"
    gates = {
        "numerical_environment": profile.numerical_environment(
            profile.read(worker, "metadata.json"),
            native_records.native_runtime(),
            completed=False,
        )
    }
    return root, case_id, boundary.prepared, gates


def test_clock_abort_replays_preparation_and_freezes_original_bytes(clock_case, source):
    root, case_id, prepared, gates = clock_case
    before = study._tree_hashes(root)
    consumed = guard()
    evidence = source.validate_clock_abort(
        root, case_id, prepared, consumed, gates=gates
    )
    assert evidence["case_id"] == case_id and evidence["arm"] == "ordinary"
    assert evidence["member"] == 1 and evidence["fit_wall_seconds"] == 0.001
    assert evidence["case_call"]["status"] == "aborted"
    assert evidence["case_call"]["cpu_measurement_complete"] is False
    assert evidence["case_tree_sha256"] == sources.sha256(sources.json_bytes(before))
    assert study._tree_hashes(root) == before
    (root / "symbolic/ordinary/member-01/worker.log").write_text("edited later")
    with pytest.raises(ValueError, match="tree changed"):
        consumed.check()


@pytest.mark.parametrize(
    "change",
    [
        "clock",
        "log",
        "width",
        "invocation",
        "planned",
        "cost",
        "binding",
        "other_cpu",
        "backend_options.json",
        "search_state.jls",
        "search_options.jls",
    ],
)
def test_only_corroborated_clock_abort_is_eligible(clock_case, source, change):
    root, case_id, prepared, gates = clock_case
    package = root / "symbolic/ordinary"
    worker = package / "member-01"
    if change == "clock":
        m = profile.read(worker, "metadata.json")
        m["error"] = "PredictionVerificationError: reference_width_exceeds_bound"
        _write_json(worker / "metadata.json", m)
    elif change == "log":
        (worker / "worker.log").write_text("uncorroborated wrapper failure")
    elif change == "width":
        (worker / profile.WIDTH_MARKER).touch()
    elif change == "invocation":
        _write_json(
            worker / "search_invocation.json", profile.native.invocation_record(10)
        )
    elif change == "planned":
        _write_json(package / "member-02/metadata.json", {"phase": "fit"})
    elif change == "cost":
        path = study._call_path(root)
        _write_json(path, {**sources.read_json(path.read_bytes()), "wall_seconds": 0.0})
    elif change == "binding":
        _write_json(package / "prepared_bindings.json", {})
    elif change == "other_cpu":
        runtime = profile.read(worker, "native_runtime.json")
        runtime["cpu_models"] = ["different valid model"]
        profile.native.validate_runtime(runtime)
        _write_json(worker / "native_runtime.json", runtime)
    else:
        (worker / change).write_bytes(b"later replay output")
    with pytest.raises(ValueError):
        source.validate_clock_abort(root, case_id, prepared, guard(), gates=gates)
