"""Recompute historical pilot statistics from the cells, never refit or reselect."""

import math
from collections import defaultdict
from fractions import Fraction

import numpy as np

from . import methods, operands, pilot
from .ledger import stamp


def _loss(row):
    # Solve C x = e directly instead of whitening. Divide before summing to
    # keep the finite large-amplitude case in the binary64 range.
    e = row["residual"]
    x = np.linalg.solve(row["covariance"], e) if row["covariance"] else e
    v = math.fsum(a * (b / len(e)) for a, b in zip(e, x, strict=True))
    for k in ("python", "julia"):
        if row[k] is not None and abs(row[k] - v) > row["rtol"] * abs(v):
            raise ValueError("Pilot loss mismatch " + row["id"])
    return v


def replay(recipe):
    rows, op = recipe["rows"], recipe["operation"]
    if (
        not rows
        or len(rows) != recipe["planned"]
        or stamp(rows) != recipe["rows_sha256"]
    ):
        raise ValueError("Incomplete pilot evidence")
    if op == "frequency":
        return float(Fraction(rows[0]["ratio_hz"]))
    if op == "rtol":
        return rows[0]["multiplier"] * math.ulp(1.0)
    if op in ("curve", "joint", "supported", "count", "fits"):
        if op == "count":
            return len(rows)
        if op == "fits":
            return sum(r["reference_status"] == "success" for r in rows)
        if op == "supported":
            return sum(
                r["curve"]
                and r["structure"] == "recognized"
                and r["parameters"] == "matched"
                and r["raw"] == r["alias"] == "passed"
                for r in rows
            )
        return sum(r[op] for r in rows)
    if op in ("training", "irregular"):
        return 100 * rows[0][op]
    if op.startswith("duration."):
        col = op.split(".")[1]
        for r in rows:
            if r["left"] - r["right"] != r["value"]:
                raise ValueError("Wrong pilot pairing")
        if col in ("matrix", "curve"):
            return sum(r["value"] < 0 for r in rows)
        a, b = [
            operands.statistic(k, rows, confidence=0.95) for k in ("lower", "upper")
        ]
        return {
            "includes_zero": "ja" if a <= 0 <= b else "nein",
            "lower": a,
            "upper": b,
        }[col]
    if op.startswith("kernel."):
        for r in rows:
            if r["direct"] != _loss(r):
                raise ValueError("Direct solve changed")
        if op == "kernel.tests":
            return sum(r["julia"] is not None for r in rows)
        return rows[0][op.split(".")[1]]
    if op == "fit_tests":
        if len({(r["model"], r["weighting"], r["start"]) for r in rows}) != len(rows):
            raise ValueError("Duplicate optimizer replay")
        if any(not abs(r["objective"] - r["target"]) <= 1e-11 for r in rows):
            raise ValueError("Optimizer objective outside tolerance")
        return len(rows)
    if op == "constant":
        r = rows[0]
        a, b, d = r["C11"], r["C12"], r["C22"]
        return ((d - b) * r["y1"] + (a - b) * r["y2"]) / (a + d - 2 * b)
    raise ValueError(op)


def _duration(raw, emit):
    groups = defaultdict(dict)
    for r in raw:
        if r["model"] != "ar1" or r["method"] not in (
            "estimated_4096s",
            "estimated_64s",
        ):
            continue
        g = groups[r["block"]]
        if r["method"] in g or r["case_id"] != f"ar1-{r['block']:02d}":
            raise ValueError("Invalid pilot duration block")
        g[r["method"]] = r
    if set(groups) != set(range(1, 21)):
        raise ValueError("Incomplete pilot duration design")
    for field, cols in [
        ("irregular", ("curve", "lower", "upper", "includes_zero")),
        ("frobenius", ("matrix",)),
    ]:
        rows = []
        for i, g in sorted(groups.items()):
            if len(g) != 2:
                raise ValueError("Incomplete pilot duration pair")
            a, b = g["estimated_4096s"], g["estimated_64s"]
            if (
                a["case_report_sha256"] != b["case_report_sha256"]
                or a[field] is None
                or b[field] is None
            ):
                raise ValueError("Wrong pilot duration case")
            rows.append(
                {
                    "case_id": a["case_id"],
                    "block": i,
                    "field": field,
                    "left": a[field],
                    "right": b[field],
                    "value": a[field] - b[field],
                    "package_4096": a["package_sha256"],
                    "package_64": b["package_sha256"],
                    "case_report_sha256": a["case_report_sha256"],
                }
            )
        for col in cols:
            emit(
                "pilot_duration." + col,
                "duration." + col,
                rows,
                pilot.FOLLOW,
                "4096 s minus 64 s, ausschließlich AR(1). Für das marginale t-Intervall den Mittelwert ± t(0,975, n−1) × s/√n berechnen. s hat Nenner n−1. Keine Gleichwertigkeitsaussage.",
            )


