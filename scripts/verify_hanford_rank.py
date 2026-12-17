"""Check the frozen H1 selections and supplement unresolved interval certificates.

Keep original results intact. The same 128-bit MPFR grids suffice once extremely
small positive exponentials have a finite *outer* enclosure. Cross-check all
trees independently with the experimental mpmath intervals used for the
synthetic window comparison. This audit never chooses or changes a formula.
"""

import argparse
import hashlib
import json
from collections import Counter
from fractions import Fraction
from pathlib import Path

import verify_window_rank as independent
import window_rank

from ringdown_sr.structure import _validated_tree
from ringdown_sr.structure_algebra import Algebra

DIGEST = "4bbdf69f04e121df9f5013e043725579b7f3a79da7d7be87241e55362a351238"


class TailBounds(Algebra):
    """For x <= -256, e > 2 implies 0 < exp(x) < 2**-256."""

    def interval(self, expr, precision, time=None):
        if expr.op == "exp" and self.interval(expr.args[0], precision, time)[1] <= -256:
            return Fraction(0), Fraction(1, 2**256)
        return super().interval(expr, precision, time)


def supplement(expr, grid):
    """Recompute every grid value with an outward bound for small tails."""
    values = {}
    for k in sorted({k for row in grid for k in row}):
        t = Fraction(k, 8192)
        values[k] = TailBounds().interval(expr, 128, time=(t, t))
    rows = [[values[k] for k in row] for row in grid]
    lo, hi = window_rank._determinant(*rows)
    if lo <= 0 <= hi:
        raise ValueError("Supplementary determinant still includes zero.")
    return {
        "time_numerators": grid,
        "time_denominator_s": 8192,
        "values": {str(k): window_rank._bounds(*v) for k, v in values.items()},
        "determinant": window_rank._bounds(lo, hi),
        "status": "excluded",
        "reason": None,
    }


def check_nonzero(denominators, end):
    """Cover the closed interval, including shared boundaries of all boxes."""
    for i in range(128):
        span = end * i / 128, end * (i + 1) / 128
        for path, node in denominators:
            lo, hi = Algebra().interval(node, 128, span)
            if lo <= 0 <= hi:
                raise ValueError(f"Unresolved denominator at {path}, {span}.")


def verify(final):
    raw = (final / "results.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("H1 results.json SHA-256 mismatch.")
    iv = independent.MPIntervalContext()
    iv.dps = 80
    independent.controls(iv)
    ranks, domains, lines = Counter(), Counter(), []
    for row in json.loads(raw)["records"]:
        cid = row["case_id"]
        if row["candidate"] is None:
            print("Unavailable", cid)
            continue
        tree = row["candidate"]["tree"]
        side = "long" if row["n"] == 205 else "short"
        denominators = []
        expr = window_rank._expression(_validated_tree(tree), Algebra(), denominators)
        original = row["rank"]
        certs = dict(original["certificates"])
        for name, cert in certs.items():
            if cert["status"] == "unresolved":
                if cert["reason"] != "interval_arithmetic_limit":
                    raise ValueError(f"Unexpected rank issue at {cid}.")
                certs[name] = supplement(expr, independent.GRIDS[name])
                print("Supplement", cid, name, certs[name]["determinant"])
        if not all(c["status"] == "excluded" for c in certs.values()):
            raise ValueError(f"Unresolved grid after supplementary bounds at {cid}.")
        combined = {**original, "certificates": certs, "status": "excluded"}
        independent.rank(iv, tree, combined, side, cid, ranks)
        witnesses = original["denominators"]
        independent.domains(
            iv, tree, row["proofs"], witnesses, side, cid, domains, lines
        )
        for period, proof in row["proofs"].items():
            if (
                proof["domain"]["status"] == "unresolved"
                and witnesses[period]["status"] == "unresolved"
            ):
                check_nonzero(
                    denominators, Fraction(1, 40 if period == "common" else 20)
                )
                print("MPFR nonzero", cid, period)
    print(independent.mp.__version__, iv.dps, iv.prec)
    for line in lines:
        print(*line)
    for counts in (ranks, domains):
        for key, n in sorted(counts.items()):
            print(*key, n)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("final", type=Path, help="Extracted H1 science final directory")
    verify(parser.parse_args().final)
