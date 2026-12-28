"""Descriptive H1 comparisons with explicit complete-pair and calibration scopes."""

import csv
import json
import math
import os
import subprocess
import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
from statistics import median

import hanford_case_calibration as calibration
import numpy as np
from check_hanford_case import INPUT, development, unit_signal
from verify_window_metrics import Comparisons

from ringdown_sr.losses import CovarianceLoss

from .hanford import E64, MEASUREMENTS, SOURCE
from .operands import GROUP

INFO = (
    "Zusätzlicher Anteil am Informationsmaß für die bekannte Signalform h. "
    "Weißung z = L⁻¹h mit LLᵀ = C₂₀₅. "
    "100 × Σ(zᵢ² für i ≥ 103) / Σzᵢ², i ab 0. Die ersten 103 Komponenten "
    "verwenden den führenden Hauptblock derselben Matrix. Die eigenständige "
    "103er-Schätzung der kurzen Suche bleibt davon getrennt."
)


def calibration_value(recipe):
    [r] = recipe["rows"]
    if recipe["operation"] == "power":
        return r["sum_squares"] / r["points"] / r["variance"]
    return 100 * (r["extra"] / r["total"])


def information(matrix, h):
    """The leading block of the *same* 205-matrix controls the nested design."""
    z = CovarianceLoss(matrix).whiten(h)

    def energy(x, m):
        return math.fsum(a * b for a, b in zip(x, np.linalg.solve(m, x), strict=True))

    full = energy(h, matrix)
    prefix = energy(h[:103], matrix[:103, :103])
    total = float(z @ z)
    extra = float(z[103:] @ z[103:])
    return z, {
        "prefix": float(z[:103] @ z[:103]),
        "extra": extra,
        "total": total,
        "LU_prefix": prefix,
        "LU_total": full,
        "LU_fraction": 1 - prefix / full,
        "LU_minus_recorded": (1 - prefix / full) - extra / total,
    }


def _unit_vectors(times):
    """Match the H1 dispatch without changing NumPy for the synthetic series."""
    if not np.array_equal(times, np.arange(205) / 4096):
        raise ValueError("Unexpected long sampling grid")
    found = np.show_config(mode="dicts")["SIMD Extensions"]["found"]
    disabled = ",".join(f for f in ("AVX512_SPR", "AVX512_ICL", "X86_V4") if f in found)
    env = dict(os.environ)
    env.pop("NPY_ENABLE_CPU_FEATURES", None)
    env.pop("NPY_DISABLE_CPU_FEATURES", None)
    if disabled:
        env["NPY_DISABLE_CPU_FEATURES"] = disabled
    # NumPy resolves vector math on import. Do not mix dispatch modes in one process.
    raw = subprocess.check_output(
        [sys.executable, "-m", "thesis_export.operands_h1"],
        env=env,
        cwd=Path(__file__).resolve().parents[1],
        timeout=120,
    )
    return json.loads(raw), disabled


