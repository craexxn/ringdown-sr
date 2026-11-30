"""Check atomic scientific publication, transferable originals and read-only replay."""

import importlib
import zipfile
from pathlib import Path
from types import SimpleNamespace

import pytest
import test_main_study_plots as plot_tests

from ringdown_sr import assessment_publication as publication
from ringdown_sr import assessment_sources as sources
from ringdown_sr import main_study as study
from ringdown_sr import main_study_archiving as archiving

artifacts = plot_tests.artifacts


@pytest.fixture
def continued(tmp_path, monkeypatch, artifacts):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    module = importlib.import_module("main_study_resume_output")
    plot_tests.tiny_render(monkeypatch)
    original = artifacts.prepared.root.parent
    output = tmp_path.parent / (tmp_path.name + "-continuation")
    (output / "attempts" / "attempt-000001").mkdir(parents=True)
    evidence = output / "attempts" / "attempt-000001" / "worker.log"
    evidence.write_text("Original worker evidence.\n")
    for path in (
        output / "registration.json",
        output / "section-200.json",
        original / "workflow_state.json",
        original / (study.SIGNALS[0] + "-call.json"),
    ):
        path.write_text("{}\n")
    (original / "technical-plots").mkdir()
    (original / "technical-plots" / "index.html").write_text("technical original")
    shared = archiving.archive(original, "shared")
    cases = {}
    for cid in artifacts.prepared.cases:
        records = [
            r for r in artifacts.records if r["source_identity"]["case_id"] == cid
        ]
        cases[cid] = (
            {
                "case": {"id": cid},
                "assessments": records,
                "search_calls": sum(r["search_calls"] for r in records),
            },
            {"source_report_sha256": sources.sha256(cid.encode())},
        )
    monkeypatch.setattr(study, "CASE_COUNT", 2)
    monkeypatch.setattr(
        study,
        "_signal_normalization",
        lambda p, s: artifacts.reports[s]["signal_normalization"],
    )
    first, *new = cases
    receipt = {
        "completed_case_ids": [first],
        "case_report_sha256": {first: cases[first][1]["source_report_sha256"]},
        "case_call_costs": {first: cases[first][1]},
        "preparation_sha256": "1" * 64,
        "technical_report_sha256": "2" * 64,
    }
    ledger = {
        "reused_case_ids": [first],
        "new_case_ids": new,
        "aborted_attempts": [{"wall_seconds": None}],
    }
    guard = publication.Consumption(publication.Deadline(300))
    args = output, artifacts.prepared, receipt, cases, ledger, guard
    return SimpleNamespace(
        module=module, output=output, args=args, evidence=evidence, shared=shared
    )


def test_publish_verify_both_signals_and_archive_originals(continued):
    run = continued
    final = run.output / "final"
    with pytest.raises(ValueError, match="Missing completed"):
        run.module.finalize(*run.args, verify_only=True)
    assert not final.exists()
    report = run.module.finalize(*run.args)
    assert (report["reused_case_count"], report["new_case_count"]) == (1, 3)
    assert report["cost_ledger"]["aborted_attempts"] == [{"wall_seconds": None}]
    assert report["required_shared_archive"]["sha256"] == run.module._digest(run.shared)
    for section in report["sections"].values():
        assert len(section["assessments"]) == 8
        assert "new_search_calls" not in section["summary"]
    assert len(list((final / "plots").glob("*.formula.txt"))) == 16
    assert (final / "plots" / "index.html").is_file()
    with zipfile.ZipFile(final / run.module.ARCHIVE) as archive:
        assert any(
            n.endswith("/signal_200_4ms/original.bin") for n in archive.namelist()
        )
        assert "continuation/attempts/attempt-000001/worker.log" in archive.namelist()
        assert not any(n.endswith(".tar.gz") for n in archive.namelist())
        assert archive.read("continuation/final/results.json") == sources.json_bytes(
            report
        )
    timestamp = (final / run.module.ARCHIVE).stat().st_mtime_ns
    assert run.module.finalize(*run.args, verify_only=True) == report
    assert timestamp == (final / run.module.ARCHIVE).stat().st_mtime_ns
    run.evidence.write_text("Changed after publication.")
    with pytest.raises(ValueError, match="archive member differs"):
        run.module.finalize(*run.args, verify_only=True)


def test_interrupted_export_leaves_case_evidence_for_reentry(continued, monkeypatch):
    run = continued
    final = run.output / "final"
    with monkeypatch.context() as local:

        def interrupt(*args, **kwargs):
            raise InterruptedError("stop after plot export")

        local.setattr(run.module, "_archive", interrupt)
        with pytest.raises(InterruptedError):
            run.module.finalize(*run.args)
    assert not final.exists()
    assert run.evidence.is_file()
    run.module.finalize(*run.args)
    assert (final / "results.json").is_file()


def test_reject_changed_archive_and_missing_case_before_release(continued):
    run = continued
    cases = run.args[3]
    missing = cases.pop(next(iter(cases)))
    with pytest.raises(ValueError, match="case inventory"):
        run.module.finalize(*run.args)
    cases[missing[0]["case"]["id"]] = missing
    run.shared.write_bytes(b"wrong archive")
    with pytest.raises(ValueError, match="Archive checksum differs"):
        run.module.finalize(*run.args)
    assert not (run.output / "final").exists()


def test_reject_shared_tar_with_resealed_unrelated_contents(continued):
    run = continued
    original = run.shared.parent.parent
    # Preserve the tar and its valid checksum. Only change the local evidence.
    (original / "technical-plots" / "index.html").write_text("different source")
    with pytest.raises(ValueError, match="Shared archive member differs"):
        run.module.finalize(*run.args)
    assert not (run.output / "final").exists()


def test_late_staged_result_change_prevents_release(continued):
    run = continued

    def change_staged():
        [result] = run.output.glob(".publishing-*/results.json")
        result.write_text("{}")

    run.args[-1].callbacks.append(change_staged)
    with pytest.raises(ValueError, match="changed during verification"):
        run.module.finalize(*run.args)
    assert not (run.output / "final").exists()


def test_staged_files_synced_before_rename_and_parent_afterwards(
    continued, monkeypatch
):
    run = continued
    final = run.output / "final"
    events = []
    sync_tree = run.module.sync_tree
    sync_directory = run.module._fsync

    def flush_stage(path):
        assert path.parent == run.output and not final.exists()
        assert (path / run.module.ARCHIVE).is_file()
        assert (path / "plots" / "index.html").is_file()
        assert (path / (run.module.ARCHIVE + ".sha256")).is_file()
        sync_tree(path)
        events.append("synced_stage")

    def flush_output(path):
        assert path == run.output and final.is_dir()
        if events == ["synced_stage"]:
            events.append("interrupted_parent_sync")
            raise InterruptedError("interrupted before output directory sync")
        sync_directory(path)
        events.append("synced_output")

    monkeypatch.setattr(run.module, "sync_tree", flush_stage)
    monkeypatch.setattr(run.module, "_fsync", flush_output)
    with pytest.raises(InterruptedError, match="before output directory sync"):
        run.module.finalize(*run.args)
    run.module.finalize(*run.args, verify_only=True)
    assert events == ["synced_stage", "interrupted_parent_sync"]
    run.module.finalize(*run.args)
    assert events == ["synced_stage", "interrupted_parent_sync", "synced_output"]
