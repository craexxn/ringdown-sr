"""Small deterministic controls for thesis point identity and example diagnostics."""

import csv
import gzip
import io
import math
from pathlib import Path

import numpy as np
import pytest
from test_structure_proof import T, op, q

from ringdown_sr import assessment_sources, main_study_assessment, main_study_inputs
from ringdown_sr.symbolic import evaluate_tree


@pytest.fixture
def modules(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    from thesis_export import cases, points

    return cases, points


@pytest.fixture
def sample():
    data = main_study_inputs.derive_common_inputs()[0]
    arrays = main_study_inputs.common_for_case(data, main_study_inputs.case_specs()[0])
    arrays["observed"] = np.full(103, 2.0, dtype=float)
    selected = {
        "display_equation": "0",
        "tree": q(0.0),
        "prediction": [0.0] * 103,
        "residual": [2.0] * 103,
    }
    refs = main_study_assessment._references(arrays)
    record = {
        "primary": {"reason": None},
        "original_candidate": selected,
        "amplitude": 1.0,
        "reference_binding": {
            k: {j: assessment_sources.fingerprint(a) for j, a in r.items()}
            for k, r in refs.items()
        },
        "errors": {
            k: main_study_assessment.curve_metrics(
                np.zeros_like(r["truth"]), r["truth"], 1.0
            )
            for k, r in refs.items()
        },
        "diagnostics": {"ordinary_mse": {"value": 4.0}},
    }
    return arrays, record


def test_lossless_points_with_native_identity(modules, sample):
    _, points = modules
    arrays, record = sample
    rows = points.replay(record, arrays)
    raw = points._compressed(rows, "a" * 64)
    assert raw == points._compressed(rows, "a" * 64)
    data = list(csv.DictReader(io.StringIO(gzip.decompress(raw).decode())))
    assert len(data) == 103 + 1024 * 2 + 2
    assert {r["package_sha256"] for r in data} == {"a" * 64}
    assert [float(r["observed"]) for r in data[:103]] == [2.0] * 103
    assert all(r["prediction_origin"] == "stored_native" for r in data[:103])
    assert [float(r["time_s"]) for r in data if r["grid"] == "main"] == arrays[
        "main_time_s"
    ].tolist()
    assert [float(r["truth"]) for r in data if r["grid"] == "main"] == arrays[
        "main_truth"
    ].tolist()
    assert all(float(r["residual"]) == -float(r["truth"]) for r in data)


@pytest.mark.parametrize("role", ["native", "tree", "grid"])
def test_swapped_plot_data_fails(modules, sample, role):
    _, points = modules
    arrays, record = sample
    if role == "native":
        arrays["observed"][5] = 3.0
    elif role == "tree":
        record["original_candidate"]["tree"] = q(1.0)
    else:
        arrays["main_truth"] = np.zeros(1024) + 1.0
    with pytest.raises(ValueError):
        points.replay(record, arrays)


def test_native_alias_identity_and_offgrid_difference(modules):
    cases, _ = modules
    tree = op("cos", op("*", T, q(math.tau * (2 * 4096 + 128))))
    f, alias, variant = cases._alias(tree)
    assert f == 8320 and alias == 128
    assert tree != variant
    # Up to 102 periods pairs give phase of order 1300 radians. The bound
    # allows five binary64 ulps of that largest phase, since |cos'| <= 1.
    t = np.arange(103) / 4096
    np.testing.assert_allclose(
        evaluate_tree(tree, t),
        evaluate_tree(variant, t),
        rtol=0,
        atol=5 * math.ulp(math.tau * f * t[-1]),
    )
    mid = np.array([0.25 / 4096])
    assert abs(evaluate_tree(tree, mid)[0] - evaluate_tree(variant, mid)[0]) > 1.9


def test_pole_is_more_than_a_zero_denominator(modules):
    cases, _ = modules
    den = op("-", q(0.0125), T)
    inverse = op("+", q(1), op("/", q(1), den))
    (cert,) = cases._poles(inverse, "E4096")
    assert cert["left_s"] < 0.0125 < cert["right_s"]
    assert cert["den_left_sign"] == 1 and cert["den_right_sign"] == -1
    with pytest.raises(ValueError, match="Unproven pole"):
        cases._poles(op("+", q(1), op("/", den, den)), "E4096")


def test_cosine_roots_and_error_contribution(modules):
    cases, _ = modules
    den = op("+", q(0), op("cos", op("*", T, q(math.tau * 40))))
    pair = cases._poles(op("-", q(1), op("/", q(2), den)), "E64")
    assert [p["time_s"] for p in pair] == pytest.approx(
        [0.00625, 0.01875], abs=math.ulp(0.025), rel=0
    )
    grid = {"prediction": np.array([3.0, 4.0]), "truth": np.zeros(2)}
    assert cases._share(grid, 0) == 36


def test_exponential_denominator(modules):
    cases, _ = modules
    denominator = op("-", op("exp", op("*", T, q(-100))), q(0.25))
    model = op("*", op("/", op("cos", T), denominator), op("exp", T))
    (cert,) = cases._poles(model, "50")
    assert cert["left_s"] < math.log(4) / 100 < cert["right_s"]
    assert cert["numerator_sign"] == 1


def test_plot_segments_do_not_cross_the_pole(modules):
    from matplotlib.figure import Figure

    cases, _ = modules
    tree = op("/", q(1), op("-", T, q(0.01)))
    data = []
    ax = Figure().subplots()
    cases._near(ax, data, "example", tree, "E64", 0.01, 1e-6)
    assert min(r["time_s"] for r in data if r["origin"] == "rechts") > 0.01
    assert max(r["time_s"] for r in data if r["origin"] == "links") < 0.01
    assert len(ax.lines) == 3
    assert all(
        min(line.get_xdata()) >= 0 or max(line.get_xdata()) <= 0 for line in ax.lines
    )


def test_unavailable_measurements_stay_unavailable(modules, sample):
    _, points = modules
    arrays, record = sample
    reason = "reference_width_exceeds_bound"
    record["primary"]["reason"] = reason
    record["original_candidate"] = None
    record["errors"] = {
        k: main_study_assessment._unavailable(reason) for k in record["errors"]
    }
    rows = points.replay(record, arrays)
    assert len(rows) == 2153
    assert all(r["prediction"] is None and r["reason"] == reason for r in rows)


def test_table_audit_matches_by_identity_not_order(modules, tmp_path):
    cases, _ = modules
    from thesis_export.book import Book

    book = Book(tmp_path)
    rows = [{"id": f"{n}.{a}"} for n in (3, 27) for a in ("E64", "E4096")]
    book.tables["example_grids"] = rows
    lines = [
        f"{r['id'].replace('.', ' ')}  {i},00 %  1,00 %  2,00 %"
        for i, r in enumerate(rows)
    ]
    book.pdf_pages[56] = "\n".join(reversed(lines))
    cases._audit_table(book)
    assert len(book.cells) == 12
    assert book.cells[0]["key"] == "example_grids.27.E4096.training"
    assert book.cells[0]["printed"] == "3,00"
    book.pdf_pages[56] = "\n".join(lines[1:] + [lines[1]])
    cases._audit_table(book)
    assert len(book.issues) == 1
