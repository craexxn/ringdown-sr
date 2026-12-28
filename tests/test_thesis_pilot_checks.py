"""Artificial checks for replay of pre-study operands and software tests."""

from pathlib import Path

import pytest


@pytest.fixture
def pilot(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    from thesis_export import pilot_checks

    return pilot_checks


def test_pilot_count_requires_all_markers(pilot):
    row = {
        "curve": True,
        "parameters": "matched",
        "structure": "recognized",
        "alias": "passed",
        "raw": "passed",
    }
    rows = [row, {**row, "alias": "failed"}, {**row, "curve": False}]
    rec = {"rows": rows, "rows_sha256": pilot.stamp(rows), "planned": 3}
    assert pilot.replay({**rec, "operation": "supported"}) == 1
    assert pilot.replay({**rec, "operation": "curve"}) == 2


def test_mixed_pilot_arms_and_missing_pair(pilot):
    raw = [
        {
            "block": i,
            "model": "ar1",
            "method": "estimated_" + duration + "s",
            "case_id": f"ar1-{i:02d}",
            "irregular": error,
            "package_sha256": str((i, duration)),
            "case_report_sha256": str(i),
            "frobenius": 2 - error,
        }
        for i in range(1, 21)
        for duration, error in [("64", 0.5), ("4096", 0.25)]
    ]
    result = {}

    def emit(key, op, rows, *_):
        result[key] = pilot.replay(
            {
                "operation": op,
                "rows": rows,
                "rows_sha256": pilot.stamp(rows),
                "planned": 20,
            }
        )

    pilot._duration(raw, emit)
    assert result["pilot_duration.curve"] == 20
    assert result["pilot_duration.matrix"] == 0
    assert result["pilot_duration.includes_zero"] == "nein"
    assert result["pilot_duration.lower"] == -0.25
    with pytest.raises(ValueError, match="Incomplete"):
        pilot._duration(raw[:-1], emit)
    with pytest.raises(ValueError, match="Invalid"):
        pilot._duration(raw + [raw[0]], emit)


def test_pilot_loss_has_no_absolute_slack_at_zero(pilot):
    row = {
        "id": "zero",
        "residual": [0.0, 0.0],
        "covariance": None,
        "rtol": 1.0e-10,
        "python": 0.0,
        "julia": 0.0,
    }
    assert pilot._loss(row) == 0
    with pytest.raises(ValueError, match="mismatch"):
        pilot._loss({**row, "julia": 1.0e-50})


def test_missing_pilot_reports_do_not_generate_replay(pilot, tmp_path):
    from thesis_export.book import Book

    book = Book(tmp_path)
    recipes = {}
    pilot.add(book, recipes)
    assert not recipes
    assert book.metrics["pilot_duration.includes_zero"]["value"] is None
