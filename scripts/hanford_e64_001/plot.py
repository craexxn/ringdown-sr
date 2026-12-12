"""Plot the four E64 package outputs and compare them with the archived ten-iteration runs.

Usage: python plot.py PACKAGE_ROOT AUDIT_JSON
Dependencies: Python 3.11+, NumPy and Matplotlib.
"""

import argparse
import csv
import hashlib
import json
import math
from datetime import UTC, datetime
from pathlib import Path

import matplotlib as mpl
import numpy as np
from matplotlib import pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.lines import Line2D

INK = "#162C39"
GREY = "#506575"
POINT = "#536675"
ORANGE = "#B1471D"
TEAL = "#006D65"
LIGHT = "#E8F0F1"
BLUE = "#244D72"
POLE = "#713F79"
COMBINATIONS = {(f, n) for f in (200, 250) for n in (103, 205)}


def number(x, digits=3):
    if x is None:
        return "—"
    x = float(x)
    if not np.isfinite(x):
        return "—"
    if abs(x) >= 1e4 or (0 < abs(x) < 10**-digits):
        return f"{x:.{digits - 1}e}".replace(".", ",")
    return f"{x:.{digits}f}".replace(".", ",")


def label(fig, x, y, text, fontsize=10, **kwargs):
    fig.text(x, y, text, fontsize=fontsize, va="top", parse_math=False, **kwargs)


def page(title, subtitle):
    fig = plt.figure(figsize=(8.27, 11.69))
    label(fig, 0.085, 0.947, title, 21, weight="bold", color=INK)
    label(fig, 0.085, 0.897, subtitle, 10, color=GREY, linespacing=1.48)
    return fig


def csv_rows(task, folder):
    name = task["id"]
    if Path(name).name != name:
        raise ValueError(f"Unexpected worker ID: {name}")
    with (folder / f"{name}.csv").open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    datasets = {}
    if {r["grid"] for r in rows} != {"sample", "dense", "irregular"}:
        raise ValueError(f"Unexpected grid in {name}")
    for kind, expected in (("sample", task["n"]), ("dense", 4097), ("irregular", 1024)):
        items = sorted(
            [r for r in rows if r["grid"] == kind], key=lambda r: float(r["t_s"])
        )
        if len(items) != expected:
            raise ValueError(f"{name}: expected {expected} {kind} entries")
        arrays = {
            key: np.array([float(r[key]) if r[key] else np.nan for r in items])
            for key in ("t_s", "observed", "truth", "prediction", "noise")
        }
        if not np.isfinite(arrays["t_s"]).all() or np.any(np.diff(arrays["t_s"]) <= 0):
            raise ValueError(f"{name}: invalid times")
        required = (
            ["truth", "observed", "noise", "prediction"]
            if kind == "sample"
            else ["truth"]
        )
        if any(not np.isfinite(arrays[col]).all() for col in required):
            raise ValueError(f"{name}: nonfinite input on {kind} grid")
        arrays["prediction"] = np.where(
            np.isfinite(arrays["prediction"]), arrays["prediction"], np.nan
        )
        datasets[kind] = arrays
    samples = datasets["sample"]
    irregular = datasets["irregular"]

    def error_ratio(estimate, truth):
        if not np.all(np.isfinite(estimate)):
            return None
        return float(np.linalg.norm(estimate - truth) / np.linalg.norm(truth))

    first = samples["prediction"][:103]
    noise = samples["noise"][:103]
    correlation = (
        float(np.corrcoef(first, noise)[0, 1])
        if np.ptp(first) and np.ptp(noise)
        else None
    )
    comparisons = {
        "nrmse25": error_ratio(first, samples["truth"][:103]),
        "irregular_nrmse": error_ratio(irregular["prediction"], irregular["truth"]),
        "corr_noise": correlation,
    }
    for key, actual in comparisons.items():
        stated = task[key]
        if (stated is None) != (actual is None):
            raise ValueError(f"{name}: {key} missing-value mismatch")
        if actual is not None and not np.isclose(stated, actual, rtol=2e-8, atol=1e-10):
            raise ValueError(f"{name}: {key} differs between CSV and JSON")
    return samples, datasets["dense"]


