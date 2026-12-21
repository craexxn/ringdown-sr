"""Small algebraic and rendering controls for the thesis covariance export."""

from itertools import product
from pathlib import Path

import pytest


@pytest.fixture
def charts(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    from thesis_export import charts

    return charts


@pytest.fixture
def fixture_rows(charts):
    # Three constructed observations include a rise, a tie and a failed SR package.
    return [
        {
            "case_id": f"{hz}-{model}-{i}",
            "model": model,
            "hz": hz,
            "level": level,
            "duration_s": s,
            "block": i,
            "package_status": "success" if i != 1 else "indeterminate",
            "alpha": 1 if i == 1 else 0,
            "relative_frobenius": values[j] * 0.01,
            "control_score": -values[j],
        }
        for (model, hz), level, (i, values), (j, s) in product(
            charts.GROUPS,
            charts.LEVELS,
            enumerate([(2, 1, 0.5), (1, 1, 2), (4, 8, 3)], 1),
            enumerate(charts.DURATIONS),
        )
    ]


def test_paired_statistics_and_missing_formula_preserve_estimator(
    charts, fixture_rows, tmp_path
):
    from thesis_export.book import Book

    book = Book(tmp_path)
    grouped = charts._group(list(reversed(fixture_rows)))
    assert len(grouped) == 12
    charts._tables(book, fixture_rows, grouped)
    row = book.tables["covariance"][0]
    assert [row[f"e{s}"] for s in charts.DURATIONS] == [2.0, 1.0, 2.0]
    assert [row[f"n{x}_{y}"] for x, y in charts.STEPS] == ["1/3", "2/3", "2/3"]
    counts = book.tables["shrinkage"][0]
    assert (counts["n"], counts["a0"], counts["a7"]) == (6, 4, 2)
    checks = book.tables["control_checks"][1]
    assert (
        checks["relative_frobenius"],
        checks["control_score"],
        checks["same_alpha"],
    ) == (4, 2, 6)


@pytest.mark.parametrize(
    "change", ["duplicate", "missing", "alpha", "relative_frobenius"]
)
def test_level_pairing_requires_exact_agreement(charts, fixture_rows, change):
    if change == "duplicate":
        fixture_rows.extend(fixture_rows[:1])
    elif change == "missing":
        fixture_rows.pop()
    else:
        fixture_rows[-1][change] += 1e-15
    with pytest.raises(ValueError):
        charts._group(fixture_rows)


def test_control_does_not_choose_alpha(charts):
    spec = charts.inputs.case_specs()[0]
    record = {
        "source_identity": {"package_sha256": "a", "input_sha256": "b"},
        "status": "failed",
    }
    estimate = {
        "alpha_selected": 0,
        "n_validation": 128,
        "n_train": 9,
        "candidates": [{"alpha": 1, "score": 2.5}, {"alpha": 0, "score": 2.5}],
    }
    score = {
        "n_windows": 256,
        "log_determinant": -15.5,
        "quadratic_mean": 12,
        "score": -3.5,
    }
    diag = {
        "relative_frobenius_error": {"status": "available", "value": 0.4},
        "background_check": {"estimated": {"status": "available", "value": score}},
    }
    evidence = {"covariance_estimation": estimate, "covariance_diagnostics": diag}
    r = charts._diagnostic(spec, record, "sigma", 64, evidence, {})
    assert (
        r["alpha"] == 0 and r["validation_score"] == 2.5 and r["control_score"] == -3.5
    )
    estimate["alpha_selected"] = 1
    with pytest.raises(ValueError):
        charts._diagnostic(spec, record, "sigma", 64, evidence, {})
    estimate["alpha_selected"] = 0
    score["n_windows"] = 128
    with pytest.raises(ValueError):
        charts._diagnostic(spec, record, "sigma", 64, evidence, {})


def test_table_cells_linked_by_identifiers(charts, tmp_path):
    from thesis_export.book import Book

    book = Book(tmp_path)
    book.pdf_pages = {
        35: "250Hz Weiß 1,000% 2,000% 3,000% 0/1 0/1 0/1",
        36: "200Hz AR(1) 3,000% 2,000% 1,000% 1/1 1/1 1/1",
        37: "Art Dauer 0 0,001 0,01 0,05 0,1 0,2 0,5 1 Gesamt\nWeiß 64s 0 0 0 0 0 0 1 1 2",
    }
    book.tables.update(
        covariance=[{"id": "200.AR(1)"}, {"id": "250.Weiß"}],
        shrinkage=[{"id": "Weiß.64"}],
    )
    charts._cells(book)
    assert not book.issues and len(book.cells) == 21
    by_id = {c["key"]: (c["page"], c["printed"]) for c in book.cells}
    assert by_id["covariance.200.AR(1).e64"] == (36, "3,000%")
    assert by_id["covariance.250.Weiß.e64"] == (35, "1,000%")
    assert by_id["shrinkage.Weiß.64.a6"] == (37, "1")
    book.pdf_pages[37] = book.pdf_pages[37].replace("0,001", "0,100")
    charts._cells(book)
    assert len(book.issues) == 1


def test_grayscale_symbols_separate_sign_tie_and_missing(charts):
    assert len({charts._direction(v)[2] for v in (None, 0.0, -0.5, 0.5)}) == 4


def test_plot_keeps_extrema_visible(charts, fixture_rows, tmp_path):
    import matplotlib.pyplot as plt
    from thesis_export.book import Book

    book = Book(tmp_path)
    blocks = charts._group(fixture_rows)
    charts._tables(book, fixture_rows, blocks)

    def verify(key, fig, data, **meta):
        try:
            assert len(data) == 36
            fig.canvas.draw()
            for ax in fig.axes:
                lo, hi = ax.get_ylim()
                assert lo < 0.5 and hi > 8
            assert (
                not fig.legends[0]
                .get_window_extent()
                .overlaps(fig.texts[0].get_window_extent())
            )
        finally:
            plt.close(fig)

    book.figure = verify
    charts._plot_covariance(book, blocks)