def _calibration(reg):
    b = reg.book
    if E64 not in b.pilot_archives:
        b.issue(
            "h1_operands",
            "Die Grundwerte für die H1-Leistung und die Matrixkontrolle der Informationsanteile fehlen.",
            need=E64,
        )
        return
    data = development(b.pilot_archives[E64])
    train = None
    if MEASUREMENTS in b.pilot_archives:
        train = calibration._read(b.pilot_archives[MEASUREMENTS])["train"]
        variance = float(np.var(train))
        mean = math.fsum(train) / len(train)
        independent = math.fsum((float(v) - mean) ** 2 for v in train) / len(train)
        Comparisons()("training variance", variance, independent)
    else:
        b.issue(
            "h1_variance",
            "Der Trainingshintergrund für die Nenner der H1-Leistungspegel fehlt.",
            need=MEASUREMENTS,
        )
    matrix = data["covariance_205"]
    b.data(
        "h1_embedded_matrix",
        [
            {"index": i, **{f"c{j}": float(value) for j, value in enumerate(row)}}
            for i, row in enumerate(matrix)
        ],
        "Gemeinsame Matrix C₂₀₅ in (10⁻²⁰ Strain)². Zeile und Spalte ab 0, führender Hauptblock 0…102.",
    )
    archive = f"{E64} → {INPUT}, covariance_205, truth_200, truth_250, time_s."
    vectors = []
    units, disabled = _unit_vectors(data["time_s"])
    for f in (200, 250):
        signal = data[f"truth_{f}"]
        h = np.array(units[str(f)])
        group = [r for r in b.datasets["h1_metrics"] if r["frequency_hz"] == f]
        if not np.array_equal(signal, h * signal[0]) or {
            r["amplitude"] for r in group
        } != {signal[0]}:
            raise ValueError("Wrong injection in power control")
        z, row = information(matrix, h)
        vectors.extend(
            {
                "hz": f,
                "index": i,
                "t_s": float(t),
                "signal": float(signal[i]),
                "unit": float(h[i]),
                "z": float(z[i]),
                "z_squared": float(z[i] ** 2),
            }
            for i, t in enumerate(data["time_s"])
        )
        key = f"h1.information.{f}"
        value = row["extra"] / row["total"]
        if {r["extra_information_fraction"] for r in group if r["n"] == 205} != {value}:
            raise ValueError("Information ratio differs from scientific report")
        b.metric(
            key,
            100 * value,
            label=f"H1 · {f} Hz · zusätzliche Information",
            unit="%",
            digits=3,
            source=archive,
            rule=INFO,
            evidence="digital/h1_calibration_vectors.csv",
        )
        reg.add(
            key,
            [dict(hz=f, disabled_features=disabled, **row)],
            "information",
            "h1",
            level="Nachrechnung mit archivierter Matrix",
            method="Cholesky-Rechnung gegen alle zugehörigen H1-Einträge bitgenau. Gegenweg über zwei direkte LU-Systeme und 1 − LU_prefix/LU_total separat als Rundungsdiagnose, keine neue Auswahl. Matrix in digital/h1_embedded_matrix.csv.",
        )
        if train is None:
            continue
        for n in (103, 205):
            key = f"h1.power.{f}.{n}"
            ss = float(np.sum(signal[:n] ** 2))
            power = ss / n / variance
            direct = math.fsum(x * x for x in signal[:n]) / n / independent
            Comparisons()(key, power, direct)
            b.metric(
                key,
                power,
                label=f"H1 · {f} Hz · R bei {n} Messwerten",
                digits=11,
                source=archive + f" {MEASUREMENTS} → {calibration.START}/strain.npy.",
                rule="R = Σ sᵢ² / N / Varianz des Trainingshintergrunds (Divisor M). Die Trainingsdaten stammen aus dem Zeitbereich [32, 96) s des Abschnitts und werden in 10⁻²⁰ Strain angegeben. Kein optimales Gravitationswellen-SNR.",
                evidence="digital/h1_calibration_vectors.csv",
            )
            reg.add(
                key,
                [
                    {
                        "hz": f,
                        "points": n,
                        "sum_squares": ss,
                        "variance": variance,
                        "training_count": len(train),
                        "direct": direct,
                    }
                ],
                "power",
                "h1",
                level="Aus Signal und Trainingsdaten nachgerechnet",
                method="NumPy und math.fsum mit separat zentrierten Trainingsdaten. Grenze 256 × ulp(1) × max(1, |a|, |b|).",
            )
    b.data(
        "h1_calibration_vectors",
        vectors,
        "Modellierte Einheitsamplitude unit, Signal in 10⁻²⁰ Strain und z aus der Weißung mit C₂₀₅. Zeit in s, nullbasierter Index.",
    )


def _partners(index, hz, block, contrast):
    first, last = contrast.split("_minus_")
    if last == "25":
        arm, ms = first.split("_")
        if ms != "50":
            raise ValueError("Unknown H1 window")
        return (index[hz, block, 205, arm], index[hz, block, 103, arm], "L25")
    arm, ms = last.split("_")
    n = {"25": 103, "50": 205}[ms]
    left = index[hz, block, n, first]
    if arm == left["reference_method"]:
        return left, left, "reference_relative_l2"
    return left, index[hz, block, n, arm], "L25"