def _controls(book, emit):
    checks = {r["id"]: r for r in book.datasets["pilot_kernel"]}
    rows = []
    for name, e, C in methods._loss_cases():
        r = dict(
            **checks[name], residual=e, covariance=C.tolist() if C is not None else None
        )
        r["direct"] = _loss(r)
        rows.append(r)
        for k in ("julia", "python"):
            if r[k] is not None:
                emit(
                    f"pilot_kernel.{name}.{k}",
                    "kernel." + k,
                    [r],
                    pilot.JULIA if k == "julia" else "Python",
                    "C x = e direkt lösen, dann eᵀx/N. Ohne Gewichtung x = e. Die Kontrolle verwendet 16 N ε κ₂(C) relativ, bei null exakt. Angegeben ist der jeweils kontrollierte Originalwert.",
                    "Archivwert mit unabhängiger Kontrolle"
                    if k == "julia"
                    else "Grundgröße unabhängig kontrolliert",
                )
    emit(
        "pilot_control.rtol",
        "rtol",
        [{"multiplier": 32, "epsilon": math.ulp(1.0)}],
        "Python",
    )
    if "pilot_optimizer_log" in book.datasets:
        emit("pilot_control.loss_tests", "kernel.tests", rows, pilot.JULIA)
        fits = []
        for target in book.datasets["pilot_optimizer"]:
            model, label = target["id"].split(".")
            group = [
                dict(r, target=target["loss"])
                for r in book.datasets["pilot_optimizer_log"]
                if r["model"] == model and r["weighting"] == label
            ]
            emit(
                f"pilot_optimizer.{model}.{label}.starts",
                "fit_tests",
                group,
                pilot.JULIA,
            )
            fits.extend(group)
        emit(
            "pilot_control.fit_tests",
            "fit_tests",
            fits,
            pilot.JULIA,
            "Verluste mit analytischem Minimum vergleichen, absolut 10⁻¹¹. Gerundete Parameter sind keine unabhängige Bestätigung der ursprünglichen Parameterprüfung.",
        )
    for label, a, b, d in [("ordinary", 1, 0, 1), ("full", 4, 2, 10)]:
        emit(
            f"pilot_optimizer.constant.{label}.intercept",
            "constant",
            [{"C11": a, "C12": b, "C22": d, "y1": 1, "y2": 3}],
            "Python",
            "Für die konstante Funktion das gewichtete Mittel ((C₂₂−C₁₂)y₁ + (C₁₁−C₁₂)y₂)/(C₁₁+C₂₂−2C₁₂) bilden. Analytischer Sollwert.",
        )


def _local(path, emit):
    [(sha, report)] = pilot.read_reports(path, pilot.LOCAL)
    groups = defaultdict(list)
    for cell in report["cells"]:
        [c] = [r for r in cell["diagnostics"]["candidates"] if r["is_selected"]]
        groups[cell["condition"]].append(
            {
                "cell": cell["number"],
                "seed": cell["budget"]["seed"],
                "profile": cell["condition"],
                "report_sha256": sha,
                "source_index": c["source_index"],
                "source_candidate_sha256": c["source_candidate_sha256"],
                "curve": c["curve_marker"] == "within_tolerance",
                "structure": c["search_analysis"]["structure"]["structure_status"],
                "parameters": c["parameter_match"]["status"],
                "raw": c["physical_analysis"]["raw_replay"]["status"],
                "alias": c["physical_analysis"]["alias_replay"]["status"],
            }
        )
    for label, rows in groups.items():
        if len({r["seed"] for r in rows}) != len(rows):
            raise ValueError("Duplicate pilot seed")
        for col in ("planned", "curve", "supported"):
            emit(
                f"pilot_local.{label}.{col}",
                "count" if col == "planned" else col,
                rows,
                pilot.LOCAL,
                "Nur is_selected. Gemeinsamer Erfolg erfordert Kurventoleranz, erkannte Struktur, passende Parameter und bestandene Original- und Aliasprüfung.",
            )


