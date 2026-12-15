"""Algebraic controls for the post hoc rank and denominator witnesses."""

import json
from fractions import Fraction
from pathlib import Path

import gmpy2
import pytest
from test_structure_proof import T, op, q

from ringdown_sr import assessment_sources as sources
from ringdown_sr.structure import InvalidTreeError


@pytest.fixture
def check(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    from window_rank import check

    return check


def bounds(record):
    return tuple(
        Fraction(int(v["numerator_hex"], 16), int(v["denominator_hex"], 16))
        for v in (record["lower"], record["upper"])
    )


@pytest.mark.parametrize("scale", [1, -1])
def test_quadratic_exact_vandermonde_determinants(check, scale):
    tree = op("*", q(scale), op("*", T, T))
    result = check(tree)
    assert result["status"] == "excluded"
    assert result["tree_sha256"] == sources.sha256(sources.json_bytes(tree))
    assert json.loads(json.dumps(result, allow_nan=False)) == result
    c = result["certificates"]
    assert set(c) == {"hankel", "sum_grid"}
    assert c["hankel"]["time_numerators"] == [[1, 33, 65], [33, 65, 97], [65, 97, 129]]
    assert c["sum_grid"]["time_numerators"] == [
        [3, 37, 77],
        [35, 69, 109],
        [93, 127, 167],
    ]
    # (u+v)^2 = u^2 + 2uv + v^2 gives -2 times the two Vandermonde products.
    determinants = {
        "hankel": -8 * Fraction(32, 8192) ** 6,
        "sum_grid": Fraction(-2 * 32 * 90 * 58 * 34 * 74 * 40, 8192**6),
    }
    for key, expected in determinants.items():
        cert = c[key]
        assert cert["time_denominator_s"] == 8192
        assert cert["status"] == "excluded" and cert["reason"] is None
        assert bounds(cert["determinant"]) == (scale**3 * expected,) * 2
        for k, interval in cert["values"].items():
            assert bounds(interval) == (scale * Fraction(int(k), 8192) ** 2,) * 2


def test_damped_sine_and_cosine_cannot_be_excluded(check):
    angle = op("*", q(1256.637), T)
    signal = op("+", op("cos", angle), op("*", q(0.3), op("sin", angle)))
    tree = op("*", op("exp", op("*", q(-250), T)), signal)
    with gmpy2.context(precision=24, round=gmpy2.RoundDown):
        result = check(tree)
    assert result["status"] == "unresolved"
    for cert in result["certificates"].values():
        low, high = bounds(cert["determinant"])
        assert low <= 0 <= high
        assert cert["reason"] == "determinant_interval_contains_zero"


def test_rank_one_is_not_a_membership_proof(check):
    result = check(q(1))
    assert result["status"] == "unresolved"
    for cert in result["certificates"].values():
        assert bounds(cert["determinant"]) == (0, 0)


def test_original_hole_disables_only_its_grid(check):
    factor = op("-", T, q(1 / 8192))
    tree = op("*", op("/", factor, factor), op("*", T, T))
    result = check(tree)
    h = result["certificates"]["hankel"]
    assert h["status"] == "unresolved"
    assert h["reason"] == "interval_contains_zero_denominator"
    assert h["values"]["1"] is None and h["determinant"] is None
    assert result["certificates"]["sum_grid"]["status"] == "excluded"
    assert result["status"] == "excluded"
    # Even this removable hole must be retained for the original tree.
    assert set(result["denominators"]) == {"common"}
    witness = result["denominators"]["common"]
    assert witness["status"] == "proven_zero" and witness["path"] == "root/0/1"
    assert bounds(witness["time_s"]) == (0, Fraction(1, 40))
    assert bounds(witness["left"])[1] < 0 < bounds(witness["right"])[0]


def test_two_late_zeros_require_subdivision(check):
    a, b = Fraction(1, 32), Fraction(3, 64)
    denominator = op("*", op("-", T, q(a)), op("-", T, q(b)))
    result = check(op("/", q(1), denominator), long=True)["denominators"]
    assert result["common"]["status"] == "unresolved"
    witness = result["full"]
    assert witness["status"] == "proven_zero" and witness["boxes_checked"] > 1
    left, right = bounds(witness["time_s"])
    assert 0 <= left < right <= Fraction(1, 20)
    assert (left < a < right) != (left < b < right)
    for k, t in (("left", left), ("right", right)):
        low, high = bounds(witness[k])
        assert low <= (t - a) * (t - b) <= high
    assert bounds(witness["range"])[0] < 0 < bounds(witness["range"])[1]


def test_jump_across_nested_reciprocal_is_not_a_zero_witness(check):
    d = op("-", T, q(1 / 64))
    # d/d² changes sign only across a discontinuity. d² touches zero.
    denominator = op("/", d, op("*", d, d))
    result = check(op("/", q(1), denominator))
    assert result["denominators"]["common"]["status"] == "unresolved"


def test_no_strict_sign_change_and_finite_box_budget(check):
    for denominator in (T, op("+", q(1), T)):
        result = check(op("/", q(1), denominator))
        assert result["denominators"]["common"]["status"] == "unresolved"
    result = check(op("/", q(1), op("/", T, q(0))))
    assert result["denominators"]["common"] == {
        "status": "unresolved",
        "boxes_checked": result["denominator_box_limit"],
        "reason": "box_limit",
    }


def test_exponent_limit_proves_nothing(check):
    result = check(op("exp", q(100000)))
    assert result["status"] == "unresolved"
    for cert in result["certificates"].values():
        assert cert["determinant"] is None
        assert cert["reason"] == "interval_arithmetic_limit"


def test_invalid_tree_is_an_input_error(check):
    with pytest.raises(InvalidTreeError):
        check({**op("*", T, T), "operator_index": 1})


def test_independent_laplace_expansion_and_bracket(check, tmp_path):
    from collections import Counter

    import verify_window_rank as independent

    (tmp_path / "results.json").write_text("{}")
    with pytest.raises(ValueError, match="SHA-256"):
        independent.verify(tmp_path)
    iv = independent.MPIntervalContext()
    iv.dps = 80
    independent.controls(iv)
    tree = op("*", T, T)
    result = check(tree)
    counts = Counter()
    independent.rank(iv, tree, result, "short", "quadratic", counts)
    assert counts["short", "det_nested"] == 2
    result["certificates"]["sum_grid"]["determinant"]["upper"]["numerator_hex"] = "-0x1"
    result["certificates"]["sum_grid"]["determinant"]["upper"]["denominator_hex"] = (
        "0x1"
    )
    with pytest.raises(ValueError, match="containment"):
        independent.rank(iv, tree, result, "short", "quadratic", counts)
    denominator = op("-", T, q(1 / 64))
    a, b = independent.bracket(iv, denominator, Fraction(1, 40))
    assert a < Fraction(1, 64) < b
