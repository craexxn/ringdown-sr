"""Render H1 selections and signed contrasts, preserving the original point grids."""

import textwrap

import hanford_assessment as assessment
import numpy as np
import window_plots as plots
from hanford_case_plan import FS, LONG, SHORT, SIGNALS
from matrix_supplement_report import _plot_scale

from ringdown_sr import noise_background_plots as graphics

_INK, _GREEN, _BLUE = "#183049", "#007669", "#2166ac"
_FITS = {"O": "OLS", "E64": "GLS"}
_CONTRASTS = (
    ("E64_minus_O_25", "E64 − O   ·   25 ms"),
    ("E64_minus_O_50", "E64 − O   ·   50 ms"),
    ("O_50_minus_25", "50 − 25 ms   ·   O"),
    ("E64_50_minus_25", "50 − 25 ms   ·   E64"),
    ("O_minus_OLS_25", "O − OLS   ·   25 ms"),
    ("O_minus_OLS_50", "O − OLS   ·   50 ms"),
    ("E64_minus_GLS_25", "E64 − GLS   ·   25 ms"),
    ("E64_minus_GLS_50", "E64 − GLS   ·   50 ms"),
)


def _rows(case, points, ms):
    """Reuse the frozen grid checks and attach the matching fixed-shape prediction."""
    rows = plots._rows(points, ms)
    for data in points.values():
        reference = np.asarray(data["reference"])
        if reference.shape != data["time_s"].shape or not np.isfinite(reference).all():
            raise ValueError("Invalid H1 reference grid.")
    for row in rows:
        row.update(
            case_id=case["case_id"],
            gps_second=case["gps_second"],
            sample_in_second=case["sample_in_second"],
            unit="1e-20 strain",
            fit=_FITS[case["arm"]],
            reference=float(points[row["grid"]]["reference"][row["index_zero_based"]]),
        )
    return rows


def _domain(record, key, ms):
    status = plots._DOMAIN[record["proofs"][key]["domain"]["status"]]
    rank = record["rank"]
    if rank and rank["denominators"][key]["status"] == "proven_zero":
        status += ", Nennernullstelle nachgewiesen"
    return f"0–{ms} ms   {status}"


def _number(value):
    return "fehlt" if value is None else f"{value:.5g}".replace(".", ",")


def _curve(case, record, rows, ms, formula):
    lines = textwrap.wrap(
        formula, width=128, break_on_hyphens=False, drop_whitespace=False
    )
    height = 10.0 + 0.18 * len(lines)
    fig = graphics._figure((11.7, height))
    fig.subplots_adjust(
        left=0.115,
        right=0.964,
        top=1 - 1.53 / height,
        bottom=1 - 8.02 / height,
        hspace=0.36,
    )

    def text(y, label, **style):
        fig.text(0.055, 1 - y / height, label, **style)

    f, tau = case["frequency_hz"], case["decay_time_s"]
    fit = _FITS[case["arm"]]
    role = (
        f"FALLSTUDIE   ·   BLOCK {case['block']}"
        if case["block"]
        else "TECHNISCHE PROBE"
    )
    text(
        0.31,
        f"HANFORD   /   O3b   ·   {role}      |      {case['case_id']}      |      GPS {case['gps_second']} + {case['sample_in_second']}/{FS} s",
        size=10,
        color=_GREEN,
        weight="bold",
    )
    text(
        0.68,
        f"{f} Hz und {tau * 1000:g} ms Abklingzeit   ·   Suche mit {case['arm']} über {ms} ms",
        size=17,
        weight="bold",
        color=_INK,
    )
    text(
        0.97,
        f"Relativer L₂-Fehler auf den ersten 25 ms   ·   Freie Formel   {_number(record['errors']['main']['relative_l2'])}      |      {fit}   {_number(record['reference_relative_l2'])}      |      Nullkurve   1",
        color=_INK,
    )

    measured, known, prediction, residual = fig.subplots(4, 1, sharex=True)
    for ax in fig.axes:
        plots._decorate(ax)
        if ms == 50:
            ax.axvline(25, color="0.5", linestyle="--", linewidth=0.9, zorder=0)
    # Keep raw data and known-shape controls visible even with extreme SR spikes.
    samples = [r for r in rows if r["grid"] == "training"]
    for ax, series in (
        (measured, (("observed", "H1 mit Injektion", "#536e91", "x"),)),
        (
            known,
            (
                ("reference", f"{fit} mit vorgegebener Form", "#bc4c13", "o"),
                ("truth", "Saubere Injektion", _GREEN, "+"),
            ),
        ),
    ):
        for key, label, color, marker in series:
            ax.scatter(
                [1000 * r["time_s"] for r in samples],
                [r[key] for r in samples],
                label=label,
                c=color,
                marker=marker,
                s=15,
            )
        ax.set_ylabel("Strain [10⁻²⁰]")

    for ax, key, label in (
        (prediction, "prediction", "Freie Formel"),
        (residual, "residual", "Formel − Injektion"),
    ):
        scale, suffix = _plot_scale(r[key] for r in rows)
        for grid, (name, color, marker, size) in plots._GRIDS.items():
            group = [r for r in rows if r["grid"] == grid]
            if group:
                plots._scatter(
                    ax,
                    [1000 * r["time_s"] for r in group],
                    [r[key] for r in group],
                    scale=scale,
                    label=name,
                    c=color,
                    marker=marker,
                    s=size,
                )
        ax.set_ylabel(label + "\n[10⁻²⁰ Strain]" + suffix)
        if record["candidate"] is None:
            ax.text(
                0.5,
                0.58,
                "Keine Auswahl",
                ha="center",
                color="#b00020",
                transform=ax.transAxes,
            )
    for ax in (measured, known, prediction):
        ax.legend(
            loc="lower center",
            bbox_to_anchor=(0.5, 1),
            frameon=False,
            fontsize=9,
            ncols=5,
            borderaxespad=0,
        )
    residual.set(
        xlabel="Zeit t seit Beginn der Injektion [ms]",
        xlim=(-0.01 * ms, 1.01 * ms),
        xticks=range(0, ms + 1, 5),
    )

    domains = _domain(record, "common", 25)
    if ms == 50:
        domains += "     ·     " + _domain(record, "full", 50)
    text(8.67, domains, size=9, color=_INK, weight="bold")
    text(
        8.90,
        "Nur Rasterpunkte. Rote Kreuze am unteren Rand markieren fehlende Vorhersagen. Achsen separat skaliert.",
        size=9,
    )
    text(
        9.14,
        f"A * (exp(-t / {tau}) * cos(2 * pi * {f} * t))     A Injektion = {case['amplitude']!r}     A {fit} = {case['reference_amplitude']!r}",
        family="monospace",
        size=9,
    )
    text(
        9.39,
        "Originalformel   ·   Zeitargument in s   ·   Amplituden und Formelausgabe in 10⁻²⁰ Strain",
        size=10,
        weight="bold",
        color=_INK,
    )
    text(
        9.5,
        "\n".join(lines),
        va="top",
        fontsize=9,
        family="monospace",
        parse_math=False,
    )
    return fig


