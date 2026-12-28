"""Accounting controls using only artificial local fixtures."""

from pathlib import Path
from types import SimpleNamespace

import pytest


@pytest.fixture
def costs(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    from thesis_export import cost_checks

    return cost_checks


def _recipe(c, op, rows):
    return {
        "operation": op,
        "rows": rows,
        "rows_sha256": c.stamp(rows),
        "planned": len(rows),
    }


def test_initial_cost_identity_and_duplicate_transfer(costs):
    source = dict.fromkeys(costs.FIELDS, 0)
    source.update(
        case_id="toy-02",
        block=2,
        series="main",
        use_id="p",
        package_id="p",
        source_path="source",
        reused=False,
        status="success",
        reason=None,
        cpu_user_seconds=4.5,
    )
    copy = dict(source, series="window", use_id="u", source_path="copy", reused=True)
    reg = SimpleNamespace(uses={"p": source, "u": copy})
    _, row = costs._executions(reg)
    assert row["source_path"] == "source"
    copy["cpu_user_seconds"] = 4.6
    with pytest.raises(ValueError, match="original"):
        list(costs._executions(reg))
    copy["cpu_user_seconds"] = 4.5
    reg.uses["u2"] = dict(copy, use_id="u2")
    with pytest.raises(ValueError, match="original"):
        list(costs._executions(reg))


def test_failed_slots_are_billed_but_not_selected(costs):
    a = {
        "case_id": "x",
        "package_id": "p",
        "ms": 25,
        "worker_wall_seconds": 120,
        "reason": "failure",
    }
    b = dict(a, ms=50, package_id="q", worker_wall_seconds=180, reason=None)
    rows = [a, b]
    assert costs.replay(_recipe(costs, "ratio", rows)) == "1/2"
    assert costs.replay(_recipe(costs, "worker_h", rows)) == 300 / 3600
    assert costs.replay(_recipe(costs, "change", rows)) == 50
    with pytest.raises(ValueError, match="partner"):
        costs.replay(_recipe(costs, "change", [a]))


def test_strict_window_flip_excludes_ties_and_missing(costs):
    row = {"short": 1.0, "long": 0.5, "main_short": 0.5, "main_long": 1.0}
    rows = [row, dict(row, long=1.0), dict(row, long=None)]
    assert costs.replay(_recipe(costs, "window_flip_support", rows)) == 1
    assert costs.replay(_recipe(costs, "window_complete", rows)) == 2


def test_altered_abort_timing_is_rejected(costs):
    rows = [{"wall_seconds": 120.6}]
    recipe = _recipe(costs, "abort_s", rows)
    assert costs.replay(recipe) == 1
    rows[0]["wall_seconds"] = 90.2
    with pytest.raises(ValueError, match="Incomplete"):
        costs.replay(recipe)
