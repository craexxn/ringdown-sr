"""Check manuscript bindings with isolated pilot fixtures and the frozen plans."""

from pathlib import Path

import pytest


@pytest.fixture
def draft(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    from thesis_export import manuscript, methods
    from thesis_export.book import Book

    book = Book(tmp_path)
    book.pdf_pages = {31: "pilot", 32: "noise", 33: ""}
    book.tables["availability"] = []
    methods._settings(
        book,
        {
            "numerical_environment": {
                "environment": {"packages": {"pysr": "fixture"}},
                "julia_version": "fixture",
                "symbolic_regression_version": "fixture",
            }
        },
    )
    for second in (False, True):
        methods.pilot.confirmations(book, [], second=second)
    return book, manuscript


def test_missing_originals_do_not_turn_targets_into_data(draft):
    book, manuscript = draft
    manuscript._pilot_text(book)
    manuscript.compare(book)
    rows = {r["key"]: r for r in book.datasets["comparisons"]}
    assert len(rows) == len(book.datasets["comparisons"])
    for key in (
        "pilot_local.local_300_5.curve",
        "pilot_restart.variant_high.restart",
        "pilot_confirmation.confirm_high.curve",
        "pilot_noise.training",
        "pilot_noise.irregular",
        "pilot_noise.fits",
        "pilot_duration.curve",
        "pilot_duration.matrix",
        "pilot_duration.includes_zero",
    ):
        assert rows[key]["value"] is None
        assert rows[key]["comparison"] == "fehlender Beleg"
    assert rows["setup.confirm_iters"]["comparison"] == "gleich"
    assert rows["setup.local_profiles"]["value"] == 4
    assert not any(
        key.startswith("setup.")
        for key in (d["key"] for d in book.datasets["differences"])
    )


@pytest.mark.parametrize(
    ("lower", "expected"), [(-0.02, "gleich"), (0.0, "gleich"), (1e-14, "abweichend")]
)
def test_pilot_targets_distinguish_arms_grids_and_unrounded_endpoints(
    draft, lower, expected
):
    book, manuscript = draft
    book.table(
        "pilot_local",
        "test",
        [
            {"id": name, "planned": 5, "curve": n, "supported": int(n != 2)}
            for name, n in zip(
                ("local_100_2", "local_300_2", "local_100_5", "local_300_5"),
                (3, 2, 1, 1),
                strict=True,
            )
        ],
        source="fixture",
        rule="fixture",
        page=31,
    )
    book.datasets["pilot_duration_blocks"] = []
    for key, value in {
        "pilot_confirmation.confirm_high.curve": 10,
        "pilot_noise.training": 1.403,
        "pilot_noise.irregular": 8.992,
        "pilot_noise.fits": 35,
        "pilot_duration.matrix": 20,
        "pilot_duration.curve": 8,
        "pilot_duration.lower": lower,
        "pilot_duration.upper": 0.1,
    }.items():
        book.metric(
            key,
            value,
            label=key,
            page=31 if "confirmation" in key else 32,
            source="fixture",
            rule="fixture",
        )
    manuscript._pilot_text(book)
    manuscript.compare(book)
    rows = {r["key"]: r["comparison"] for r in book.datasets["comparisons"]}
    assert rows["pilot_local.local_100_2.curve"] == "abweichend"
    assert rows["pilot_local.local_300_5.curve"] == "abweichend"
    assert rows["pilot_local.local_300_2.supported"] == "abweichend"
    assert "pilot_local.local_300_2.curve" not in rows
    assert "pilot_restart.variant_high.long" not in rows
    assert rows["pilot_confirmation.confirm_high.curve"] == "gleich"
    assert rows["pilot_confirmation.confirm_high.restart"] == "fehlender Beleg"
    assert rows["pilot_noise.training"] == "Rundung"
    assert rows["pilot_noise.irregular"] == rows["pilot_noise.fits"] == "abweichend"
    assert rows["pilot_duration.curve"] == rows["pilot_duration.matrix"] == "gleich"
    assert rows["pilot_duration.includes_zero"] == expected


def test_unrecognized_draft_never_gets_historical_pilot_targets(draft):
    book, manuscript = draft
    book.pdf_pages = {}
    manuscript._pilot_text(book)
    assert all(not m["expected"] for m in book.metrics.values())
    assert "pilot_noise.fits" not in book.metrics
