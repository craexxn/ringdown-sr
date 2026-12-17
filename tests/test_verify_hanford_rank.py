"""Conservative interval checks for the supplementary H1 audit."""

from fractions import Fraction
from pathlib import Path

import pytest

from ringdown_sr.structure_algebra import TIME, Algebra, Unresolved


@pytest.fixture
def audit(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    import verify_hanford_rank

    return verify_hanford_rank


def test_tail_enclosure_includes_nonzero_values_and_checks_upper_limit(audit):
    a = audit.TailBounds()
    tail = a.node("exp", a.q(-(2**60)))
    with pytest.raises(Unresolved, match="interval_arithmetic_limit"):
        Algebra().interval(tail, 128)
    assert a.interval(tail, 128) == (0, Fraction(1, 2**256))
    with pytest.raises(Unresolved, match="zero_denominator"):
        a.interval(a.node("inv", tail), 128)
    exp_t = a.node("exp", TIME)
    assert a.interval(exp_t, 128, (-300, -256)) == (0, Fraction(1, 2**256))
    assert a.interval(exp_t, 128, (-300, 0))[1] == 1


def test_quadratic_plus_constant_tail_has_known_hankel_determinant(audit):
    a = Algebra()
    tail = a.node("exp", a.q(-(2**60)))
    expr = a.node("add", a.node("mul", TIME, TIME), tail)
    grid = audit.independent.GRIDS["hankel"]
    c = audit.supplement(expr, grid)
    # A constant addition leaves the determinant of (u_i+v_j)^2 unchanged.
    lo, hi = audit.independent.ref_bounds(c["determinant"])
    assert lo <= -8 * Fraction(32, 8192) ** 6 <= hi < 0
    with pytest.raises(ValueError, match="includes zero"):
        audit.supplement(tail, grid)


def test_closed_denominator_boxes_and_file_binding(audit, tmp_path):
    a = Algebra()
    end = Fraction(1, 40)
    audit.check_nonzero([("d", a.node("add", TIME, a.q(1)))], end)
    for zero in (0, end / 2, end):
        with pytest.raises(ValueError, match="Unresolved denominator"):
            audit.check_nonzero([("d", a.node("add", TIME, a.q(-zero)))], end)
    (tmp_path / "results.json").write_text("{}")
    with pytest.raises(ValueError, match="SHA-256"):
        audit.verify(tmp_path)
