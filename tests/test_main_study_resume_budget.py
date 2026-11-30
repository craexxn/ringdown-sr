"""Check pinned per-signal allowance and resource records at interruption boundaries."""

import importlib
import json
from pathlib import Path

import pytest


@pytest.fixture
def budget(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    module = importlib.import_module("main_study_resume_budget")
    monkeypatch.setattr(module.study, "SECTION_SECONDS", 110)
    monkeypatch.setattr(module.study, "CASE_SECONDS", 20)
    monkeypatch.setattr(module.study, "VERIFY_SECONDS", 10)
    return module


def test_separate_sections_preserve_original_cost_and_unknown_attempt_bound(budget):
    first, second = budget.study.SIGNALS
    section = budget.SectionBudgets({"wall_seconds": 60})
    assert section.reserve(first) == section.reserve(second) == 30
    # A persisted inner call cannot reconstruct a missing enclosing receipt.
    interrupted = {
        "reserved_wall_seconds": 30,
        "controller_timing": None,
        "case_call": {"wall_seconds": 1},
    }
    section.debit(first, interrupted)
    with pytest.raises(TimeoutError, match="section budget"):
        section.reserve(first)
    report = section.report()
    assert report[first]["unmeasured_attempt_reserved_seconds"] == 30
    assert report[first]["remaining_attempt_budget_seconds"] == 10
    assert report[first]["measured_attempt_wall_seconds"] == 0
    assert report[second]["remaining_attempt_budget_seconds"] == 100
    restarted = budget.SectionBudgets({"wall_seconds": 60})
    restarted.debit(first, interrupted)
    assert restarted.report() == report


def test_actual_elapsed_is_charged_once_and_admission_preserves_closeout(budget):
    first, _ = budget.study.SIGNALS
    section = budget.SectionBudgets({"wall_seconds": 52})
    timing = budget.Measurement("case_attempt").record(complete=False)
    timing["wall_seconds"] = 26
    entry = {
        "controller_timing": timing,
        "case_call": {"wall_seconds": 25.7},
        "reserved_wall_seconds": 30,
    }
    section.debit(first, entry)
    assert section.reserve(first) == 22
    assert section.report()[first]["section_closeout_reserved_seconds"] == 10
    with pytest.raises(ValueError, match="cumulative section budget"):
        section.debit(first, entry)
    with pytest.raises(ValueError, match="below its enclosed case"):
        section.debit(
            first,
            {**entry, "reserved_wall_seconds": 22, "case_call": {"wall_seconds": 27}},
        )
    with pytest.raises(TimeoutError, match="reserved section budget"):
        section.debit(first, {**entry, "reserved_wall_seconds": 22})


@pytest.mark.parametrize("value", [True, -1, 19.9, 30.1, float("nan"), float("inf")])
def test_reject_invalid_reservations(budget, value):
    with pytest.raises(ValueError):
        budget.check_reservation(value)


def test_read_only_measurement_emits_inclusive_costs_on_success_and_interrupt(
    budget, capsys
):
    with budget.measured("verification"):
        pass
    with pytest.raises(KeyboardInterrupt), budget.measured("verification"):
        raise KeyboardInterrupt
    completed, interrupted = map(json.loads, capsys.readouterr().out.splitlines())
    assert completed["scope"] == interrupted["scope"] == "verification"
    assert completed["cpu_scope"] == "self_plus_reaped_children"
    assert completed["status"] == "completed" and completed["cpu_measurement_complete"]
    assert (
        interrupted["status"] == "aborted"
        and not interrupted["cpu_measurement_complete"]
    )
    for record in (completed, interrupted):
        assert all(
            record[k] >= 0
            for k in ("wall_seconds", "cpu_user_seconds", "cpu_system_seconds")
        )


def test_sealed_timing_requires_its_specific_scope_and_finite_measured_cpu(budget):
    record = budget.Measurement("case_attempt").record(cpu_complete=False)
    budget.check_timing(record)
    for changed in (
        {"scope": "verification"},
        {"wall_seconds": -1},
        {"cpu_system_seconds": True},
        {"cpu_user_seconds": None},
        {"status": "aborted", "cpu_measurement_complete": True},
    ):
        with pytest.raises(ValueError, match="resource measurement"):
            budget.check_timing({**record, **changed})


def test_complete_run_preserves_missing_native_child_cpu(budget, capsys):
    with budget.measured("continuation_run") as outer:
        outer.cpu_complete = False
    report = json.loads(capsys.readouterr().out)
    assert report["status"] == "completed"
    assert not report["cpu_measurement_complete"]


def test_exhausted_original_aborted_section_never_borrows_from_second(budget):
    first, second = budget.study.SIGNALS
    section = budget.SectionBudgets({"wall_seconds": 140})
    with pytest.raises(TimeoutError, match="section budget"):
        section.reserve(first)
    assert section.reserve(second) == 30
