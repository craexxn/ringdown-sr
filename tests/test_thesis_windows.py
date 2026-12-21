"""Small independent controls, never used by the production export."""

from pathlib import Path
from types import SimpleNamespace

import pytest
from test_structure_proof import T, op


@pytest.fixture
def windows(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    from thesis_export import windows

    return windows


def _record(windows, *, unavailable=False):
    def arm(value):
        return {
            "reason": "width" if value is None else None,
            "errors": {
                k: {"relative_l2": value, "relative_l2_reason": None}
                for k in windows.ROLES
            },
            "common_references": {k: {"time_s": {"shape": [3]}} for k in windows.ROLES},
        }

    short, long = arm(0.5), arm(None if unavailable else 0.125)
    if not unavailable:
        long["errors"]["endpoints"]["relative_l2"] = 0.5
        long["errors"]["training"]["relative_l2"] = 0.75
    return {
        "case_id": "test-ar1-03",
        "format": windows.window_assessment.FORMAT,
        "signal": windows.WAVE[200],
        "noise": "ar1",
        "short": short,
        "long": long,
        "deltas": windows.window_assessment._deltas(short, long),
    }


def test_pairs_preserve_grids_ties_and_missing(windows):
    valid, incomplete = _record(windows), _record(windows, unavailable=True)
    incomplete["case_id"] = "test-ar1-04"
    rows = list(windows._block_rows([valid, incomplete]))
    assert len(rows) == 8
    by_role = {r["grid"]: r for r in rows if r["block"] == 3}
    assert by_role["main"]["delta"] == -0.375
    assert by_role["training"]["sign_change"] is True
    assert by_role["endpoints"]["delta"] == 0
    assert by_role["endpoints"]["sign_change"] is False
    assert all(
        r["delta"] is r["long"] is r["sign_change"] is None
        and r["short"] == 0.5
        and r["long_reason"] == "width"
        for r in rows
        if r["block"] == 4
    )
    incomplete["deltas"]["main"]["short"] = 100
    stats = {"values": [r["deltas"]["main"] for r in (valid, incomplete)]}
    assert windows._paired_mean(stats, "short") == 0.5
    assert windows._paired_mean(stats, "long") == 0.125
    assert windows._paired_mean({"values": []}, "long") is None


def test_reject_technical_missing_duplicate_and_forged_pair(windows):
    sample = _record(windows)
    report = {"technical": True, "status": "completed", "records": [sample]}
    with pytest.raises(ValueError, match="scientific"):
        windows._summary(report)
    report["technical"] = False
    with pytest.raises(ValueError, match="registered"):
        windows._summary(report)
    report["records"].append(sample)
    with pytest.raises(ValueError, match="duplicate"):
        windows._summary(report)
    sample["deltas"]["main"]["value"] = 0.375
    with pytest.raises(ValueError, match="paired differences"):
        windows._summary(report)


def test_domain_denominator_witness_is_not_a_pole_classification(windows):
    rows = [
        {
            "search_ms": 50,
            "end_ms": interval,
            "original_domain": status,
            "denominator": cross,
        }
        for interval, status, cross in [
            (50, "unresolved", "proven_zero"),
            (50, "unresolved", "unresolved"),
            (50, "nonremovable_singularities", "proven_zero"),
            (25, "defined_everywhere", "unresolved"),
        ]
    ]
    assert windows._domain(rows, 50, 50) == {
        "id": "50 / 0–50",
        "n": 3,
        "defined": 0,
        "nonremovable": 1,
        "open": 2,
        "confirmed": 1,
    }
    assert windows._domain(rows, 50, 25)["defined"] == 1


def test_quadratic_rank_and_identity(windows):
    record = {
        "case_id": "test",
        "short": {
            "candidate": {"tree": op("*", T, T)},
            "proofs": {
                "common": {
                    "domain": {"status": "defined_everywhere"},
                    "original_family": {"status": "unresolved"},
                }
            },
        },
        "long": {"candidate": None},
    }
    (row,) = windows._rank_rows([record])
    assert (row["case_id"], row["search_ms"], row["end_ms"]) == ("test", 25, 25)
    assert row["hankel"] == row["sum_grid"] == row["family_posthoc"] == "excluded"
    assert row["original_family"] == "unresolved"
    assert row["original_domain"] == "defined_everywhere"


def test_pdf_cells_use_labels_not_computed_values(windows):
    cells, issues = [], []
    book = SimpleNamespace(
        pdf_pages={
            59: "250 Hz weiß 1/2 −0,00001",
            62: "200 Hz AR(1) 3 2 / +0,12345",
            64: "25 ms 0–25 ms 12",
        },
        tables={
            "window_delta": [{"id": "250.weiß", "pairs": None, "mean": None}],
            "window_grids": [
                {"id": "200.AR1", "pairs": None, "count": None, "median": None}
            ],
            "window_late": [],
            "window_domain": [{"id": "25 / 0–25", "n": None}],
        },
        cell=lambda *args: cells.append(args),
        issue=lambda *args, **kwargs: issues.append(args),
    )
    windows._manuscript_cells(book)
    assert not issues and len(cells) == 6
    assert ("window_delta.250.weiß.mean", "−0,00001", 59) in cells
    assert ("window_grids.200.AR1.median", "+0,12345", 62) in cells
    assert ("window_domain.25 / 0–25.n", "12", 64) in cells
    book.pdf_pages[64] += "\n25 ms 0–25 ms 99"
    windows._manuscript_cells(book)
    assert len(issues) == 1