def plot_files(case, record) -> dict[str, bytes]:
    """Bind the unmodified equation, all samples and evaluation points to one package."""
    ms = {SHORT: 25, LONG: 50}[case["n"]]
    rows = _rows(case, assessment.plot_data(case, record), ms)
    candidate = record["candidate"]
    formula = (
        candidate["display_equation"]
        if candidate is not None
        else f"Keine Originalformel verfügbar ({record['reason']})."
    )
    return {
        "curve.formula.txt": formula.encode(),
        "curve.csv": graphics._csv(rows),
        "curve.pdf": plots._pdf(_curve, case, record, rows, ms, formula),
    }


def _overview(rows):
    fig = graphics._figure((13.5, 10.3))
    fig.subplots_adjust(
        left=0.085, right=0.97, top=0.84, bottom=0.115, hspace=0.68, wspace=0.36
    )
    fig.text(
        0.055,
        0.949,
        "Hanford O3b   ·   Unterschiede im relativen L₂-Fehler",
        weight="bold",
        size=18,
        color=_INK,
    )
    fig.text(
        0.055,
        0.908,
        "Δ = linker Fehler − rechter Fehler auf 1.024 Prüfzeiten der ersten 25 ms. Ein negatives Δ spricht für die links genannte Variante.",
        color=_INK,
    )
    axes = fig.subplots(4, 4)
    for j, (name, label) in enumerate(_CONTRASTS):
        for i, (f, tau) in enumerate(SIGNALS.items()):
            ax = axes[2 * (j // 4) + i, j % 4]
            group = [
                r for r in rows if r["contrast"] == name and r["frequency_hz"] == f
            ]
            values = [r["value"] for r in group]
            plots._decorate(ax)
            scale, suffix = _plot_scale(values)
            color = _GREEN if j == 0 else _BLUE
            plots._scatter(
                ax, [r["block"] for r in group], values, scale=scale, s=24, c=color
            )
            ax.set(xticks=range(1, 8), xlim=(0.5, 7.5), ylabel="Δ [1]" + suffix)
            ax.set_title(
                f"{label}\n{f} Hz, {tau * 1000:g} ms   ·   {len(values) - values.count(None)}/7 Paare",
                color=color,
                size=10,
                weight="bold",
            )
    fig.text(0.5, 0.062, "Block der Platzierung", ha="center", color=_INK)
    fig.text(
        0.055,
        0.023,
        "Grün markiert den primären Vergleich. Rote Kreuze am unteren Rand zeigen fehlende Paare. Achsen separat skaliert. OLS und GLS verwenden die bekannte Form.",
        size=9,
    )
    return fig


def summary_files(records) -> dict[str, bytes]:
    """Retain the two constituent errors and availability for all 112 planned contrasts."""
    index = assessment.index_records(records)
    rows = []
    for f, tau in SIGNALS.items():
        contrasts = assessment.contrasts(index, f)
        for name, _ in _CONTRASTS:
            rows.extend(
                {"frequency_hz": f, "decay_time_s": tau, "contrast": name, **pair}
                for pair in contrasts[name]["values"]
            )
    return {
        "deltas.csv": graphics._csv(rows),
        "deltas.pdf": plots._pdf(_overview, rows),
    }
