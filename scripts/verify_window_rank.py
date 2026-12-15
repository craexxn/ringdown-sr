"""Cross-check only the selected Manjaro 001 trees with experimental mpmath intervals.

The post hoc checks use literal binary64 constants and the two fixed grids.
A denominator sign change detects a hole, without classifying removability.
This numerical cross-check supplements the MPFR evidence and never selects a fit.
"""

import argparse
import hashlib
import json
import math
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path

import mpmath as mp
import window_rank
from mpmath.ctx_iv import MPIntervalContext

DIGEST = "009c98c8984105e5810544b38ed8d26b8c85ef5d8228071b1f9d4ec151456f41"
GRIDS = {
    "hankel": [[1, 33, 65], [33, 65, 97], [65, 97, 129]],
    "sum_grid": [[3, 37, 77], [35, 69, 109], [93, 127, 167]],
}


def require(ok, label):
    if not ok:
        raise ValueError(f"Window rank mismatch: {label}")


def bounds(value):
    """Read dyadic mpmath endpoints exactly, avoiding decimal or float casts."""

    def endpoint(raw):
        sign, mantissa, exponent, bits = map(int, raw)
        require(bits >= 0 and abs(exponent) <= 40000, "invalid dyadic endpoint")
        return (-1) ** sign * mantissa * Q(2) ** exponent

    return tuple(map(endpoint, value._mpi_))


def ref_bounds(interval):
    def rational(v):
        return Q(int(v["numerator_hex"], 16), int(v["denominator_hex"], 16))

    return rational(interval["lower"]), rational(interval["upper"])


def constant(node):
    require(node["kind"] == "constant", "constant")
    return Q.from_float(float.fromhex(node["value_hex"]))


def evaluate(iv, tree, t):
    if tree["kind"] == "variable":
        require(tree["index"] == 1, "time index")
        return t
    if tree["kind"] == "constant":
        c = constant(tree)
        x = iv.mpf(c.numerator) / c.denominator
        require(bounds(x) == (c, c), "inexact constant")
        return x
    require(tree["kind"] == "operator", "tree node")
    op = tree["operator"]
    xs = [evaluate(iv, c, t) for c in tree["children"]]
    if op in ("sin", "cos", "exp"):
        return getattr(iv, op)(xs[0])
    x, y = xs
    if op == "+":
        return x + y
    if op == "-":
        return x - y
    if op == "*":
        return x * y
    if op == "/":
        if 0 in y:
            raise ZeroDivisionError("Potential zero in denominator")
        return x / y
    raise ValueError(op)


def determinant(rows):
    (a, b, c), (d, e, f), (g, h, i) = rows
    return a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)


def controls(iv):
    for name, grid in GRIDS.items():
        times = [[iv.mpf(k) / 8192 for k in row] for row in grid]
        quadratic = determinant([[x * x for x in row] for row in times])
        exact = {
            "hankel": -8 * Q(32, 8192) ** 6,
            "sum_grid": Q(-2 * 32 * 90 * 58 * 34 * 74 * 40, 8192**6),
        }[name]
        require(bounds(quadratic) == (exact, exact), "quadratic control")
        damped = determinant(
            [[iv.exp(-256 * x) * iv.cos(1280 * x) for x in row] for row in times]
        )
        require(0 in damped, "single-mode control")


def sign(pair):
    low, high = pair
    return 1 if low > 0 else -1 if high < 0 else 0


def rank(iv, tree, proof, side, cid, counts):
    def compare(value, ref, role, label):
        require(ref is not None, label)
        a, b = ref_bounds(ref)
        x, y = bounds(value)
        require(a <= x <= y <= b, f"{label} {role} containment")
        # Containment also establishes overlap, including exact point values.
        counts[side, role + "_overlap"] += 1
        counts[side, role + "_nested"] += 1

    require(proof["precision_bits"] == 128 and proof["status"] == "excluded", cid)
    require(proof["certificates"].keys() == GRIDS.keys(), cid)
    counts[side, "formulas"] += 1
    for name, grid in GRIDS.items():
        label = f"{cid} {side} {name}"
        values = {k: evaluate(iv, tree, iv.mpf(k) / 8192) for row in grid for k in row}
        det = determinant([[values[k] for k in row] for row in grid])
        cert = proof["certificates"][name]
        require(
            cert["time_numerators"] == grid and cert["time_denominator_s"] == 8192,
            label,
        )
        require(
            set(cert["values"]) == set(map(str, values))
            and cert["status"] == "excluded",
            label,
        )

        for k, value in values.items():
            compare(value, cert["values"][str(k)], "values", label)
        compare(det, cert["determinant"], "det", label)
        s, t = sign(bounds(det)), sign(ref_bounds(cert["determinant"]))
        require(s == t != 0, label)
        counts[side, name, s, t] += 1


def denominators(node):
    for sub in node.get("children", []):
        yield from denominators(sub)
    if node.get("operator") == "/":
        yield node["children"][1]