def equation_lines(text, width=82):
    # Wrap visually without modifying any character, in particular minus signs or exponents.
    result = []
    for original in text.split("\n"):
        line = original
        while len(line) > width:
            choices = [i for i in range(width // 2, width) if line[i] in " +-*/(),"]
            length = choices[-1] + 1 if choices else width
            result.append(line[:length])
            line = line[length:]
        result.append(line)
    return result


def units(*vectors):
    peak = max(
        (np.max(np.abs(v[np.isfinite(v)]), initial=0.0) for v in vectors), default=0.0
    )
    exponent = math.floor(math.log10(peak)) if peak else 0
    return exponent, 10.0 ** max(-323, exponent)


def axes(fig, xy):
    ax = fig.add_axes(xy)
    ax.spines[["right", "top"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color("#8B989E")
    ax.grid(axis="y", alpha=0.32, lw=0.6)
    ax.tick_params(length=3, color=GREY, labelsize=9)
    ax.set_axisbelow(True)
    return ax


def case_title(task):
    return f"{task['frequency_hz']} Hz  ·  {task['n']} Abtastwerte  ·  {task['arm']}"


def curves(ax, sample, dense, scale, focus, poles):
    marker = sample["t_s"] <= 0.025 + 1e-14 if focus else slice(None)
    mesh = dense["t_s"] <= 0.025 + 1e-14 if focus else slice(None)
    if not focus:
        ax.scatter(
            sample["t_s"][marker] * 1000,
            sample["observed"][marker] / scale,
            color=POINT,
            s=9,
            alpha=0.72,
            linewidths=0,
            zorder=3,
        )
    pred = dense["prediction"][mesh] / scale
    times_ms = dense["t_s"][mesh] * 1000
    # Draw each open interval separately. Even two adjacent finite values that
    # straddle a non-finite location must never be connected by interpolation.
    internal_poles = [p for p in poles if times_ms[0] <= p <= times_ms[-1]]
    for start, stop in zip([-np.inf, *internal_poles], [*internal_poles, np.inf]):
        inside = (times_ms > start) & (times_ms < stop)
        if inside.any():
            style = {} if np.sum(inside) > 1 else {"marker": ".", "markersize": 2.5}
            ax.plot(
                times_ms[inside], pred[inside], color=ORANGE, lw=1.25, zorder=2, **style
            )
    for position in internal_poles:
        ax.axvline(position, color=POLE, ls=(0, (1.2, 2.1)), lw=0.9, zorder=1.9)
        ax.plot(
            position,
            0.988,
            ls="None",
            marker="v",
            ms=5,
            color=POLE,
            transform=ax.get_xaxis_transform(),
            zorder=6,
        )
        exact = times_ms == position
        if np.any(exact & np.isfinite(pred)):
            ax.scatter(times_ms[exact], pred[exact], color=ORANGE, s=6, zorder=3)
    ax.plot(
        sample["t_s"][marker] * 1000,
        sample["prediction"][marker] / scale,
        ls="None",
        marker="o",
        mfc="none",
        mec=ORANGE,
        mew=0.7,
        ms=3.0,
        zorder=4,
    )
    ax.plot(
        dense["t_s"][mesh] * 1000,
        dense["truth"][mesh] / scale,
        color=TEAL,
        lw=1.5,
        ls=(0, (4, 2)),
        zorder=5,
    )


def finished_pages(task, folder, audit):
    sample, dense = csv_rows(task, folder)
    poles = sorted({float(p) for p in task.get("poles_ms", [])})
    if not np.all(np.isfinite(poles)):
        raise ValueError(f"{task['id']}: nonfinite pole location")
    domain = describe_status(task["domain_status"], "Definitionsbereich")
    family = describe_status(task["family_status"], "gedämpften Kosinus")
    independent = audit["independent_real_domain"]
    if task["domain_status"] == "unresolved":
        if independent["status"] == "defined_everywhere":
            domain = "Die unabhängige Intervallprüfung bestätigt die Definition im gesamten Suchfenster."
        elif independent["status"] == "nonremovable_singularities":
            domain = (
                "Die unabhängige Intervallprüfung weist mindestens eine Polstelle nach."
            )
            poles = sorted(
                {
                    *poles,
                    *(
                        p["midpoint_ms"]
                        for p in independent["pole_witnesses"]
                        if p["near_published_location_ms"] is None
                    ),
                }
            )
    if (
        task["family_status"] == "unresolved"
        and audit["independent_family_test"]["status"] == "proven_nonmember"
    ):
        family = "Die Zusatzprüfung schließt einen einzelnen gedämpften Kosinus als exakte Form aus."
    fig = page(
        case_title(task),
        f"{task['completed_members']}/4 Worker abgeschlossen  ·  Ausgabe aus Start {task['selected_member']}  ·  "
        f"Komplexität {task['complexity']}  ·  r zum Rauschen {number(task['corr_noise'], 5)}\n"
        f"{domain}\n{family}",
    )
    label(
        fig,
        0.085,
        0.805,
        "Messpunkte und Formel im gesamten Analysefenster",
        13,
        weight="bold",
    )
    handles = [
        Line2D([], [], color=POINT, ls="None", marker="o", ms=4, label="Beobachtung"),
        Line2D([], [], color=ORANGE, lw=1.25, label="Formel im dichten Raster"),
        Line2D(
            [],
            [],
            color=ORANGE,
            ls="None",
            marker="o",
            mfc="none",
            ms=4,
            label="Formel am Messpunkt",
        ),
        Line2D([], [], color=TEAL, ls="--", lw=1.5, label="Injiziertes Signal"),
    ]
    fig.legend(
        handles=handles,
        loc="center left",
        bbox_to_anchor=(0.08, 0.757),
        frameon=False,
        ncol=2,
        fontsize=9.1,
        columnspacing=2,
        handlelength=2.1,
    )
    ax = axes(fig, [0.142, 0.555, 0.773, 0.165])
    expo, scale = units(
        sample["observed"], sample["prediction"], dense["truth"], dense["prediction"]
    )
    curves(ax, sample, dense, scale, False, poles)
    ax.set_xlim(0, dense["t_s"][-1] * 1000)
    ax.set_ylabel(rf"Strain [$10^{{{expo}}}$]")
    ax.set_xlabel("Zeit seit Signalbeginn [ms]")
    label(
        fig,
        0.085,
        0.492,
        "Erste 25 ms im direkten Vergleich mit dem injizierten Signal",
        12.5,
        weight="bold",
    )
    ax = axes(fig, [0.142, 0.302, 0.773, 0.137])
    mask = dense["t_s"] <= 0.025 + 1e-14
    first = sample["t_s"] <= 0.025 + 1e-14
    expo, scale = units(
        dense["truth"][mask], dense["prediction"][mask], sample["prediction"][first]
    )
    curves(ax, sample, dense, scale, True, poles)
    ax.set_xlim(0, min(25.0, float(dense["t_s"][-1] * 1000)))
    ax.set_ylabel(rf"Strain [$10^{{{expo}}}$]")
    ax.set_xlabel("Zeit seit Signalbeginn [ms]")
    valid = int(np.isfinite(dense["prediction"]).sum())
    if poles:
        if len(poles) <= 3:
            digits = 15 if len(poles) == 1 else 7
            location = " / ".join(f"{p:.{digits}g}".replace(".", ",") for p in poles)
            pole_note = (
                f"Die violette Linie markiert den Pol bei {location} ms."
                if len(poles) == 1
                else f"Violette Linien markieren Pole bei {location} ms."
            )
        else:
            pole_note = f"Violett markiert sind {len(poles)} nachgewiesene Polstellen."
        note = (
            f"{pole_note} Die Formel ist dort unbeschränkt.\n"
            f"Oben sind alle {valid} endlichen Vorhersagen des dichten Rasters ({len(dense['t_s'])} Punkte) dargestellt.\n"
            "Unten sind Formel und Injektion auf gemeinsamer Skala ohne die verrauschten Messwerte dargestellt."
        )
        label(fig, 0.085, 0.252, note, 8.8, color=GREY, linespacing=1.34)
    else:
        label(
            fig,
            0.085,
            0.244,
            f"Oben sind alle endlichen Vorhersagen gezeigt ({valid} von {len(dense['t_s'])} dichten Punkten).\n"
            "Unten sind Formel und Injektion auf gemeinsamer Skala ohne die verrauschten Messwerte dargestellt.",
            9,
            color=GREY,
            linespacing=1.40,
        )
    label(
        fig, 0.085, 0.181, "Ausgewählte Originalformel des Pakets", 12.5, weight="bold"
    )
    label(
        fig,
        0.085,
        0.152,
        "t in Sekunden · Funktionswert in Einheiten von 10⁻²⁰ Strain",
        8.8,
        color=GREY,
    )
    lines = equation_lines(task["display_equation"])
    initial_count = 5
    label(
        fig,
        0.085,
        0.128,
        "\n".join(lines[:initial_count]),
        9.2,
        family="DejaVu Sans Mono",
        linespacing=1.36,
    )
    figures = [fig]
    if len(lines) > initial_count:
        label(
            fig,
            0.085,
            0.030,
            "Die Formel wird auf der nächsten Seite fortgesetzt.",
            8.8,
            color=GREY,
        )
    for start in range(initial_count, len(lines), 37):
        extra = page(
            case_title(task),
            f"Fortsetzung der Originalformel des Pakets {task['id']}.\n"
            "t in Sekunden · Funktionswert in Einheiten von 10⁻²⁰ Strain.",
        )
        label(
            extra,
            0.085,
            0.800,
            "\n".join(lines[start : start + 37]),
            9.2,
            family="DejaVu Sans Mono",
            linespacing=1.40,
        )
        figures.append(extra)
    return figures


def pair_tasks(new, old):
    """Match both budgets by physical case even when package IDs differ."""

    def keyed(tasks, iterations):
        paired = {}
        for task in tasks:
            if task["arm"] != "E64":
                continue
            if task["iterations"] != iterations:
                raise ValueError(f"Wrong number of iterations for {task['id']}")
            key = (task["frequency_hz"], task["n"])
            if key in paired:
                raise ValueError(f"Duplicate E64 case {key}")
            paired[key] = task
        if paired.keys() != COMBINATIONS:
            raise ValueError("Expected one E64 package for each signal and window")
        return paired

    if len(new) != len(COMBINATIONS):
        raise ValueError("The new budget must contain exactly four E64 packages")
    reference = keyed(old, 10)
    current = keyed(new, 1000)
    return [(reference[key], current[key]) for key in sorted(COMBINATIONS)]


def describe_status(value, kind):
    translations = {
        "defined_everywhere": "Die Originalformel ist im gesamten Suchfenster definiert.",
        "nonremovable_singularities": "Im Suchfenster ist eine nichthebbare Singularität nachgewiesen.",
        "proven_nonmember": "Die Formel gehört nachweislich nicht zur Familie des einzelnen gedämpften Kosinus.",
        "proven_member": "Die Zugehörigkeit zur Familie des einzelnen gedämpften Kosinus ist nachgewiesen.",
    }
    if value == "unresolved":
        return (
            "Der Definitionsnachweis für das gesamte Fenster ist offen."
            if kind == "Definitionsbereich"
            else "Die Zugehörigkeit zur Familie des einzelnen gedämpften Kosinus ist offen."
        )
    return translations.get(value, f"Prüfstatus für {kind}: {value}")


def tabulate(fig, x_positions, header_y, row_y, headers, rows, highlight=()):
    for x, head in zip(x_positions, headers, strict=True):
        label(fig, x, header_y, head, 9.2, weight="bold", color=GREY, linespacing=1.30)
    for i, values in enumerate(rows):
        y = row_y - i * 0.042
        if i % 2 == 0:
            fig.add_artist(
                plt.Rectangle(
                    (0.078, y - 0.021),
                    0.862,
                    0.037,
                    transform=fig.transFigure,
                    facecolor=LIGHT,
                    edgecolor="none",
                    zorder=-1,
                )
            )
        for j, (x, value) in enumerate(zip(x_positions, values, strict=True)):
            label(fig, x, y, value, 10.3, weight="bold" if j in highlight else "normal")


def overview(pairs):
    fig = page(
        "E64 im Hanford-Rauschen",
        "Budgetvergleich der freien Formelsuche für zwei Signale und zwei Suchfenster.\n"
        "Pro Signal verwenden beide Fenster dieselbe Injektion und dieselbe H1-Rauschrealisierung.",
    )
    label(
        fig,
        0.085,
        0.815,
        "Rekonstruktionsfehler auf den ersten 25 ms",
        13.5,
        weight="bold",
    )
    label(
        fig,
        0.085,
        0.781,
        "Auf dem Messraster sind 103 Werte, auf dem unregelmäßigen Prüfraster 1.024 Werte erfasst.",
        9.7,
        color=GREY,
    )
    error_rows = []
    loss_rows = []
    for before, task in pairs:
        window = "25 ms" if task["n"] == 103 else "50 ms"
        case = [f"{task['frequency_hz']} Hz", window]
        error_rows.append(
            [
                *case,
                number(before.get("nrmse25")),
                number(task.get("first_nrmse25")),
                number(task.get("nrmse25")),
                number(task.get("irregular_nrmse")),
            ]
        )
        loss_rows.append(
            [
                *case,
                number(task.get("loss_zero"), 4),
                number(task.get("loss_injected"), 4),
                number(before.get("loss"), 4),
                number(task.get("loss"), 4),
            ]
        )
    tabulate(
        fig,
        (0.09, 0.221, 0.368, 0.517, 0.681, 0.816),
        0.722,
        0.664,
        (
            "Signal",
            "Suchfenster",
            "1 × 10\nMessraster",
            "Start 1¹\nMessraster",
            "Paket²\nMessraster",
            "Paket²\nPrüfraster",
        ),
        error_rows,
        (4, 5),
    )
    label(
        fig,
        0.085,
        0.486,
        "¹ Ein frischer Start mit dem Seed des Vorlaufs und 1.000 Iterationen.\n"
        "² Eine ausgewählte Formel aus vier Starts mit je 1.000 Iterationen.",
        9.05,
        color=GREY,
        linespacing=1.44,
    )
    label(
        fig,
        0.085,
        0.409,
        "Gewichteter Verlust auf den verrauschten Messpunkten",
        13,
        weight="bold",
    )
    tabulate(
        fig,
        (0.09, 0.221, 0.368, 0.517, 0.681, 0.816),
        0.371,
        0.332,
        ("Signal", "Suchfenster", "Nullkurve", "Injektion", "1 × 10", "Paket"),
        loss_rows,
        (5,),
    )
    label(
        fig,
        0.085,
        0.145,
        "Oben steht das Verhältnis der L₂-Norm des Rekonstruktionsfehlers zur L₂-Norm der sauberen\n"
        "Injektion. Die Nullkurve hat den Wert 1, eine exakte Wiedergabe den Wert 0. Unten steht der\n"
        "gewichtete Verlust über das jeweilige Suchfenster. Die Gewichtung stammt aus denselben\n"
        "64 s Hintergrund wie im Vorlauf. Die Paketauswahl erfolgt nach Trainingsverlust, bei Gleichstand\n"
        "nach Komplexität und Startreihenfolge. Der Rekonstruktionsfehler geht erst in die Auswertung ein.",
        9.15,
        color=GREY,
        linespacing=1.50,
    )
    return fig


def error_components(sample, diagnostic):
    """Reconstruct the orthogonal error decomposition directly from plot points."""
    truth = sample["truth"][:103]
    error = sample["prediction"][:103] - truth
    centered = error - np.mean(error)
    denominator = np.linalg.norm(truth)
    total = np.linalg.norm(error) / denominator
    remainder = np.linalg.norm(centered) / denominator
    share = diagnostic["constant_share_squared_error_first_103"]
    if total == 0:
        if share is not None:
            raise ValueError("Constant share for a zero error")
    elif share is None or not np.isclose(
        share, 1 - (remainder / total) ** 2, rtol=2e-10, atol=1e-14
    ):
        raise ValueError("Offset share differs from the original point data")
    return total, share, remainder


def selection_page(pairs, folder, cases):
    fig = page(
        "Auswahl und Kurvenfehler",
        "Die Suche wählt die Formel mit dem geringsten gewichteten Trainingsverlust. Wie nah sie der\n"
        "sauberen Injektion kommt, zeigt erst der Vergleich auf den ersten 103 Messpunkten.",
    )
    label(fig, 0.085, 0.821, "Vier Starts pro Signal und Fenster", 13, weight="bold")
    ax = axes(fig, [0.285, 0.540, 0.633, 0.217])
    ax.grid(False)
    ax.grid(axis="x", alpha=0.25, lw=0.6)
    ax.axvline(1, ls="--", color=TEAL, lw=1.1)
    names = []
    summary = []
    errors = [1.0]
    for i, (_, task) in enumerate(pairs):
        window = 25 if task["n"] == 103 else 50
        name = f"{task['frequency_hz']} Hz · {window} ms"
        names.append(name)
        if i % 2 == 0:
            ax.axhspan(i - 0.47, i + 0.47, color=LIGHT, lw=0, zorder=-1)
        for j, member in enumerate(task["members"]):
            if member["status"] != "completed":
                continue
            x = member["nrmse25"]
            errors.append(x)
            chosen = member["selected_for_package"]
            ax.scatter(
                x,
                i + (j - 1.5) * 0.20,
                s=35 if chosen else 20,
                color=ORANGE if chosen else BLUE,
                marker="D" if chosen else "o",
                zorder=3,
            )
        if task["status"] != "completed":
            summary.append([name, "—", "—", "—", "—"])
            continue
        sample, _ = csv_rows(task, folder)
        diagnostic = cases[task["id"]]["post_hoc_offset_diagnostic"]
        total, share, remainder = error_components(sample, diagnostic)
        summary.append(
            [
                name,
                number(total),
                "—" if share is None else number(100 * share, 2) + " %",
                number(remainder),
                number(task["weighted_relative_error"]),
            ]
        )
    ax.set_yticks(range(4), names)
    ax.set_ylim(3.47, -0.47)
    if min(errors) > 0:
        ax.set_xscale("log")
        lower = min(errors) * 0.84
        upper = max(errors) * 1.2
        ticks = [
            a * 10.0**k
            for k in range(
                math.floor(math.log10(lower)), math.ceil(math.log10(upper)) + 1
            )
            for a in (1, 2, 5)
            if lower <= a * 10.0**k <= upper
        ]
        ax.set_xticks(ticks, [f"{t:g}".replace(".", ",") for t in ticks])
        ax.set_xlim(lower, upper)
        ax.minorticks_off()
        ax.set_xlabel("Relativer Kurvenfehler · logarithmische Skala")
    else:
        ax.set_xlabel("Relativer Kurvenfehler")
    handles = [
        Line2D([], [], color=ORANGE, ls="None", marker="D", ms=5, label="Paketauswahl"),
        Line2D([], [], color=BLUE, ls="None", marker="o", ms=5, label="Weitere Starts"),
        Line2D([], [], color=TEAL, ls="--", lw=1.1, label="Nullkurve"),
    ]
    fig.legend(
        handles=handles,
        loc="center left",
        bbox_to_anchor=(0.075, 0.782),
        frameon=False,
        ncol=3,
        fontsize=9.1,
        columnspacing=2.2,
    )
    label(
        fig,
        0.085,
        0.472,
        "Innerhalb jeder Gruppe folgen von oben nach unten die Starts 1 bis 4.",
        9,
        color=GREY,
    )
    label(
        fig, 0.085, 0.419, "Wie viel erklärt ein konstanter Versatz?", 13, weight="bold"
    )
    tabulate(
        fig,
        (0.09, 0.31, 0.45, 0.634, 0.80),
        0.373,
        0.316,
        (
            "Signal · Fenster",
            "Fehler\ngesamt",
            "Konstanter\nAnteil¹",
            "Fehler\nRest",
            "Fehler\ngewichtet²",
        ),
        summary,
        (2,),
    )
    label(
        fig,
        0.085,
        0.137,
        "¹ Anteil des Mittelwerts am quadrierten Fehler der ausgewählten Formel auf den ersten 103 Punkten.\n"
        "Der Rest ist der relative Fehler nach rechnerischem Abzug dieses Mittelwerts. Er setzt die Kenntnis\n"
        "der sauberen Injektion voraus. Die nachträgliche Diagnose verändert keine Formel.\n\n"
        "² Gewichteter Fehler der Originalformel relativ zur gewichteten Norm der sauberen Injektion\n"
        "über das gesamte Suchfenster. Auch hier entspricht 1 der Nullkurve.",
        9.0,
        color=GREY,
        linespacing=1.4,
    )
    return fig


def member_page(pairs):
    fig = page(
        "Die 16 Einzelstarts",
        "Jeder Start liefert höchstens eine Formel. Die hervorgehobene Zeile zeigt die jeweilige\n"
        "Paketauswahl nach Trainingsverlust, einschließlich der festgelegten Gleichstandsregeln.",
    )
    x = (0.09, 0.30, 0.407, 0.545, 0.685, 0.812)
    headings = (
        "Signal · Fenster",
        "Start",
        "Verlust",
        "Fehler\n103 Werte",
        "Fehler\nPrüfraster",
        "Zeit / s",
    )
    for pos, heading in zip(x, headings, strict=True):
        label(fig, pos, 0.808, heading, 9.3, weight="bold", color=GREY)
    for i, (_, task) in enumerate(pairs):
        window = 25 if task["n"] == 103 else 50
        if len(task["members"]) != 4:
            raise ValueError("Incomplete member table")
        for j, member in enumerate(task["members"]):
            y = 0.756 - 0.147 * i - 0.032 * j
            chosen = task.get("selected_member") == j + 1
            if member["member"] != j + 1 or member["selected_for_package"] != chosen:
                raise ValueError("Inconsistent original order or selection")
            if chosen:
                fig.add_artist(
                    plt.Rectangle(
                        (0.078, y - 0.020),
                        0.861,
                        0.030,
                        transform=fig.transFigure,
                        facecolor=LIGHT,
                        edgecolor="none",
                        zorder=-1,
                    )
                )
            values = (
                f"{task['frequency_hz']} Hz · {window} ms" if not j else "",
                str(j + 1),
                number(member.get("loss"), 5)
                if member["status"] == "completed"
                else member["status"],
                number(member.get("nrmse25")),
                number(member.get("irregular_nrmse")),
                number(member["costs"]["worker_wall_seconds"], 1),
            )
            for pos, value in zip(x, values, strict=True):
                label(
                    fig,
                    pos,
                    y,
                    value,
                    9.5,
                    weight="bold" if chosen else "normal",
                    color=TEAL if chosen else INK,
                )
    label(
        fig,
        0.085,
        0.169,
        "Der Verlust misst die gewichtete Abweichung von der verrauschten Beobachtung im ganzen\n"
        "Suchfenster. Beide Kurvenfehler beziehen sich auf die saubere Injektion in den ersten 25 ms.\n"
        "Die Spalte Zeit gibt die gemessene Workerzeit an. Die vier Pakete liefen parallel.\n\n"
        "Die vier Starts je Paket nutzen dieselben Daten. Unterschiede zwischen ihnen zeigen, wie\n"
        "empfindlich die Suche auf den Seed reagiert. Sie liefern keine weiteren Rauschrealisierungen.",
        9.3,
        color=GREY,
        linespacing=1.48,
    )
    return fig


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    parser.add_argument("audit_json", type=Path)
    args = parser.parse_args()
    root = args.package
    folder = root / "ergebnisse"
    audit = json.loads(args.audit_json.read_bytes())
    evidence = (folder / "tasks.json").read_bytes()
    if audit["tasks_sha256"] != hashlib.sha256(evidence).hexdigest():
        raise ValueError("Audit belongs to a different set of results.")
    pairs = pair_tasks(
        json.loads(evidence),
        json.loads((root / "inputs/tasks.json").read_text(encoding="utf-8")),
    )
    with (root / "inputs/loss_diagnostic.csv").open(
        newline="", encoding="utf-8"
    ) as file:
        old_losses = {row["id"]: row for row in csv.DictReader(file)}
    for before, task in pairs:
        independent = old_losses[before["id"]]
        for field in ("loss_zero", "loss_injected"):
            if field in task and not np.isclose(
                task[field], float(independent[field]), rtol=2e-8, atol=0.0
            ):
                raise ValueError(
                    f"{task['id']}: reference loss differs from the original run"
                )
        if not np.isclose(
            before["loss"], float(independent["loss_selected"]), rtol=2e-8, atol=0.0
        ):
            raise ValueError(f"{before['id']}: original selected loss mismatch")
        if task["status"] == "completed":
            if not (
                1 <= task["completed_members"] <= 4
                and 1 <= task["selected_member"] <= 4
            ):
                raise ValueError(f"{task['id']}: invalid worker or selection count")
            if task["selected_member"] == 1 and not np.isclose(
                task["first_nrmse25"], task["nrmse25"], rtol=2e-8, atol=1e-10
            ):
                raise ValueError(
                    f"{task['id']}: first member and selected member disagree"
                )
    mpl.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "axes.labelcolor": INK,
            "text.color": INK,
            "xtick.color": INK,
            "ytick.color": INK,
            "pdf.fonttype": 42,
            "font.size": 9.5,
            "path.simplify": False,
        }
    )
    path = folder / "hanford-e64-budgetvergleich.pdf"
    if path.exists():
        raise FileExistsError(path)
    with PdfPages(
        path,
        metadata={
            "Title": "Hanford O3b · Budgetvergleich der freien Formelsuche mit E64",
            "CreationDate": datetime(2026, 12, 12, tzinfo=UTC),
        },
    ) as output:
        first = overview(pairs)
        output.savefig(first)
        plt.close(first)
        selection = selection_page(pairs, folder, audit["cases"])
        output.savefig(selection)
        plt.close(selection)
        for before, task in pairs:
            if task["status"] == "completed":
                pages = finished_pages(task, folder, audit["cases"][task["id"]])
            else:
                fig = page(
                    case_title(task),
                    "Ergebnis des E64-Pakets mit vier geplanten Suchstarts.",
                )
                label(fig, 0.085, 0.800, "Paketstatus", 13.5, weight="bold")
                label(fig, 0.085, 0.752, str(task["status"]), 11)
                pages = [fig]
            for fig in pages:
                output.savefig(fig)
                plt.close(fig)
        last = member_page(pairs)
        output.savefig(last)
        plt.close(last)


if __name__ == "__main__":
    main()
