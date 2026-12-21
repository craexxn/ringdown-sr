"""Tests for the H1 development diagnostics (no signal injections)."""

from pathlib import Path

import pytest


@pytest.fixture
def prep(monkeypatch, tmp_path):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    from thesis_export import preparation
    from thesis_export.book import Book

    return preparation, Book(tmp_path)


def points():
    return [
        {
            "index": i,
            "start_sample": 917568 + 1024 * i,
            "rms": 3 if i % 2 else 4,
            "q_per_sample": 1.25,
            "z_constant": 1.25 * (-1) ** i,
            "z_f200": (-1) ** i,
            "z_f250": 1,
        }
        for i in range(128)
    ]


def test_preparation_warning_limits_and_rms(prep):
    module, _ = prep
    rows = points()
    result, warnings = module._summarize(rows)
    assert result["total_rms"] == pytest.approx((25 / 2) ** 0.5)
    assert warnings == ["constant.z2_mean", "f250.z_mean"]
    rows[3]["start_sample"] = rows[2]["start_sample"]
    with pytest.raises(ValueError, match="reordered"):
        module._summarize(rows)
    with pytest.raises(ValueError, match="Incomplete"):
        module._summarize(points()[:-1])


def test_no_fallback_to_unverified_preprocessing_inputs(prep, tmp_path):
    module, book = prep
    module.build(book, {})
    assert not book.tables and module.FIRST in book.issues[-1]["need"]
    fixture = tmp_path / "replaced.zip"
    fixture.write_bytes(b"synthetic fixture")
    book.pilot_archives = {module.FIRST: fixture, module.MEASUREMENTS: fixture}
    with pytest.raises(ValueError, match="Changed H1"):
        module.build(book, {})


def test_paired_linear_reference_is_counted_once(prep, monkeypatch):
    module, book = prep

    def read(paths, name):
        arms = (
            ("raw", "mean", "linear") if name == module.FIRST else ("linear", "blocked")
        )
        values, _ = module._summarize(points())
        cases = {f"{arm}_103": values for arm in arms}
        rows = [dict(arm=arm, n=103, **r) for arm in arms for r in points()]
        return {"archive": name}, cases, rows

    monkeypatch.setattr(module, "_read", read)
    book.pilot_archives = {key: None for key in (*module.ARCHIVES, module.MEASUREMENTS)}
    module.build(book, {})
    assert len(book.tables["h1_preprocessing"]) == 4
    rows = book.datasets["h1_preprocessing_controls"]
    assert len(rows) == 4 * 128
    assert {r["archive"] for r in rows if r["arm"] == "linear"} == {module.FIRST}