def add(book, recipes):
    def emit(key, op, rows, series, detail="", level="Neu aggregiert aus Einzelwerten"):
        m = book.metrics[key]
        rec = {
            "operation": op,
            "series": series,
            "engine": "pilot",
            "rows": rows,
            "planned": len(rows),
            "rows_sha256": stamp(rows),
            "function": "thesis_export.pilot_checks.replay",
            "level": level,
            "rule": (m["rule"] + " " + detail).strip(),
            "check": "Historische Kriterien der Pilotphase, ohne neue Auswahl. Einzelwerte gegen die protokollierte Auswertung prüfen.",
        }
        v = replay(rec)
        if v != m["value"] or key in recipes:
            raise ValueError("Pilot control mismatch " + key)
        recipes[key] = dict(rec, result=v)

    from prepare_restart_budget_confirmation_inputs import SIGNALS

    for signal, theta, _ in SIGNALS:
        if f"pilot_confirmation.{signal}.hz" not in book.metrics:
            continue
        emit(
            f"pilot_confirmation.{signal}.hz",
            "frequency",
            [{"signal": signal, "ratio_hz": theta[1]}],
            "pilot",
            "Rationaler Sollwert aus scripts/prepare_restart_budget_confirmation_inputs.py, SIGNALS, gegen data/restart_budget_confirmation_protocol.json.",
            "Versuchsparameter aus unabhängiger rationaler Darstellung",
        )
    if "pilot_kernel" in book.datasets:
        _controls(book, emit)
    if pilot.LOCAL in book.pilot_archives:
        _local(book.pilot_archives[pilot.LOCAL], emit)
    for prefix, name in [
        ("pilot_restart", pilot.FIRST),
        ("pilot_confirmation", pilot.CONFIRM),
    ]:
        groups = defaultdict(list)
        for r in book.datasets.get(prefix + "_blocks", []):
            groups[r["signal"], r["arm"]].append(r)
        for (signal, arm), group in groups.items():
            key = f"{prefix}.{signal}."
            if sorted(r["block"] for r in group) != list(
                range(1, book.metrics[key + "planned"]["value"] + 1)
            ):
                raise ValueError("Missing or repeated confirmation block")
            if arm == "R":
                emit(key + "planned", "count", group, name)
                emit(key + "curve", "curve", group, name)
            emit(key + ("restart" if arm == "R" else "long"), "joint", group, name)
    if "pilot_noise_blocks" in book.datasets:
        raw = book.datasets["pilot_noise_blocks"]
        emit("pilot_noise.fits", "fits", raw, pilot.NOISE)
        [sample] = [
            r
            for r in raw
            if r["method"] == "known_covariance" and r["case_id"] == "ar1-05"
        ]
        for k in ("training", "irregular"):
            emit(
                "pilot_noise." + k,
                k,
                [sample],
                pilot.NOISE,
                "Damals RMS/|A|, nicht L₂₅.",
                "Archivwert mit Einheitenumrechnung",
            )
    if "pilot_duration.includes_zero" not in book.metrics:
        lower, upper = (
            book.metrics.get("pilot_duration." + name, {}).get("value")
            for name in ("lower", "upper")
        )
        interval = (
            None
            if lower is None or upper is None
            else ("ja" if lower <= 0 <= upper else "nein")
        )
        book.metric(
            "pilot_duration.includes_zero",
            interval,
            label="Liegt null im marginalen Intervall der Pilot-Folgestudie?",
            source=pilot.FOLLOW,
            rule="Bei vollständigen Paaren prüfen, ob Untergrenze ≤ 0 ≤ Obergrenze.",
            evidence="digital/pilot_duration_blocks.csv"
            if interval is not None
            else "",
        )
    if "pilot_duration_blocks" in book.datasets:
        _duration(book.datasets["pilot_duration_blocks"], emit)
