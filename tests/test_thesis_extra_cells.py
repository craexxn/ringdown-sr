"""Artificial block designs and syntax controls for manuscript calculations."""

from pathlib import Path

import pytest


@pytest.fixture
def case(monkeypatch, tmp_path):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    from thesis_export import extra_cells
    from thesis_export.book import Book

    return extra_cells, Book(tmp_path)


def test_paired_subset_median_is_not_marginal(case):
    module, book = case
    book.datasets["h1_blocks"] = [
        {
            "hz": 42,
            "block": i,
            "contrast": "E64_minus_O_25",
            "left": left,
            "right": right,
            "value": left - right if left is not None else None,
            "reason": "missing" if left is None else None,
        }
        for i, (left, right) in enumerate(
            zip([5, 12, 4, 8, 20, 1, None], [4, 2, 1, 7, 8, 3, 200], strict=True), 1
        )
    ]
    module._paired(book)
    # Differences are 1, 10, 3, 1, 12, -2. Neither marginal includes the orphan.
    assert book.tables["h1_pairs"][0] == {
        "id": "42 · E64 − O 25",
        "pairs": "6/7",
        "left_median": 6.5,
        "right_median": 3.5,
        "range": 14,
    }
    assert book.metrics["h1_location.42.delta.median"]["value"] == 2
    assert book.metrics["h1_location.42.delta.mean"]["value"] == 25 / 6


@pytest.mark.parametrize("change", [{"block": 2}, {"value": -1}, {"left": None}])
def test_pair_integrity(case, change):
    module, _ = case
    rows = [
        {"block": i, "left": 1, "right": 0, "value": 1, "reason": None}
        for i in range(1, 8)
    ]
    rows[0].update(change)
    with pytest.raises(ValueError):
        module._complete_pairs(rows)


def test_design_intersection_counts_actual_blocks(case):
    module, book = case
    source = book.datasets["h1_metrics"] = [
        {
            "frequency_hz": 42,
            "n": 103,
            "arm": a,
            "block": b,
            "amplitude": 2,
            "L25": None if b == index + 1 else 0,
        }
        for index, a in enumerate(("O", "E64"))
        for b in range(1, 8)
    ]
    module._design(book)
    assert book.metrics["h1_design.42.25.pairs"]["value"] == "5/7"
    source[-1]["amplitude"] = 3
    with pytest.raises(ValueError, match="amplitude"):
        module._design(book)


def test_tree_constants_only_are_masked(case):
    module, _ = case
    a, b, c = (
        {"kind": "constant", "value_hex": "0x1p+0"},
        {"kind": "constant", "value_hex": "0x1p+1"},
        {"kind": "variable", "index": 1},
    )

    def signature(*args):
        return list(
            module._preorder(
                {
                    "kind": "operator",
                    "arity": 2,
                    "operator": "-",
                    "operator_index": 2,
                    "children": args,
                }
            )
        )

    assert signature(a, c) == signature(b, c)
    assert signature(a, c) != signature(c, a)
    with pytest.raises(ValueError, match="arity"):
        signature(a)


def test_pilot_without_archive_is_unknown(case):
    module, book = case
    book.tables["pilot_confirmation"] = [
        {"id": "test", "planned": 3, "long": None, "restart": None}
    ]
    book.metadata["pilot_confirmation"] = {"source": "test"}
    module._pilot(book)
    assert book.metrics["pilot_counts.test.long"]["value"] is None


def test_thesis_exact_references(case):
    module, book = case
    module._exact_values(book)
    assert book.metrics["crosscheck.diagonal"]["value"] == "1/2"
    assert book.metrics["crosscheck.transposed"]["value"] == "1/5"
    assert book.metrics["crosscheck.intercept"]["value"] == "11/7"


def test_thesis_four_operand_fraction(case):
    module, _ = case
    rows = [
        {
            "block": n,
            "term1": x,
            "term2": 0,
            "term3": 0,
            "term4": 0,
            "value": x,
            "reason": None,
        }
        for n, x in enumerate([-0.25, 0.25, 0.251] + [0.4] * 27, 1)
    ]
    rows[3].update(term1=None, value=None, reason="diagnosis")
    assert module._zoom(rows) == "2/29"
    with pytest.raises(ValueError, match="block"):
        module._zoom(rows[:-1])
    rows[0]["term3"] = 1
    with pytest.raises(ValueError, match="contrast"):
        module._zoom(rows)


def test_thesis_plan_separates_h1_from_synthetic_controls(case):
    module, book = case
    module._plan(book)
    assert book.metrics["plan.control.windows"]["value"] == 128
    assert (
        book.metrics["plan.train.stop"]["value"]
        - book.metrics["plan.train.start"]["value"]
        == book.metrics["plan.train.length"]["value"]
    )
    assert (
        book.metrics["plan.second.R.members"]["value"]
        * book.metrics["plan.second.R.iterations"]["value"]
        == book.metrics["plan.second.L.members"]["value"]
        * book.metrics["plan.second.L.iterations"]["value"]
    )
