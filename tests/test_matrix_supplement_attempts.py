"""Verify durable supplementary slot receipts and fail-closed restart behavior."""

import importlib
from pathlib import Path
from types import SimpleNamespace

import pytest

from ringdown_sr import assessment_publication as pub
from ringdown_sr import assessment_sources as sources
from ringdown_sr import main_study as study


@pytest.fixture
def slot(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    module = importlib.import_module("matrix_supplement_attempts")
    root = tmp_path / "slots" / "test"
    item = SimpleNamespace(
        module=module,
        root=root,
        error=None,
        status="success",
        calls=0,
        checks=0,
        binding="5" * 64,
        condition="estimated_512s",
    )

    def evaluate(path, *, run):
        if item.status == "not_run":
            assert not path.exists()
            return {"status": "not_run", "costs": dict.fromkeys(study.COST_FIELDS, 0.0)}
        if run:
            item.calls += 1
            path.mkdir()
            if item.error:
                study._write_exclusive(
                    path / "run_state.json",
                    {
                        "status": "aborted",
                        "error": f"{type(item.error).__name__}: {item.error}",
                    },
                )
                raise item.error
            (path / "completion").mkdir()
            (path / "completion" / "raw_checksums.json").write_text("worker data")
            study._write_exclusive(
                path / "completion" / pub.REPORT, {"status": "completed"}
            )
            study._write_exclusive(path / "run_state.json", {"status": "completed"})
        else:
            item.checks += 1
        data = (path / "completion" / "raw_checksums.json").read_text()
        return {
            "status": item.status,
            "data": data,
            "costs": dict.fromkeys(study.COST_FIELDS, 0.0),
        }

    item.evaluate = evaluate
    item.process = lambda write: module.process_slot(
        root,
        item.binding,
        item.condition,
        item.evaluate,
        write=write,
        clock=pub.Deadline(90),
    )
    item.first = root / "attempts/attempt-000001"
    item.leaf = item.first / "symbolic" / item.condition
    return item


@pytest.mark.parametrize("outcome", ["success", "failed", "not_run"])
def test_closed_scientific_outcome_replays_without_fresh_search(slot, outcome):
    slot.status = outcome
    record, entries = slot.process(True)
    assert record["status"] == outcome
    assert len(entries) == 1
    assert entries[0]["outcome"] == "completed"
    assert entries[0]["controller_timing"]["wall_seconds"] >= 0
    initial = study._tree_hashes(slot.root)
    assert slot.process(False) == (record, entries)
    assert slot.process(True) == (record, entries)
    assert study._tree_hashes(slot.root) == initial
    assert slot.calls == int(outcome != "not_run")


def test_operational_abort_is_a_separate_manual_attempt(slot):
    slot.error = InterruptedError("Confirmed package interrupted by signal 15")
    with pytest.raises(InterruptedError):
        slot.process(True)
    original = study._tree_hashes(slot.first)
    with pytest.raises(ValueError, match="incomplete"):
        slot.process(False)
    slot.error = None
    record, ledger = slot.process(True)
    assert slot.calls == 2 and record["status"] == "success"
    assert [row["outcome"] for row in ledger] == ["interrupted", "completed"]
    assert ledger[0]["controller_timing"]["cpu_measurement_complete"] is False
    assert study._tree_hashes(slot.first) == original
    assert slot.process(False)[1] == ledger
    (slot.root / "attempts/attempt-000002/intent.json").write_bytes(
        (slot.first / "intent.json").read_bytes()
    )
    with pytest.raises(ValueError, match="identity or predecessor"):
        slot.process(True)
    assert slot.calls == 2


def test_clock_or_unknown_failure_blocks_reexecution(slot):
    slot.error = ValueError("Unclassified worker failure or integrity violation.")
    with pytest.raises(ValueError, match="integrity violation"):
        slot.process(True)
    slot.error = None
    with pytest.raises(ValueError, match="Unclassified supplementary attempt failure"):
        slot.process(True)
    assert slot.calls == 1


def test_reboot_records_unmeasured_partial_but_checks_nested_worker_error(
    slot, monkeypatch
):
    slot.error = InterruptedError("Confirmed package interrupted by signal 2")
    with pytest.raises(InterruptedError):
        slot.process(True)
    (slot.first / "end.json").unlink()
    with pytest.raises(ValueError, match="No verifiable operational interruption"):
        slot.process(True)
    monkeypatch.setattr(
        slot.module, "_boot_id", lambda: "6245c67f-2cbc-4cda-9a05-578bf189e23a"
    )
    meta = slot.leaf / "member-01/metadata.json"
    meta.parent.mkdir()
    study._write_exclusive(
        meta, {"phase": "failed", "error": "Changed fitted evidence"}
    )
    with pytest.raises(ValueError, match="Unclassified partial worker error"):
        slot.process(True)
    meta.unlink()
    slot.error = None
    _, entries = slot.process(True)
    assert [r["outcome"] for r in entries] == ["unclean_shutdown", "completed"]
    assert entries[0]["controller_timing"] is None
    assert slot.process(False)[1] == entries
    assert slot.calls == 2


def test_abort_after_release_recovers_only_a_verified_outcome(slot):
    evaluate = slot.evaluate

    def interrupt(path, *, run):
        result = evaluate(path, run=run)
        if run:
            raise KeyboardInterrupt
        return result

    slot.evaluate = interrupt
    with pytest.raises(KeyboardInterrupt):
        slot.process(True)
    assert not (slot.first / "end.json").exists()
    slot.evaluate = evaluate
    record, entries = slot.process(True)
    assert slot.calls == 1 and entries[0]["controller_timing"] is None
    assert slot.process(False) == (record, entries)


@pytest.mark.parametrize("old_boot", [False, True])
@pytest.mark.parametrize("pending_report", [False, True])
def test_locked_worker_completion_can_restart_after_operational_interrupt(
    slot, monkeypatch, old_boot, pending_report
):
    evaluate = slot.evaluate

    def interrupt_during_publication(path, *, run):
        assert run
        slot.calls += 1
        completion = path / "completion"
        completion.mkdir(parents=True)
        (completion / pub.LOCK).write_text("Publication has not completed.\n")
        study._write_exclusive(
            path / "run_state.json",
            {"status": "completed", "members": ["completed"] * 4},
        )
        # Any completed worker costs on the new duration arm remain visible.
        worker = path / "member-04"
        worker.mkdir()
        study._write_exclusive(
            worker / "metadata.json", {"phase": "success", "fit_wall_seconds": 4.5}
        )
        if pending_report:
            # publish() renames PENDING to REPORT *before* dropping the lock.
            study._write_exclusive(completion / pub.REPORT, {"status": "completed"})
        raise InterruptedError("Confirmed package interrupted by signal 2")

    slot.evaluate = interrupt_during_publication
    with pytest.raises(InterruptedError):
        slot.process(True)
    if old_boot:
        (slot.first / "end.json").unlink()
        monkeypatch.setattr(
            slot.module, "_boot_id", lambda: "6245c67f-2cbc-4cda-9a05-578bf189e23a"
        )
    slot.evaluate = evaluate
    _, entries = slot.process(True)
    assert [r["outcome"] for r in entries] == [
        "unclean_shutdown" if old_boot else "interrupted",
        "completed",
    ]
    assert (
        entries[0]["partial_costs"][0]["worker"] == "symbolic/estimated_512s/member-04"
    )
    assert entries[0]["partial_costs"][0]["fit_wall_seconds"] == 4.5
    assert slot.calls == 2


def test_damaged_unlocked_completion_cannot_be_retried_as_hard_shutdown(
    slot, monkeypatch
):
    slot.process(True)
    report = slot.leaf / "completion" / pub.REPORT
    report.unlink()
    with pytest.raises(ValueError, match="Sealed attempt inventory"):
        slot.process(True)
    (slot.first / "end.json").unlink()
    monkeypatch.setattr(
        slot.module, "_boot_id", lambda: "6245c67f-2cbc-4cda-9a05-578bf189e23a"
    )
    with pytest.raises(ValueError, match="lacks native publication"):
        slot.process(True)
    assert slot.calls == 1


@pytest.mark.parametrize("was_interrupted", [False, True])
def test_interrupted_seal_is_durable_on_next_write_before_reuse(
    slot, monkeypatch, was_interrupted
):
    if was_interrupted:
        slot.error = InterruptedError("Confirmed package interrupted by signal 15")
    fsync = slot.module._fsync

    def fail_after_link(path):
        if path == slot.first and (path / "end.json").exists():
            raise KeyboardInterrupt
        fsync(path)

    with monkeypatch.context() as patch:
        patch.setattr(slot.module, "_fsync", fail_after_link)
        with pytest.raises(InterruptedError if was_interrupted else KeyboardInterrupt):
            slot.process(True)
    assert (slot.first / "end.json").is_file()
    events = []
    import main_study_resume_cases

    def observed_fsync(path):
        fsync(path)
        events.append(path)

    monkeypatch.setattr(main_study_resume_cases, "_fsync", observed_fsync)
    if was_interrupted:
        with pytest.raises(ValueError, match="incomplete"):
            slot.process(False)
    else:
        slot.process(False)
    assert events == []
    slot.error = None
    install = slot.module._install

    def check_before_new_attempt(*args):
        assert slot.first in events and slot.first.parent in events
        return install(*args)

    monkeypatch.setattr(slot.module, "_install", check_before_new_attempt)
    _, ledger = slot.process(True)
    assert slot.first in events and slot.first.parent in events
    assert len(ledger) == (2 if was_interrupted else 1)


def test_changed_files_redirects_and_unknown_slots_fail_closed(slot, tmp_path):
    slot.process(True)
    data = slot.leaf / "completion/raw_checksums.json"
    data.write_text("changed")
    with pytest.raises(ValueError, match="Sealed attempt inventory"):
        slot.process(False)
    data.unlink()
    data.symlink_to(tmp_path / "redirect")
    with pytest.raises(ValueError):
        slot.process(True)
    assert slot.calls == 1


def test_retains_signal_receipt_during_attempt_install(slot, monkeypatch):
    original = slot.module._install

    def interrupt(*args):
        original(*args)
        raise InterruptedError("Main study interrupted by signal 15")

    with monkeypatch.context() as patch:
        patch.setattr(slot.module, "_install", interrupt)
        with pytest.raises(InterruptedError):
            slot.process(True)
    assert slot.calls == 0
    assert (
        sources.read_json((slot.first / "end.json").read_bytes())["outcome"]
        == "interrupted"
    )
    assert slot.process(True)[1][-1]["outcome"] == "completed"
    assert slot.calls == 1
