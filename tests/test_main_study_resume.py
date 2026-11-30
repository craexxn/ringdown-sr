"""Exercise the continuation controller across two signals and a second interruption."""

import fcntl
import importlib
import os
from pathlib import Path

import pytest
import test_main_study_runner as native_boundary

from ringdown_sr import assessment_sources as sources
from ringdown_sr import main_study as study
from ringdown_sr.pilot import _write_json

boundary = native_boundary.boundary


@pytest.fixture
def controller(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    module = importlib.import_module("run_main_study_resume")
    monkeypatch.setattr(
        module,
        "validate_runtime",
        lambda: {
            "controller_commit": "2" * 40,
            "controller_file_sha256": {},
            "scientific_commit": "1" * 40,
        },
    )
    return module


def prepare_interrupted_source(root, setup, monkeypatch):
    source = importlib.import_module("main_study_resume_source")
    signal_id = study.SIGNALS[0]
    section = root / signal_id
    original_search = study.search.run_confirmed_package

    def clock_failure(*args, output, **kwargs):
        if (
            output.parent.parent.name == source.FAILED_CASE
            and output.name == "estimated_64s"
        ):
            output.mkdir(parents=True)
            (output / "worker.log").write_text(source.CLOCK_ERROR)
            raise ValueError("Unclassified worker failure or integrity violation.")
        return original_search(*args, output=output, **kwargs)

    with monkeypatch.context() as local:
        local.setattr(study.search, "run_confirmed_package", clock_failure)
        with pytest.raises(ValueError, match="Unclassified worker failure"):
            native_boundary.run(setup, section)
    _write_json(
        root / "workflow_state.json",
        {"status": "aborted", "software_commit": setup.software["software_commit"]},
    )
    ids = list(setup.prepared.cases)
    assert ids[24] == source.FAILED_CASE
    prefix = [
        [
            cid,
            native_boundary.read(section / "cases" / (cid + "-call.json"))[
                "source_report_sha256"
            ],
        ]
        for cid in ids[:24]
    ]
    monkeypatch.setattr(
        source, "PREFIX_SHA256", sources.sha256(sources.json_bytes(prefix))
    )
    monkeypatch.setattr(source, "SOURCE_COMMIT", setup.software["software_commit"])

    def check_native_failure(case_root, cid, prepared, guard, *, gates):
        assert prepared is setup.prepared and cid == source.FAILED_CASE
        assert gates["numerical_environment"] == setup.environment
        assert (
            study._read(case_root / "symbolic/estimated_64s/worker.log", guard)
            == source.CLOCK_ERROR.encode()
        )
        return {
            "arm": "estimated_64s",
            "member": 2,
            "case_id": cid,
            "fit_wall_seconds": source.ORIGINAL_FIT_SECONDS,
            "case_call": study._json(study._call_path(case_root), guard),
            "case_tree_sha256": sources.sha256(
                sources.json_bytes(study._hold_tree(case_root, guard))
            ),
        }

    monkeypatch.setattr(source, "validate_clock_abort", check_native_failure)
    return ids


def test_resume_keeps_prefix_costs_and_starts_a_fresh_case_after_another_interrupt(
    boundary, controller, monkeypatch, tmp_path, tmp_path_factory, capsys
):
    original = tmp_path
    destination = tmp_path_factory.mktemp("separate-study") / "continuation"
    ids = prepare_interrupted_source(original, boundary, monkeypatch)
    initial_bytes = study._tree_hashes(original)
    boundary.events.clear()
    original_search = study.search.run_confirmed_package
    interrupt = True

    def interrupt_second_signal(*args, output, **kwargs):
        if (
            interrupt
            and output.parent.parent.name == ids[40]
            and output.name == "known_covariance"
        ):
            raise InterruptedError("Main study interrupted by signal 15")
        return original_search(*args, output=output, **kwargs)

    monkeypatch.setattr(study.search, "run_confirmed_package", interrupt_second_signal)
    finished = []

    def record_final(
        output, prepared, receipt, cases, ledger, guard, *, verify_only=False
    ):
        guard.check()
        assert set(cases) == set(ids)
        for cid in ids:
            report, timing = cases[cid]
            assert report["case"]["id"] == timing["case_id"] == cid
            assert report["search_calls"] == 16
        assert list(receipt["completed_case_ids"]) == ids[:24]
        finished.append((verify_only, ledger))
        if not verify_only and not (output / "final").exists():
            (output / "final").mkdir()

    monkeypatch.setattr(controller, "finalize", record_final)

    controller.execute("status", original, destination)
    assert not destination.exists()
    with pytest.raises(InterruptedError, match="signal 15"):
        controller.execute("run", original, destination)
    assert [item[0] for item in boundary.events] == [
        cid for cid in ids[24:40] for _ in range(16)
    ] + [ids[40]] * 4
    assert not finished
    events_at_abort = boundary.events.copy()

    checkpoint = destination / "section-200.json"
    old_checkpoint = checkpoint.read_bytes()
    summary = sources.read_json(old_checkpoint)["summary"]
    assert summary["included_search_calls"] == 640 and "new_search_calls" not in summary
    registration_sha = sources.sha256((destination / "registration.json").read_bytes())
    second_sha = sources.sha256(
        sources.json_bytes(
            {
                "registration_sha256": registration_sha,
                "section_200_sha256": sources.sha256(old_checkpoint),
            }
        )
    )
    intents = sorted((destination / "attempts").glob("attempt-*/intent.json"))
    assert [native_boundary.read(path)["registration_sha256"] for path in intents] == [
        *([registration_sha] * 16),
        second_sha,
    ]
    old_attempts = study._tree_hashes(destination / "attempts")
    before_status = study._tree_hashes(destination)
    capsys.readouterr()
    controller.execute("status", original, destination)
    status = capsys.readouterr().out
    assert "abgebrochen" in status and "40/80" in status
    assert ids[40] in status and "Versuch 17" in status
    with pytest.raises(ValueError, match="incomplete"):
        controller.execute("verify", original, destination)
    assert study._tree_hashes(destination) == before_status

    checkpoint.write_text("{}\n")
    with pytest.raises(ValueError, match="attempt order or registration differs"):
        controller.execute("run", original, destination)
    assert boundary.events == events_at_abort
    assert study._tree_hashes(destination / "attempts") == old_attempts
    checkpoint.write_bytes(old_checkpoint)

    interrupt = False
    controller.execute("run", original, destination)
    assert [item[0] for item in boundary.events[len(events_at_abort) :]] == [
        cid for cid in ids[40:] for _ in range(16)
    ]
    assert len(boundary.events) == 56 * 16 + 4
    assert len(finished) == 1
    ledger = finished[0][1]
    assert list(ledger["reused_case_ids"]) == ids[:24]
    assert list(ledger["new_case_ids"]) == ids[24:]
    assert len(ledger["aborted_attempts"]) == 1
    failure = ledger["aborted_attempts"][0]
    assert failure["outcome"] == "interrupted"
    assert failure["case_id"] == ids[40]
    assert failure["case_call"]["status"] == "aborted"
    assert failure["case_call"]["wall_seconds"] > 0
    assert ledger["original_section_call"]["new_case_ids"] == ids[:24]
    assert ledger["original_aborted_case_call"]["case_id"] == ids[24]
    for i, signal in enumerate(study.SIGNALS):
        costs = ledger["section_budgets"][signal]
        original_wall = 0.0 if i else ledger["original_section_call"]["wall_seconds"]
        attempt_wall = sum(
            item["controller_timing"]["wall_seconds"]
            for item in ledger["attempts"]
            if boundary.prepared.cases[item["case_id"]]["signal_id"] == signal
        )
        assert costs["original_section_wall_seconds"] == original_wall
        assert costs["measured_attempt_wall_seconds"] == pytest.approx(attempt_wall)
        assert costs["unmeasured_attempt_reserved_seconds"] == 0
        assert costs["remaining_attempt_budget_seconds"] == pytest.approx(
            study.SECTION_SECONDS - study.VERIFY_SECONDS - original_wall - attempt_wall
        )

    completed_bytes = study._tree_hashes(destination)
    controller.execute("verify", original, destination)
    assert finished == [(False, ledger), (True, ledger)]
    assert study._tree_hashes(destination) == completed_bytes
    assert study._tree_hashes(original) == initial_bytes
    assert len(boundary.events) == 56 * 16 + 4

    continued_call = study._call_path(
        destination / "attempts" / "attempt-000001" / ids[24]
    )
    raw_call = continued_call.read_bytes()
    changed = native_boundary.read(continued_call)
    changed["wall_seconds"] += 1
    _write_json(continued_call, changed)
    tampered_bytes = study._tree_hashes(destination)
    with pytest.raises(ValueError, match="Sealed attempt originals changed"):
        controller.execute("verify", original, destination)
    assert study._tree_hashes(destination) == tampered_bytes
    continued_call.write_bytes(raw_call)

    original_call = original / study.SIGNALS[0] / "cases" / (ids[0] + "-call.json")
    damaged = native_boundary.read(original_call)
    damaged["source_report_sha256"] = "0" * 64
    _write_json(original_call, damaged)
    with pytest.raises(ValueError):
        controller.execute("verify", original, destination)
    assert study._tree_hashes(destination) == completed_bytes
    assert len(boundary.events) == 56 * 16 + 4


def test_registration_and_checkpoint_are_synced_in_publication_order(
    tmp_path, controller, monkeypatch
):
    destination = tmp_path / "new" / "continuation"
    events = []
    sync_directory = controller._fsync
    sync_file = os.fsync

    def observe_directory(path):
        sync_directory(path)
        events.append(("dir", path, sorted(p.name for p in path.iterdir())))

    def observe_file(fd):
        target = Path(os.readlink(f"/proc/self/fd/{fd}"))
        sync_file(fd)
        if target.is_file():
            assert target.parent == destination and target.name.startswith(".writing-")
            events.append(("file", target.read_bytes()))

    monkeypatch.setattr(controller, "_fsync", observe_directory)
    monkeypatch.setattr(os, "fsync", observe_file)
    controller._mkdir_durable(destination)
    controller._atomic(destination, "registration.json", {"evidence": "source"})
    controller._mkdir_durable(destination / "attempts")
    controller._atomic(destination, "section-200.json", {"evidence": "first section"})
    assert events == [
        ("dir", tmp_path, ["new"]),
        ("dir", tmp_path / "new", ["continuation"]),
        ("file", sources.json_bytes({"evidence": "source"})),
        ("dir", destination, ["registration.json"]),
        ("dir", destination, ["attempts", "registration.json"]),
        ("file", sources.json_bytes({"evidence": "first section"})),
        ("dir", destination, ["attempts", "registration.json", "section-200.json"]),
    ]


def test_interrupted_250_attempt_cannot_borrow_the_first_signals_unused_time(
    boundary, controller, monkeypatch, tmp_path, tmp_path_factory
):
    budget = importlib.import_module("main_study_resume_budget")
    # The fixed closeout reserve leaves 1000 s spare beyond one whole case.
    monkeypatch.setattr(study, "CASE_SECONDS", 10000)
    monkeypatch.setattr(study, "VERIFY_SECONDS", 1000)
    monkeypatch.setattr(study, "SECTION_SECONDS", 12000)
    original = tmp_path
    destination = tmp_path_factory.mktemp("small-section-budget") / "continuation"
    ids = prepare_interrupted_source(original, boundary, monkeypatch)
    boundary.events.clear()
    dispatch = study.search.run_confirmed_package
    record = budget.Measurement.record
    first_durations = []
    second_durations = []
    interrupted = False

    def interrupt(*args, output, **kwargs):
        nonlocal interrupted
        if output.parent.parent.name == ids[40] and output.name == "known_covariance":
            interrupted = True
            raise InterruptedError("Main study interrupted by signal 15")
        return dispatch(*args, output=output, **kwargs)

    def measured(meter, complete=True, *, cpu_complete=None):
        actual = record(meter, complete, cpu_complete=cpu_complete)
        if actual["scope"] == "case_attempt":
            if interrupted:
                actual["wall_seconds"] += 1800
                second_durations.append(actual["wall_seconds"])
            else:
                first_durations.append(actual["wall_seconds"])
        return actual

    monkeypatch.setattr(study.search, "run_confirmed_package", interrupt)
    monkeypatch.setattr(budget.Measurement, "record", measured)
    with pytest.raises(InterruptedError, match="signal 15"):
        controller.execute("run", original, destination)
    assert len(second_durations) == 1 and second_durations[0] >= 1800
    original_call = native_boundary.read(original / (study.SIGNALS[0] + "-call.json"))
    assert len(first_durations) == 16
    assert original_call["wall_seconds"] + sum(first_durations) < 1000
    calls = boundary.events.copy()
    assert len(calls) == 16 * 16 + 4
    assert [cid for cid, _, _ in calls[-4:]] == [ids[40]] * 4
    attempts = study._tree_hashes(destination / "attempts")

    with pytest.raises(TimeoutError, match=f"section budget.*{study.SIGNALS[1]}"):
        controller.execute("run", original, destination)
    assert boundary.events == calls
    assert study._tree_hashes(destination / "attempts") == attempts
    before_verification = study._tree_hashes(destination)
    with pytest.raises(ValueError, match="incomplete"):
        controller.execute("verify", original, destination)
    assert study._tree_hashes(destination) == before_verification
    assert boundary.events == calls


def test_source_and_output_locks_exclude_other_invocations_but_allow_status(
    tmp_path, controller, monkeypatch
):
    source, output = tmp_path / "original", tmp_path / "continuation"
    source.mkdir()
    output.mkdir()
    monkeypatch.setattr(
        controller, "load_source", lambda *_: pytest.fail("Replay during a locked run")
    )
    for locked_root in (source, output):
        fd = os.open(locked_root, os.O_RDONLY | os.O_DIRECTORY)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            controller.execute("status", source, output)
            for action in ("run", "verify"):
                with pytest.raises(ValueError, match="Another invocation"):
                    controller.execute(action, source, output)
        finally:
            os.close(fd)
    assert not list(source.iterdir()) and not list(output.iterdir())


def test_start_rejects_overlapping_redirected_and_occupied_directories(
    tmp_path, controller, monkeypatch
):
    source = tmp_path / "original"
    source.mkdir()
    monkeypatch.setattr(
        controller, "load_source", lambda *_: pytest.fail("Replay into unsafe output")
    )
    link = tmp_path / "alias"
    link.symlink_to(source, target_is_directory=True)
    for output in (source, source / "continuation", source.parent, link / "attempts"):
        with pytest.raises(ValueError):
            controller.execute("run", source, output)
    assert not list(source.iterdir())
    missing = tmp_path / "missing"
    with pytest.raises(FileNotFoundError):
        controller.execute("verify", source, missing)
    assert not missing.exists()
    occupied = tmp_path / "occupied"
    occupied.mkdir()
    (occupied / "previous.log").write_text("existing content")
    with pytest.raises(ValueError, match="Cannot adopt"):
        controller.execute("run", source, occupied)
    assert [p.name for p in occupied.iterdir()] == ["previous.log"]
    assert (occupied / "previous.log").read_text() == "existing content"
