"""Post hoc single-mode exclusions and original denominator witnesses.

The addition formulas factor g(u_i + v_j) for a single damped sinusoid
through two columns. A nonzero 3-by-3 determinant inside the common first
25 ms therefore excludes identity on either window. Zero proves nothing.
"""

from collections import deque
from fractions import Fraction
from itertools import product

from ringdown_sr import assessment_sources as sources
from ringdown_sr.structure import _validated_tree
from ringdown_sr.structure_algebra import TIME, Algebra, Unresolved, rational_record

BITS = 128
MAX_BOXES = 128
DENOMINATOR = 8192
GRIDS = {
    "hankel": ((0, 32, 64), (1, 33, 65)),
    "sum_grid": ((0, 32, 90), (3, 37, 77)),
}


def _expression(node, algebra, denominators, path="root"):
    """Translate literally, retaining even denominators that would cancel."""
    if node.kind == "constant":
        return algebra.q(node.value)
    if node.kind == "variable":
        return TIME
    children = [
        _expression(c, algebra, denominators, f"{path}/{i}")
        for i, c in enumerate(node.children)
    ]
    op = node.operator
    if op == "-":
        children[1] = algebra.node("mul", algebra.q(-1), children[1])
        op = "+"
    elif op == "/":
        denominators.append((f"{path}/1", children[1]))
        children[1] = algebra.node("inv", children[1])
        op = "*"
    return algebra.node({"+": "add", "*": "mul"}.get(op, op), *children)


def _determinant(a, b, c):
    """Enclose all six signed products by exact rational corner extrema."""
    low = high = Fraction(0)
    for j in range(3):
        for sign in (-1, 1):
            corners = product(a[j], b[(j + sign) % 3], c[(j - sign) % 3])
            terms = [sign * x * y * z for x, y, z in corners]
            low += min(terms)
            high += max(terms)
    return low, high


def _bounds(low, high):
    return {"lower": rational_record(low), "upper": rational_record(high)}


def _certificate(expr, u, v):
    ticks = [[x + y for y in v] for x in u]
    result = {
        "time_numerators": ticks,
        "time_denominator_s": DENOMINATOR,
        "values": {},
        "determinant": None,
        "status": "unresolved",
        "reason": None,
    }
    algebra = Algebra()
    values = {}
    for k in sorted({k for row in ticks for k in row}):
        t = Fraction(k, DENOMINATOR)
        try:
            values[k] = algebra.interval(expr, BITS, time=(t, t))
            result["values"][str(k)] = _bounds(*values[k])
        except Unresolved as error:
            result["reason"] = str(error)
            result["values"][str(k)] = None
    if result["reason"] is None:
        rows = [[values[k] for k in row] for row in ticks]
        low, high = _determinant(*rows)
        result["determinant"] = _bounds(low, high)
        if low > 0 or high < 0:
            result["status"] = "excluded"
        else:
            result["reason"] = "determinant_interval_contains_zero"
    return result


def _denominator_check(denominators, end):
    """Certify one original domain hole, with no claim about removability."""
    pending = deque((path, expr, Fraction(0), end) for path, expr in denominators)
    checked = 0
    while pending and checked < MAX_BOXES:
        path, expr, a, b = pending.popleft()
        checked += 1
        algebra = Algebra()
        try:
            # A finite enclosure requires every nested reciprocal to be safe
            # throughout [a,b]. Only then does continuity justify the IVT.
            low, high = algebra.interval(expr, BITS, time=(a, b))
            if not low < 0 < high:
                continue
            left = algebra.interval(expr, BITS, time=(a, a))
            right = algebra.interval(expr, BITS, time=(b, b))
            if left[1] < 0 < right[0] or right[1] < 0 < left[0]:
                return {
                    "status": "proven_zero",
                    "boxes_checked": checked,
                    "path": path,
                    "time_s": _bounds(a, b),
                    "range": _bounds(low, high),
                    "left": _bounds(*left),
                    "right": _bounds(*right),
                }
        except Unresolved:
            pass
        mid = (a + b) / 2
        pending.extend(((path, expr, a, mid), (path, expr, mid, b)))
    return {
        "status": "unresolved",
        "boxes_checked": checked,
        "reason": "box_limit" if pending else "no_certified_sign_change",
    }


def check(tree, *, long=False):
    """Apply the two separate real-formula checks with outward MPFR bounds."""
    denominators = []
    expr = _expression(_validated_tree(tree), Algebra(), denominators)
    certificates = {k: _certificate(expr, *grid) for k, grid in GRIDS.items()}
    excluded = any(c["status"] == "excluded" for c in certificates.values())
    holes = {"common": _denominator_check(denominators, Fraction(1, 40))}
    if long:
        holes["full"] = _denominator_check(denominators, Fraction(1, 20))
    return {
        "status": "excluded" if excluded else "unresolved",
        "tree_sha256": sources.sha256(sources.json_bytes(tree)),
        "precision_bits": BITS,
        "certificates": certificates,
        "denominator_box_limit": MAX_BOXES,
        "denominators": holes,
    }
