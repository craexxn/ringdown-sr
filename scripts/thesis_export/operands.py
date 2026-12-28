"""Recompute manuscript statistics from explicitly identified operands, without fits."""

import math
from decimal import Decimal, localcontext
from fractions import Fraction

from scipy.special import stdtrit

from . import operands_points
from .ledger import stamp

POINTS = "Grundgröße aus Vorhersagen und Referenzen, dann neu aggregiert"
GROUP = "Neu aggregiert aus Einzelwerten"
RULE = (
    "Die Grundwerte und ihre Herkunft stehen über use_id in digital/uses.csv. "
    "L₂₅ wird in digital/l25_check.csv aus den 1.024 Werten von main nachgerechnet. "
    "Für die Differenzen gelten die ungerundeten Archivwerte. "
)
HAND = {
    "median": "Vollständige Werte sortieren. Bei gerader Anzahl beide mittleren Werte mitteln.",
    "negative": "Anzahl der strikt negativen Differenzen unter den vollständigen Paaren.",
    "negative_fraction": "Anzahl der strikt negativen Differenzen / Anzahl vollständiger Paare.",
    "negative_text": "Anzahl der strikt negativen Differenzen von allen vollständigen Paaren.",
    "positive": "Anzahl der strikt positiven Differenzen.",
    "positive_fraction": "Anzahl der strikt positiven Differenzen / Anzahl vollständiger Paare.",
    "pairs": "Vollständige Paare / geplante Paare.",
    "mean": "Summe der verfügbaren Werte geteilt durch ihre Anzahl.",
    "sample_sd": "Stichprobenstreuung mit Nenner n − 1.",
    "range": "Maximum abzüglich Minimum der verfügbaren Werte.",
    "difference_medians": "Median der linken Werte abzüglich Median der rechten Werte, jeweils nur bei vollständigem Paar. Das kann vom Median der Änderungen abweichen.",
}


def _difference(a, b):
    return None if a is None or b is None else float(Fraction(a) - Fraction(b))


def _mean(values):
    return float(sum(map(Fraction, values)) / len(values))


def _median(values):
    data = sorted(values)
    i = len(data) // 2
    return data[i] if len(data) % 2 else _mean(data[i - 1 : i + 1])


def _spread(values):
    """Use the exact sample variance, even if a squared error exceeds binary64."""
    x = list(map(Fraction, values))
    n = len(x)
    variance = (sum(a * a for a in x) - sum(x) ** 2 / n) / (n - 1)
    with localcontext() as ctx:
        ctx.prec = 100
        return float(
            (Decimal(variance.numerator) / Decimal(variance.denominator)).sqrt()
        )


