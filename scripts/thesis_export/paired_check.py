"""Audit the exported differences independently of the aggregation functions."""

from collections import defaultdict
from fractions import Fraction


def _subtract(a, b):
    # Round once per registered binary64 subtraction, including each D inside I.
    if a is None or b is None:
        return None
    return float(Fraction(a) - Fraction(b))


def _reference(outcomes, i):
    cid = i["case_id"]
    series = i["series"]
    arm = i["contrast"]
    if arm == "I":
        names = [
            (level, method)
            for level in ("higher_noise", "reference")
            for method in ("E4096", "E64")
        ]
    elif "-" in arm:
        names = [(i["level"], a) for a in arm.split("-")]
    else:
        names = [("higher_noise", arm), ("reference", arm)]
    points = []
    for j, (level, method) in enumerate(names, 1):
        field = {"O": "ordinary", "K": "known_covariance"}.get(
            method, f"estimated_{method[1:]}s"
        )
        uid = (
            f"matrix.{cid}.{level}.{field}"
            if series == "matrix"
            else f"main.{cid}.{field}"
        )
        if uid != i[f"use_id_{j}"] or outcomes[uid] != i[f"term{j}"]:
            raise ValueError(f"Unmatched synthetic operand {uid}")
        points.append(outcomes[uid])
    first = _subtract(*points[:2])
    return first if len(points) == 2 else _subtract(first, _subtract(*points[2:]))


def build(book, reports):
    outcomes = {}
    for section in reports["main"]["sections"].values():
        for r in section["assessments"]:
            source = r["source_identity"]
            outcomes[f"main.{source['case_id']}.{source['condition']}"] = r["errors"][
                "main"
            ]["relative_l2"]
    for r in reports["matrix"]["records"]:
        key = (
            f"matrix.{r['matrix_case_id']}.{r['matrix_level']}.{r['matrix_condition']}"
        )
        outcomes[key] = r["errors"]["main"]["relative_l2"]
    groups = defaultdict(dict)

    def group(r):
        return r["series"], r["hz"], r["model"], r["level"], r["contrast"]

    for row in book.datasets["synthetic_pairs"]:
        value = _reference(outcomes, row)
        results = groups[group(row)]
        if row["block"] in results or value != row["value"]:
            raise ValueError("Repeated block or inconsistent synthetic difference.")
        results[row["block"]] = value
    checks = []
    for row in book.datasets["synthetic_contrasts"]:
        results = groups.pop(group(row))
        data = sorted(Fraction(v) for v in results.values() if v is not None)
        n = len(data)
        expected = {
            "available": n,
            "negative": sum(x < 0 for x in data),
            "mean": float(sum(data) / n) if n else None,
            "median": float((data[(n - 1) // 2] + data[n // 2]) / 2) if n else None,
        }
        if results.keys() != set(range(1, row["planned"] + 1)) or any(
            row[k] != v for k, v in expected.items()
        ):
            raise ValueError("Unconfirmed statistics for " + str(group(row)))
        checks.append(
            {
                "series": row["series"],
                "hz": row["hz"],
                "model": row["model"],
                "level": row["level"],
                "contrast": row["contrast"],
                **expected,
            }
        )
    if groups:
        raise ValueError("Unreported synthetic contrasts.")
    book.data(
        "synthetic_check",
        checks,
        "Gegenrechnung aus errors.main.relative_l2 mit exakten Brüchen. Einmalige Rundung je Subtraktion auf Float64, danach exakte Summen und mittlere Ordnungswerte. Bitgenauer Zahlenvergleich ohne Toleranz mit den exportierten Differenzen, Anzahlen, Mittelwerten und Medianen.",
    )