def bracket(iv, node, end):
    """Depth-first subdivision, independent of the MPFR queue and its witnesses."""

    def point(q):
        return iv.mpf(q.numerator) / q.denominator

    def signed(t):
        x = evaluate(iv, node, point(t))
        return 1 if x > 0 else -1 if x < 0 else 0

    stack = [(Q(0), end, 0)]
    for _ in range(4096):
        if not stack:
            return None
        a, b, depth = stack.pop()
        try:
            rng = evaluate(iv, node, iv.mpf([point(a).a, point(b).b]))
        except ZeroDivisionError:
            # No continuity claim is possible over an inner division by zero.
            rng = None
        if rng is not None:
            if 0 not in rng:
                continue
            s, t = signed(a), signed(b)
            if s * t == -1:
                for _ in range(50):
                    mid = (a + b) / 2
                    m = signed(mid)
                    if m == s:
                        a = mid
                    elif m == t:
                        b = mid
                    else:
                        break
                return a, b
        require(depth < 24, "unresolved denominator subdivision")
        mid = (a + b) / 2
        stack.extend([(mid, b, depth + 1), (a, mid, depth + 1)])
    raise ValueError("Unresolved denominator box limit.")


def domains(iv, tree, proofs, witnesses, side, cid, counts, lines):
    periods = {"common": Q(1, 40)}
    if side == "long":
        periods["full"] = Q(1, 20)
    require(periods.keys() == proofs.keys() == witnesses.keys(), cid)
    for period, end in periods.items():
        original = proofs[period]["domain"]["status"]
        intervals = (bracket(iv, node, end) for node in denominators(tree))
        crossing = next((pair for pair in intervals if pair is not None), None)
        expected = "proven_zero" if crossing else "unresolved"
        require(
            witnesses[period]["status"] == expected,
            f"{cid} {side} {period} denominator",
        )
        status = "denominator_crossing" if crossing else "nonzero"
        counts[side, period, original, status] += 1
        if crossing:
            require(original != "defined_everywhere", cid)
            a, b = crossing
            lines.append(
                (side, cid, period, original, status, "ms", 1000 * a, 1000 * b)
            )
        elif original == "unresolved":
            lines.append(("No denominator zero", cid, side, period))


def alias_example(tree):
    """c/exp(bt) times (at/cos(wt) + cos(vt)) has simple poles at positive cosine zeros."""

    def unpack(node, op):
        require(node["operator"] == op, "alias example tree")
        return node["children"]

    c, ratio = unpack(tree, "*")
    top, bot = unpack(ratio, "/")
    (exponent,) = unpack(bot, "exp")
    t, b = unpack(exponent, "*")
    left, right = unpack(top, "+")
    num, den = unpack(left, "/")
    a, t0 = unpack(num, "*")
    (angle,) = unpack(den, "cos")
    t1, w = unpack(angle, "*")
    (other,) = unpack(right, "cos")
    v, t2 = unpack(other, "*")
    require(t0 == t1 == t2 == t == {"kind": "variable", "index": 1}, "alias time")
    require(constant(c) != 0 and constant(a) != 0 and constant(b) > 0, "alias factors")
    w, v = abs(constant(w)), abs(constant(v))
    for ms in (25, 50):
        # 333/106 < pi < 355/113 suffices to determine both floors.
        low = w * Q(ms, 1000) / Q(355, 113) + Q(1, 2)
        high = w * Q(ms, 1000) / Q(333, 106) + Q(1, 2)
        require(int(low) == int(high), "pole count")
        print("signal_200_4ms-ar1-19 long", ms, "ms pole count", int(low))
    f = float(v) / (2 * math.pi)
    print(
        "Other cosine frequency in Hz",
        f,
        "absolute folded frequency in Hz",
        abs(math.remainder(f, 4096)),
    )


def verify(final):
    raw = (final / "results.json").read_bytes()
    require(hashlib.sha256(raw).hexdigest() == DIGEST, "results.json SHA-256")
    records = json.loads(raw)["records"]
    iv = MPIntervalContext()
    iv.dps = 80
    controls(iv)
    ranks, holes, lines = Counter(), Counter(), []
    for record in records:
        cid = record["case_id"]
        for side in ("short", "long"):
            arm = record[side]
            if arm["candidate"] is None:
                continue
            tree = arm["candidate"]["tree"]
            proof = window_rank.check(tree, long=side == "long")
            rank(iv, tree, proof, side, cid, ranks)
            domains(
                iv, tree, arm["proofs"], proof["denominators"], side, cid, holes, lines
            )
    require(
        len(records) == 80
        and ranks["short", "formulas"] == 78
        and ranks["long", "formulas"] == 79,
        "inventory",
    )
    require(holes.total() == 236, "domain inventory")
    print(mp.__version__, iv.dps, iv.prec)
    for key, n in sorted(ranks.items()):
        print(*key, n)
    for line in lines:
        print(*line)
    for key, n in sorted(holes.items()):
        print(*key, n)
    (example,) = (r for r in records if r["case_id"] == "signal_200_4ms-ar1-19")
    alias_example(example["long"]["candidate"]["tree"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "final", type=Path, help="Directory containing scientific results.json"
    )
    verify(parser.parse_args().final)