def _contrasts(reg, index):
    plotted = defaultdict(list)
    for r in reg.book.datasets["h1_blocks"]:
        f, k, block = r["hz"], r["contrast"], r["block"]
        left, right, col = _partners(index, f, block, k)
        if (left["L25"], right[col]) != (r["left"], r["right"]):
            raise ValueError(f"Unpaired contrast {k}")
        ids = [f"h1.{v['case_id']}" for v in (left, right)]
        plotted[f, k].append(
            dict(
                **r,
                **reg.link(*ids),
                right_field=col,
                reason_left=left["reason"],
                reason_right=right["reason"] if col == "L25" else None,
            )
        )
    for (f, k), rows in plotted.items():
        name = f"{f} · " + k.replace("_minus_", " − ").replace("_", " ")
        if [r["block"] for r in rows] != list(range(1, 8)):
            raise ValueError("Missing or repeated H1 block")
        note = "Sieben Platzierungen in einem einzigen Messabschnitt, bedingt auf vollständige Paare. Rein beschreibend."
        if rows[0]["right_field"] != "L25":
            note += " Die rechte Seite verwendet |Â/A − 1| bei bekannter Form desselben Falls."
        reg.columns(
            "h1_contrasts." + name,
            rows,
            {
                k: k
                for k in (
                    "planned",
                    "available",
                    "negative",
                    "positive",
                    "equal",
                    "mean",
                    "median",
                    "minimum",
                    "maximum",
                )
            },
            "h1",
            extra=note,
        )
        reg.columns(
            "h1_pairs." + name,
            rows,
            {k: k for k in ("pairs", "left_median", "right_median", "range")},
            "h1",
            extra=note,
        )
        if k.startswith("E64_minus_O"):
            ms = k.rsplit("_", 1)[1]
            reg.add(f"h1_design.{f}.{ms}.pairs", rows, "pairs", "h1")
            if ms == "25":
                for r in rows:
                    reg.add(f"h1_primary.{f} · {r['block']}.delta", [r], "mean", "h1")
                reg.columns(
                    f"h1_location.{f}.delta",
                    rows,
                    {k: k for k in ("mean", "median", "range")},
                    "h1",
                )
        if k.endswith("_50_minus_25"):
            _changes(reg, f, k.split("_")[0], rows)


