"""Small algebraic references independent of the four observed data sets."""

from fractions import Fraction
from pathlib import Path

import pytest
from test_structure_proof import T, op, q

from ringdown_sr.main_study_assessment import topology_descriptor
from ringdown_sr.structure import _validated_tree
from ringdown_sr.structure_algebra import Unresolved


@pytest.fixture
def modules(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    from thesis_export import family, tree_evidence

    return family, tree_evidence


def test_ordered_constants_and_missing_outputs(modules):
    family, _ = modules
    groups = [
        {"block": n, "descriptor": f"tree-{n}" if n not in (16, 21) else None}
        for n in range(1, 31)
    ]
    result, counts = family._stats(groups, 30)
    assert result == {
        "planned": 30,
        "available": 28,
        "distinct": 28,
        "max_count": 1,
        "pct": 100 / 30,
    }
    assert None not in counts
    with pytest.raises(ValueError, match="block"):
        family._stats(groups[:-1], 30)
    with pytest.raises(ValueError, match="block"):
        family._stats([groups[0], *groups[:-1]], 30)
    item = topology_descriptor(op("*", T, q(99)))
    assert item == topology_descriptor(op("*", T, q(-1.75)))
    assert item != topology_descriptor(op("*", q(99), T))
    assert item != topology_descriptor(op("/", T, q(99)))


def test_only_literal_products_are_counted(modules):
    _, evidence = modules
    cosine = op("cos", op("/", T, q(0.125)))
    envelope = op("exp", op("*", q(-125), T))
    term = op("*", cosine, envelope)
    found = list(evidence._terms(_validated_tree(op("-", q(1), term))))
    assert len(found) == 1
    assert found[0]["path"] == "root/1"
    assert found[0]["tau_ms"] == 8
    assert found[0]["angular_per_s"] == 8
    for other in (op("/", cosine, op("exp", op("*", T, q(125)))), op("*", term, T)):
        assert not list(evidence._terms(_validated_tree(other)))


def test_determinants_and_tail_bounds(modules):
    family, evidence = modules
    # det((a_i+b_j)^2)=-2 times the two Vandermonde products on the grids.
    exact = -8 * Fraction(32, 8192) ** 6
    assert evidence._hankel(op("*", T, T)) == (exact, exact)
    mode = op("*", op("exp", op("*", q(-250), T)), op("cos", op("*", T, q(1256))))
    lo, hi = evidence._hankel(mode)
    assert lo <= 0 <= hi
    tiny = op("exp", q(-100000))
    with pytest.raises(Unresolved, match="interval_arithmetic_limit"):
        evidence._hankel(tiny)
    lo, hi = evidence._hankel(tiny, tail=True)
    assert lo < 0 < hi
    assert family._outward(Fraction(-1, 3000), -3, True) == -0.33334
    assert family._outward(Fraction(-1, 3000), -3, False) == -0.33333


def test_unresolved_and_gap_evidence_are_distinct(modules):
    family, _ = modules
    assert (
        family._domain(
            {"original_domain": "unresolved", "original_reason": "original_domain_gap"}
        )
        == "gap_type_unknown"
    )
    assert (
        family._domain({"original_domain": "unresolved", "original_reason": None})
        == "unresolved"
    )


def test_reject_tree_mismatch_in_historical_use(modules):
    _, evidence = modules
    sample = {
        "source_identity": {
            "case_id": "signal_200_4ms-ar1-01",
            "signal_id": "signal_200_4ms",
            "condition": "ordinary",
            "model": "ar1",
            "block": 1,
        },
        "original_candidate": {"tree": op("*", T, q(1))},
        "topology_descriptor": topology_descriptor(op("*", q(1), T)),
        "supplemental": {},
        "errors": {},
    }
    with pytest.raises(ValueError, match="topology mismatch"):
        evidence.census({"main": {"sections": {}}, "matrix": {"records": [sample]}})


def test_pdf_audit_keeps_actual_values_and_flags_incomplete_rows(modules):
    family, _ = modules
    page = "A 200Hz AR(1) Rref E64 7 11,88% 123,45%"
    rows = family._pdf_rows(page, "shared_patterns")
    assert rows == {"A.1": ["200", "AR(1)", "Rref", "E64", "7", "11,88", "123,45"]}
    line = "200 Hz AR(1) Rref 30 1 4 25 0"
    assert family._pdf_rows(line, "family_origin") == {
        "200.AR(1).ref": ["30", "1", "4", "25", "0"]
    }
    with pytest.raises(ValueError, match="Duplicate manuscript"):
        family._pdf_rows(line + "\n" + line, "family_origin")


def test_syntax_renders_both_subtrees_in_original_order(modules):
    family, _ = modules
    product = op("*", T, q(2))
    tree = op("-", op("cos", product), op("/", q(1), T))
    assert family._syntax(topology_descriptor(tree)) == "(cos((t * □)) - (□ / t))"
