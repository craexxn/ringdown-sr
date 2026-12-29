"""Small independent examples for the block, signal and information worksheets."""

from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest


@pytest.fixture
def modules(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    from thesis_export import operands, operands_h1, operands_points, operands_synthetic

    return operands, operands_h1, operands_points, operands_synthetic


def _pairs():
    return [
        {"left": 0, "right": 10, "value": -10, "reason": None},
        {"left": 5, "right": 4, "value": 1, "reason": None},
        {"left": 50, "right": 50, "value": 0, "reason": None},
        {"left": None, "right": 90, "value": None, "reason": "missing left"},
    ]


def _recipe(op, rows, key="median"):
    return {
        "planned": len(rows),
        "operation": key,
        "rows": rows,
        "rows_sha256": op.stamp(rows),
    }


def test_complete_pairs_counts_and_order_of_medians(modules):
    op, *_ = modules
    rows = _pairs()
    for key, expected in {
        "negative_fraction": "1/3",
        "positive_fraction": "1/3",
        "equal": 1,
        "pairs": "3/4",
        "median": 0,
        "difference_medians": -5,
        "mean": -3,
        "only_short": 1,
    }.items():
        assert op.replay(_recipe(op, rows, key)) == expected
    assert op.statistic("lower", rows, confidence=0.975) is None
    assert op.statistic("lower", rows[:3], confidence=0.975) < -3
    assert (
        op.statistic("sample_sd", [{"value": v} for v in (1e196, 0, -1e196)]) == 1e196
    )


def test_replay_rejects_reordered_and_inconsistent_inputs(modules):
    op, *_ = modules
    rows = _pairs()
    recipe = _recipe(op, rows)
    with pytest.raises(ValueError, match="block count"):
        op.replay({**recipe, "rows": rows[:-1]})
    with pytest.raises(ValueError, match="pairing"):
        op.replay({**recipe, "rows": rows[::-1]})
    rows[0]["value"] = 10
    with pytest.raises(ValueError, match="paired difference"):
        op.replay(_recipe(op, rows))
    rows[0].update(value=-10, term1=5, term2=5, term3=5, term4=15)
    with pytest.raises(ValueError, match="intermediate"):
        op.replay(_recipe(op, rows))
    rows[0]["term3"] = 25
    rows[-1]["reason"] = None
    with pytest.raises(ValueError, match="exclusion"):
        op.replay(_recipe(op, rows))


def test_equal_numbers_cannot_hide_arm_or_level_swap(modules):
    op, _, _, syn = modules
    ids = [syn._uid("a", syn.REF, arm) for arm in ("K", "O")]
    uses = [
        {
            "hz": 200,
            "noise": "white",
            "block": 1,
            "L25": 1,
            "use_id": uid,
            "package_id": uid,
            "source_path": "fixture",
        }
        for uid in ids
    ]
    reg = op.Registry(SimpleNamespace(datasets={"uses": uses}))
    row = {
        "contrast": "K-O",
        "level": syn.REF,
        "case_id": "a",
        "hz": 200,
        "model": "white",
        "block": 1,
        "left": 1,
        "right": 1,
        "term1": 1,
        "term2": 1,
        "value": 0,
        "reason": None,
        "use_id_1": ids[0],
        "use_id_2": ids[1],
    }
    assert syn._rows(reg, [row])[0]["value"] == 0
    with pytest.raises(ValueError, match="Unpaired arm operands"):
        syn._rows(reg, [{**row, "left": 4, "right": 4}])
    for uid in (ids[1], syn._uid("a", syn.HIGH, "K")):
        with pytest.raises(ValueError, match="Unpaired arm"):
            syn._rows(reg, [{**row, "use_id_1": uid}])
    with pytest.raises(ValueError, match="Duplicate use"):
        op.Registry(SimpleNamespace(datasets={"uses": uses * 2}))


def test_scalar_reduction_checks_grid_and_handles_interior_peak(modules, tmp_path):
    _, _, points, _ = modules
    path = tmp_path / "test.csv"
    header = "grid,index_zero_based,time_s,truth,prediction,reason\n"
    path.write_text(header + "main,0,0,1,1,\nmain,1,0.5,0,1e196,\n")
    use = {"use_id": "u", "points": path.name, "L25": 1e196, "reason": None}
    result = points.measure(path, use, [0, 0.5])
    assert result["sum_scaled_error_squared"] == 1 and result["direct"] == 1e196
    with pytest.raises(ValueError, match="Unpaired L25"):
        points.measure(path, use, [0, 0.25])
    with pytest.raises(ValueError, match="Incomplete L25"):
        points.measure(path, use, [0, 0.5, 1])
    path.write_text(header + "main,0,0,1,,failed\n")
    assert (
        points.measure(path, {**use, "L25": None, "reason": "failed"}, [0])["direct"]
        is None
    )


def test_nested_information_accounts_for_cross_covariance(modules):
    _, h1, *_ = modules
    h = np.zeros(205)
    h[0] = 1
    matrix = np.eye(205)
    matrix[0, 103] = matrix[103, 0] = 0.5
    # h has no tail energy, but the last samples help separate the correlated noise.
    z, r = h1.information(matrix, h)
    assert z[103] == pytest.approx(-1 / np.sqrt(3))
    assert r["prefix"] == r["LU_prefix"] == 1
    assert r["extra"] == pytest.approx(1 / 3)
    assert r["LU_fraction"] == pytest.approx(0.25)
    assert h1.calibration_value(
        {"operation": "information", "rows": [r]}
    ) == pytest.approx(25)
