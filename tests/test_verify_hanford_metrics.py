"""Known-answer controls for the post-selection H1 arithmetic audit."""

import math
from pathlib import Path

import numpy as np
import pytest


@pytest.fixture
def audit(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    import verify_hanford_metrics

    return verify_hanford_metrics


def test_direct_solve_for_signed_reference_and_common_weighted_error(audit):
    h = np.array([1.0, 0])
    y = np.array([1.0, 4])
    matrix = np.array([[2.0, 1], [1, 2]])
    for weighted, amplitude, loss in [(False, 1, 1), (True, -1, 1 / 3)]:
        result = audit.direct(h, y, 3 * h, matrix, weighted, np.array([0.0, 3]))
        # The error (-3,3) and fitting residual (1,1) lie in eigenspaces
        # of variance 1 and 3. The injected signal has squared norm 6.
        assert result["weighted_relative_l2"] == pytest.approx(math.sqrt(3))
        assert result["loss"] == pytest.approx(loss)
        assert result["reference_amplitude"] == pytest.approx(amplitude)


def test_late_information_from_correlation_even_for_zero_tail(audit):
    matrix = np.eye(205)
    matrix[0, 103] = matrix[103, 0] = 0.5
    h = np.zeros(205)
    h[0] = 1
    # Inverse variance 1 in the leading block and 4/3 in the full matrix.
    result = audit.direct(h, -2 * h, h, matrix, True, None)
    assert result == pytest.approx(
        {"extra_information_fraction": 0.25, "reference_amplitude": -2}
    )


def test_missing_pair_and_reversed_difference(audit):
    left = [1, None, 2, 0, 4, None, 1]
    right = [1, None, None, 2, 3, 2, None]
    deltas = [0, None, None, -2, 1, None, None]
    rows = [
        {
            "block": i + 1,
            "left": x,
            "right": y,
            "value": v,
            "reason": None if v is not None else "missing",
        }
        for i, (x, y, v) in enumerate(zip(left, right, deltas, strict=True))
    ]
    saved = {
        "values": rows,
        "planned": 7,
        "available": 3,
        "unavailable": 4,
        "negative": 1,
        "positive": 1,
        "equal": 1,
        "minimum": -2,
        "maximum": 1,
        "range": 3,
        "median": 0,
        "mean": -1 / 3,
        "sample_sd": math.sqrt(7 / 3),
        "conditional_on_available_pairs": True,
        "pair_availability": {
            "both_available": 3,
            "both_unavailable": 1,
            "only_left_available": 2,
            "only_right_available": 1,
        },
    }
    audit.compare_pairs(left, right, saved, audit.Comparisons())
    rows[3]["value"] = 2
    with pytest.raises(ValueError, match="pair delta"):
        audit.compare_pairs(left, right, saved, audit.Comparisons())


def test_authenticate_before_computing(audit, tmp_path):
    (tmp_path / "checksums.json").write_text("{}")
    with pytest.raises(ValueError, match="checksums.json"):
        audit.verify(tmp_path, None, None)