def _changes(reg, hz, arm, rows):
    rule = "L₂₅(50 ms) − L₂₅(25 ms), nur vollständige Paare. Beide Ausgaben werden an denselben ersten 1.024 Prüfzeiten beurteilt. Bei E64 ändert sich auch die Gewichtungsmatrix."

    def metric(key, value, label, subset, op):
        reg.book.metric(
            key,
            value,
            label=f"H1 · {hz} Hz · {arm} · {label}",
            source=SOURCE,
            rule=rule,
            evidence="digital/h1_blocks.csv",
        )
        reg.add(key, subset, op, "h1")

    for row in rows:
        metric(
            f"h1.change.{hz}.{arm}.{row['block']}",
            row["value"],
            f"Block {row['block']}",
            [row],
            "mean",
        )
    if (hz, arm) == (200, "E64"):
        rest = [r for r in rows if r["block"] != 2]
        metric(
            "h1.rest.200.E64",
            math.fsum(r["value"] for r in rest),
            "Summe der Änderungen ohne Block 2",
            rest,
            "sum",
        )
    complete = [r for r in rows if r["value"] is not None]
    left = median(r["left"] for r in complete)
    right = median(r["right"] for r in complete)
    ordered = sorted(r["value"] for r in complete)
    for key, v, label, op in [
        ("median_short", right, "Median 25 ms", "right_median"),
        ("median_long", left, "Median 50 ms", "left_median"),
        (
            "difference_medians",
            left - right,
            "Differenz der Einzelmediane",
            "difference_medians",
        ),
        (
            "middle_low",
            ordered[(len(ordered) - 1) // 2],
            "Unterer mittlerer Wert von Δ",
            "middle_low",
        ),
        (
            "middle_high",
            ordered[len(ordered) // 2],
            "Oberer mittlerer Wert von Δ",
            "middle_high",
        ),
    ]:
        metric(f"h1.paired.{hz}.{arm}.{key}", v, label, rows, op)


def _groups(reg, index):
    for f in (200, 250):
        for n, ms in ((103, 25), (205, 50)):
            for arm in ("O", "E64"):
                group = [index[f, i, n, arm] for i in range(1, 8)]
                rows = [
                    dict(
                        block=r["block"],
                        case_id=r["case_id"],
                        value=r["L25"],
                        reason=r["reason"],
                        **reg.link("h1." + r["case_id"]),
                    )
                    for r in group
                ]
                reg.columns(
                    f"h1_group.{f} · {ms} · {arm}",
                    rows,
                    {"L25": "median", "better": "below_one", "count": "pairs"},
                    "h1",
                )
                reg.add(f"h1_design.{f}.{ms}.{arm}", rows, "available", "h1")
                if ms == 25:
                    for row in rows:
                        reg.add(
                            f"h1_primary.{f} · {row['block']}.{arm}",
                            [row],
                            "mean",
                            "h1",
                        )
                    reg.columns(
                        f"h1_location.{f}.{arm}",
                        rows,
                        {k: k for k in ("mean", "median", "range")},
                        "h1",
                    )
                else:
                    reg.add(f"h1_late.{f}.{arm}.n", rows, "available", "h1")
                    for col in (
                        "full",
                        "rms_late",
                        "max_late",
                        "rms_measured",
                        "max_measured",
                        "end",
                    ):
                        detail = [
                            dict(
                                block=r["block"],
                                case_id=r["case_id"],
                                field=col,
                                value=r.get(col),
                                reason=r["reason"],
                                **reg.link("h1." + r["case_id"]),
                            )
                            for r in reg.book.datasets["h1_late_detail"]
                            if r["hz"] == f and r["arm"] == arm
                        ]
                        reg.add(
                            f"h1_late.{f}.{arm}.{col}",
                            detail,
                            "median",
                            "h1",
                            level=GROUP,
                        )


def build(reg):
    index = {
        (r["frequency_hz"], r["block"], r["n"], r["arm"]): r
        for r in reg.book.datasets["h1_metrics"]
    }
    _calibration(reg)
    _contrasts(reg, index)
    _groups(reg, index)
    _outlier(reg, index)


def outlier_value(kind, rows):
    errors = [Fraction(r["prediction"]) - Fraction(r["truth"]) for r in rows]
    if kind == "bias":
        return -float(sum(errors) / len(rows)) / rows[0]["truth"]
    if kind == "percent":
        return 100 * float(
            sum(errors) ** 2 / (len(errors) * sum(e * e for e in errors))
        )
    if kind == "measurement":
        return math.hypot(*errors) / math.hypot(*(r["truth"] for r in rows))
    if kind == "weighted":
        return math.hypot(*(r["z_error"] for r in rows)) / math.hypot(
            *(r["z_truth"] for r in rows)
        )
    raise ValueError(kind)


def _outlier(reg, index):
    """The offset uses 103 errors; weighted curves use this very same covariance."""
    b = reg.book
    weight = None
    if E64 in b.pilot_archives:
        weight = CovarianceLoss(development(b.pilot_archives[E64])["covariance_103"])
    for arm in ("E64", "O"):
        record = index[250, 4, 103, arm]
        uid = "h1." + record["case_id"]
        with (b.root / reg.uses[uid]["points"]).open(
            encoding="utf-8", newline=""
        ) as stream:
            observed = [r for r in csv.DictReader(stream) if r["grid"] == "training"]
        if [int(r["index_zero_based"]) for r in observed] != list(range(103)):
            raise ValueError("Unexpected H1 training coordinates")
        truth = np.array([float(r["truth"]) for r in observed])
        errors = np.array([float(r["prediction"]) for r in observed]) - truth
        if weight is not None:
            z_error, z_truth = weight.whiten(errors), weight.whiten(truth)
        rows = [
            dict(
                sample=i,
                time_s=i / 4096,
                truth=float(truth[i]),
                prediction=float(r["prediction"]),
                z_error=float(z_error[i]) if weight is not None else None,
                z_truth=float(z_truth[i]) if weight is not None else None,
                **reg.link(uid),
            )
            for i, r in enumerate(observed)
        ]
        for field, label, definition, check in [
            ("measurement", "Messfehler", "‖e‖₂/‖s‖₂", record["measurement"]),
            (
                "weighted",
                "Gewichteter Fehler",
                "‖z_error‖₂/‖z_truth‖₂ mit C₁₀₃",
                record["weighted_relative_l2"],
            ),
            (
                "bias",
                "Versatz nach unten",
                "−Mittel(e)/A",
                -float(np.mean(errors)) / truth[0],
            ),
            (
                "percent",
                "Konstanter Anteil in Prozent",
                "100 × (Σe)²/(N Σe²)",
                100 * record["constant_error_fraction"],
            ),
        ]:
            if field == "weighted" and weight is None:
                continue
            key = f"h1.outlier.{arm}.{field}"
            value = outlier_value(field, rows)
            Comparisons()(key, value, check)
            b.metric(
                key,
                value,
                label=f"250 Hz · 25 ms · Block 4 · {arm} · {label}",
                source=SOURCE
                + (f" {E64} → {INPUT}, covariance_103." if field == "weighted" else ""),
                rule=f"Alle 103 Messzeiten, s = truth, e = prediction − s. {definition}. Keine Verschiebung der rekonstruierten Kurve.",
                unit="%" if field == "percent" else "",
                digits=6,
                evidence=reg.uses[uid]["points"],
            )
            reg.add(
                key,
                rows,
                "outlier." + field,
                "h1",
                level="Nachrechnung an den 103 Messzeitpunkten",
                method="Zusätzlich mit Archivwerten bzw. NumPy-Mittel verglichen. 256 × ulp(1) × max(1, |a|, |b|) für unabhängige skalare Rechnung.",
            )


if __name__ == "__main__":
    print(
        json.dumps(
            {f: unit_signal(f, np.arange(205) / 4096).tolist() for f in (200, 250)},
            allow_nan=False,
        )
    )
