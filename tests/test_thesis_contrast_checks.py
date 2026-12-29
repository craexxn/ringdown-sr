"""Small independent controls for manuscript prose examples."""

import math
from pathlib import Path

import pytest


@pytest.fixture
def checks(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    from thesis_export import contrast_checks

    return contrast_checks


def _recipe(c, op, rows):
    return {
        "operation": op,
        "rows": rows,
        "rows_sha256": c.stamp(rows),
        "planned": len(rows),
    }


def test_interaction_does_not_swap_levels(checks):
    row = {
        "reference_E4096": 7,
        "reference_E64": 4,
        "higher_noise_E4096": 3,
        "higher_noise_E64": 7,
        "reference": 3,
        "higher_noise": -4,
        "I": -7,
        "value": -7,
    }
    assert checks.replay(_recipe(checks, "one", [row])) == -7
    row.update(I=7, value=7)
    with pytest.raises(ValueError, match="level"):
        checks.replay(_recipe(checks, "one", [row]))


def test_strict_joint_counts_missing_and_tied(checks):
    data = [
        {"O": 2, "E64": a, "E512": b, "E4096": c}
        for a, b, c in [(1, 0, 1), (2, 1, 1), (2, 2, 2), (3, 3, 3), (None, 2, 2)]
    ]
    for condition, expected in [("all", "1/4"), ("some", "1/4"), ("none", "1/4")]:
        rows = [{"value": checks._joint(x, condition)} for x in data]
        recipe = _recipe(checks, "fraction", rows)
        assert checks.replay(recipe) == expected
        rows.pop()
        with pytest.raises(ValueError, match="Incomplete"):
            checks.replay(recipe)


def test_grid_control_checks_norm_before_scaling(checks):
    row = {
        "sum_scaled": 1.0,
        "truth_sum": 4.0,
        "scale": 3.0,
        "archived": 1.5,
        "multiplier": 100,
        "grid": "support",
        "value": 1.5,
    }
    assert checks.replay(_recipe(checks, "norm", [row])) == 150
    row["truth_sum"] = 1.0
    with pytest.raises(ValueError, match="support"):
        checks.replay(_recipe(checks, "norm", [row]))


def test_alias_and_ordered_original(checks):
    angle = {
        "kind": "operator",
        "operator": "*",
        "children": [
            {"kind": "variable"},
            {"kind": "constant", "value_hex": (-6 * math.pi).hex()},
        ],
    }
    tree = {"kind": "operator", "operator": "cos", "children": [angle]}
    row = {"tree": tree, "sampling_hz": 4, "value": 1}
    assert checks.replay(_recipe(checks, "tree.alias", [row])) == 1
    angle["children"].reverse()
    with pytest.raises(ValueError, match="angular"):
        checks.replay(_recipe(checks, "tree.alias", [row]))