def statistic(operation, rows, *, confidence=None):
    complete = [r for r in rows if r["value"] is not None]
    vals = [r["value"] for r in complete]
    n = len(vals)
    negative = sum(v < 0 for v in vals)
    positive = sum(v > 0 for v in vals)
    if operation == "available":
        return n
    if operation == "planned":
        return len(rows)
    if operation == "pairs":
        return f"{n}/{len(rows)}"
    if operation == "negative_text":
        return f"{negative} von {n}"
    if operation == "negative":
        return negative
    if operation == "positive":
        return positive
    if operation == "equal":
        return n - negative - positive
    if operation == "negative_fraction":
        return f"{negative}/{n}"
    if operation == "positive_fraction":
        return f"{positive}/{n}"
    if operation == "both_negative":
        return f"{sum(r['left'] < 0 and r['right'] < 0 for r in complete)}/{n}"
    if operation == "only_short":
        return sum(r["left"] is None and r["right"] is not None for r in rows)
    if operation == "only_long":
        return sum(r["left"] is not None and r["right"] is None for r in rows)
    if operation == "neither":
        return sum(r["left"] is None and r["right"] is None for r in rows)
    if n == 0:
        return None
    if operation == "median":
        return _median(vals)
    if operation == "median_percent":
        return 100 * _median(vals)
    if operation == "mean_percent":
        return 100 * _mean(vals)
    if operation == "mean":
        return _mean(vals)
    if operation == "sum":
        return float(sum(map(Fraction, vals)))
    if operation == "maximum":
        return max(vals)
    if operation == "minimum":
        return min(vals)
    if operation == "range":
        return _difference(max(vals), min(vals))
    if operation == "middle_low":
        return sorted(vals)[(n - 1) // 2]
    if operation == "middle_high":
        return sorted(vals)[n // 2]
    if operation in ("left_median", "right_median", "difference_medians"):
        a, b = (_median([r[k] for r in complete]) for k in ("left", "right"))
        if operation == "difference_medians":
            return _difference(a, b)
        return a if operation == "left_median" else b
    if operation in (
        "left_mean",
        "right_mean",
        "left_mean_percent",
        "right_mean_percent",
    ):
        k = operation.split("_")[0]
        return (
            math.fsum(r[k] for r in complete)
            / n
            * (100 if operation.endswith("percent") else 1)
        )
    if operation == "sample_sd":
        return _spread(vals) if n > 1 else None
    if operation in ("mcse", "lower", "upper", "confidence"):
        if not confidence or n != len(rows) or n < 2:
            return None
        if confidence not in (0.975, 0.95):
            raise ValueError("Unexpected confidence level")
        if operation == "confidence":
            return 100 * confidence
        mcse = _spread(vals) / math.sqrt(n)
        if operation == "mcse":
            return mcse
        width = float(stdtrit(n - 1, (1 + confidence) / 2)) * mcse
        return _mean(vals) + (-width if operation == "lower" else width)
    if operation == "below_one":
        return sum(v < 1 for v in vals)
    raise ValueError("Unknown statistic " + operation)


def replay(recipe):
    """Reevaluate a single registry entry, rejecting a missing or permuted partner."""
    rows = recipe["rows"]
    if (
        not rows
        or len(rows) != recipe["planned"]
        or stamp(rows) != recipe["rows_sha256"]
    ):
        raise ValueError("Wrong block count, pairing, arm or level")
    if recipe["operation"] in ("power", "information"):
        from .operands_h1 import calibration_value

        return calibration_value(recipe)
    if recipe["operation"].startswith("outlier."):
        from .operands_h1 import outlier_value

        return outlier_value(recipe["operation"].split(".")[1], rows)
    for r in rows:
        if "term4" in r and (
            _difference(r["term1"], r["term2"]),
            _difference(r["term3"], r["term4"]),
        ) != (r["left"], r["right"]):
            raise ValueError("Wrong intermediate difference")
        if "left" in r and _difference(r["left"], r["right"]) != r["value"]:
            raise ValueError("Wrong paired difference")
        if (r["value"] is None) != bool(r["reason"]):
            raise ValueError("Missing or spurious exclusion")
    return statistic(recipe["operation"], rows, confidence=recipe.get("confidence"))


class Registry:
    def __init__(self, book):
        self.book = book
        self.entries = {}
        self.uses = {r["use_id"]: r for r in book.datasets["uses"]}
        if len(self.uses) != len(book.datasets["uses"]):
            raise ValueError("Duplicate use")

    def link(self, *ids):
        result = {}
        for i, uid in enumerate(ids, 1):
            u = self.uses[uid]
            result.update(
                {
                    f"use_id_{i}": uid,
                    f"package_id_{i}": u["package_id"],
                    f"source_path_{i}": u["source_path"],
                }
            )
        return result

    def add(
        self,
        key,
        rows,
        op,
        series,
        *,
        level=POINTS,
        confidence=None,
        extra="",
        method="",
    ):
        metric = self.book.metrics[key]
        if key in self.entries:
            raise ValueError("Duplicate control " + key)
        if not rows or len({(r.get("use_id_1"), r.get("sample")) for r in rows}) != len(
            rows
        ):
            raise ValueError(f"Duplicate or empty group {key}")
        rule = metric["rule"] + " " + HAND.get(op, "") + " " + extra
        if op in ("mcse", "lower", "upper"):
            rule += " Nur vollständige geplante Gruppen. MCSE = s/√n. Grenzen = Mittel ± t((1 + p)/2, n − 1) × MCSE."
        recipe = {
            "operation": op,
            "series": series,
            "planned": len(rows),
            "confidence": confidence,
            "rows_sha256": stamp(rows),
            "engine": "operands",
            "level": level,
            "rule": rule.strip(),
            "function": "thesis_export.operands.replay",
            "rows": rows,
            "result": metric["value"],
            "check": method
            or (
                (RULE if level == POINTS else "")
                + "Gegenrechnung mit exakten Brüchen für Summen und Differenzen, einmalige Float64-Rundung pro Schritt. Keine Toleranz beim Vergleich mit der Statistik."
            ),
        }
        value = replay(recipe)
        if value != metric["value"]:
            raise ValueError(f"Unconfirmed {key}: {value} vs {metric['value']}")
        self.entries[key] = recipe

    def columns(self, prefix, rows, ops, series, **kwargs):
        for name, op in ops.items():
            self.add(f"{prefix}.{name}", rows, op, series, **kwargs)


def build(book, reports):
    from . import operands_h1, operands_synthetic, operands_window

    operands_points.check(book)
    registry = Registry(book)
    operands_synthetic.build(registry)
    operands_window.build(registry)
    operands_h1.build(registry)
    return registry.entries
