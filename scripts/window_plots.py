"""Render only the frozen time grids and selected originals of the window comparison."""

import io
import textwrap

import matplotlib
import numpy as np
from matrix_supplement_report import _plot_scale
from window_assessment import plot_data

from ringdown_sr import main_study_inputs as inputs
from ringdown_sr import noise_background_plots as graphics

_SIGNALS = {"signal_200_4ms": "200 Hz / 4 ms", "signal_250_6ms": "250 Hz / 6 ms"}
_NOISE = {"ar1": "AR(1), ρ = 0,65", "white": "Weiß"}
_DOMAIN = {
    "defined_everywhere": "überall definiert",
    "removable_holes": "hebbare Lücken",
    "nonremovable_singularities": "nicht hebbare Singularitäten",
    "mixed": "gemischte Lücken",
    "nowhere_defined": "nirgends definiert",
    "unresolved": "offen",
    "not_assessed": "ungeprüft",
}
_GRIDS = {
    "main": ("Hauptraster", "#d95f02", ".", 12),
    "extra": ("Zusatzraster", "#00827c", ".", 12),
    "support": ("Stützraster", "#7b3294", "+", 8),
    "training": ("Native Vorhersage", "#2166ac", "o", 11),
    "endpoints": ("Randwerte", "#151515", "x", 27),
    "end_50": (None, "#151515", "x", 27),
}


def _pdf(draw, *args):
    """Use fixed style and PDF metadata also for the read-only local replay."""
    defaults = {k: v for k, v in matplotlib.rcParamsDefault.items() if k != "backend"}
    with matplotlib.rc_context(defaults):
        figure = draw(*args)
        try:
            stream = io.BytesIO()
            figure.savefig(stream, format="pdf", metadata={"CreationDate": None})
            return stream.getvalue()
        finally:
            figure.clear()


def _rows(points, duration):
    sizes = {"training": 103, "main": 1024, "support": 1024, "endpoints": 2}
    if duration == 50:
        sizes.update(training=205, extra=1024, end_50=1)
    if points.keys() != sizes.keys():
        raise ValueError("Missing or unexpected window plot grid.")
    rows = []
    for grid, count in sizes.items():
        data = points[grid]
        times = data["time_s"]
        if len(times) != count or not np.all((0 <= times) & (times <= duration / 1000)):
            raise ValueError("Wrong number of points or extrapolation in window plot.")
        predictions = data["prediction"]
        observed = data["observed"] if grid == "training" else [None] * count
        values = zip(
            times,
            data["truth"],
            observed,
            [None] * count if predictions is None else predictions,
            data["reasons"],
            strict=True,
        )
        for i, (t, h, y, prediction, reason) in enumerate(values):
            value = None if prediction is None else graphics._number(prediction)
            if (value is None) != bool(reason):
                raise ValueError("Missing or contradictory plot point status.")
            rows.append(
                {
                    "grid": grid,
                    "index_zero_based": i,
                    "time_s": float(t),
                    "truth": float(h),
                    "observed": None if y is None else float(y),
                    "prediction": value,
                    "residual": None if value is None else value - float(h),
                    "reason": reason,
                }
            )
    return rows


def _scatter(ax, times, values, *, scale, **style):
    # Missing values get their own axis-relative marks, never a data ordinate.
    ax.scatter(times, [np.nan if v is None else v / scale for v in values], **style)
    missing = [t for t, v in zip(times, values, strict=True) if v is None]
    if missing:
        ax.scatter(
            missing,
            [0.023] * len(missing),
            s=12,
            marker="x",
            c="#b00020",
            transform=ax.get_xaxis_transform(),
        )


def _decorate(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.2)
    ax.axhline(0, color="0.6", linewidth=0.7, zorder=0)
    ax.margins(y=0.12)


def _case_figure(case, item, rows, duration, formula):
    lines = textwrap.wrap(
        formula, width=128, break_on_hyphens=False, drop_whitespace=False
    )
    height = 8.5 + 0.18 * len(lines)
    fig = graphics._figure((11.7, height))
    fig.subplots_adjust(
        left=0.11,
        right=0.96,
        top=1 - 1.14 / height,
        bottom=1 - 7.30 / height,
        hspace=0.25,
    )
    title = f"{_SIGNALS[case['signal']]}   ·   {_NOISE[case['noise']]}   ·   Suche über {duration} ms mit K"
    fig.text(0.06, 1 - 0.38 / height, title, size=16, weight="bold")
    domains = "   ·   ".join(
        f"0–{ms} ms   {_DOMAIN[item['proofs'][key]['domain']['status']]}"
        for key, ms in (("common", 25), ("full", 50))
        if ms <= duration
    )
    fig.text(
        0.06,
        1 - 0.67 / height,
        f"{case['case_id']}   ·   Definitionsbereich   {domains}",
        size=10,
    )
    data, prediction, residual = fig.subplots(3, 1, sharex=True)
    for ax in (data, prediction, residual):
        _decorate(ax)
        if duration == 50:
            ax.axvline(25, color="0.5", linestyle="--", linewidth=0.9, zorder=0)
    # A separate reference axis keeps the observed signal legible even for huge spikes.
    samples = [r for r in rows if r["grid"] == "training"]
    for key, label, color, marker in (
        ("observed", "Messpunkte", "#5e6774", "x"),
        ("truth", "Sauberes Signal", "#137361", "o"),
    ):
        data.scatter(
            [1000 * r["time_s"] for r in samples],
            [r[key] for r in samples],
            label=label,
            c=color,
            marker=marker,
            s=12,
        )
    data.set_ylabel("Signal [1]")
    data.legend(loc="upper right", ncols=2, fontsize=9, frameon=False)
    for ax, key, label in (
        (prediction, "prediction", "Vorhersage"),
        (residual, "residual", "Vorhersage − Signal"),
    ):
        scale, suffix = _plot_scale(r[key] for r in rows)
        for grid, (name, color, marker, size) in _GRIDS.items():
            group = [r for r in rows if r["grid"] == grid]
            if group:
                _scatter(
                    ax,
                    [1000 * r["time_s"] for r in group],
                    [r[key] for r in group],
                    scale=scale,
                    label=name,
                    c=color,
                    marker=marker,
                    s=size,
                )
        ax.set_ylabel(label + ("\n[1]" + suffix if suffix else " [1]"))
    prediction.legend(
        loc="lower center",
        bbox_to_anchor=(0.5, 1),
        frameon=False,
        fontsize=9,
        ncols=5,
        borderaxespad=0,
    )
    residual.set(
        xlabel="Zeit seit Signalbeginn [ms]",
        xlim=(-0.01 * duration, duration * 1.01),
        xticks=range(0, duration + 1, 5),
    )
    fig.text(
        0.06,
        1 - 7.98 / height,
        "Originalformel   ·   Zeitargument in s   ·   Werte dimensionslos   ·   Rotes Kreuz am unteren Rand bei fehlender Vorhersage",
        size=9,
    )
    fig.text(
        0.06,
        1 - 8.13 / height,
        "\n".join(lines),
        va="top",
        fontsize=9,
        family="monospace",
        parse_math=False,
    )
    return fig


def plot_files(case, assessment):
    """Return one PDF, round-trip point table and exact formula per planned search window."""
    data = plot_data(case, assessment)
    files = {}
    for key, ms in (("short", 25), ("long", 50)):
        item = assessment[key]
        if key == "short" and case["short"] is None:
            if item is not None or data[key] is not None:
                raise ValueError("Technical plot cannot include a short search.")
            continue
        rows = _rows(data[key], ms)
        candidate = item["candidate"]
        formula = (
            candidate["display_equation"]
            if candidate is not None
            else f"Keine Originalformel verfügbar ({item['reason']})."
        )
        files[f"{ms}ms.formula.txt"] = formula.encode()
        files[f"{ms}ms.csv"] = graphics._csv(rows)
        files[f"{ms}ms.pdf"] = _pdf(_case_figure, case, item, rows, ms, formula)
    return files


def _overview(rows):
    fig = graphics._figure((11.7, 7.4))
    fig.subplots_adjust(
        left=0.10, right=0.97, top=0.76, bottom=0.14, hspace=0.53, wspace=0.25
    )
    fig.text(
        0.06,
        0.92,
        "Änderung des relativen L2-Fehlers auf den ersten 25 ms",
        size=17,
        weight="bold",
    )
    fig.text(
        0.06,
        0.86,
        "K   ·   1.024 gemeinsame Prüfzeiten   ·   Δ = Fehler der 50-ms-Suche − Fehler der 25-ms-Suche   ·   Δ < 0 begünstigt 50 ms",
        size=10,
    )
    for axes, (signal, signal_label) in zip(
        fig.subplots(2, 2), _SIGNALS.items(), strict=True
    ):
        for ax, (noise, noise_label) in zip(axes, _NOISE.items(), strict=True):
            group = [r for r in rows if r["signal"] == signal and r["noise"] == noise]
            values = [r["value"] for r in group]
            scale, suffix = _plot_scale(values)
            _decorate(ax)
            _scatter(
                ax, [r["block"] for r in group], values, scale=scale, s=18, c="#2166ac"
            )
            ax.set_title(
                f"{signal_label}   ·   {noise_label}   ·   {len(values) - values.count(None)}/{len(values)} Paare",
                fontsize=11,
                weight="bold",
            )
            ax.set(
                ylabel="Δ [1]" + suffix,
                xlabel="Block",
                xticks=[1, *range(2, len(group) + 1, 2 if noise == "ar1" else 1)],
                xlim=(0, len(group) + 1),
            )
    fig.text(
        0.06,
        0.035,
        "Achsen je Gruppe separat skaliert. Rotes Kreuz am unteren Rand bei fehlender Differenz. Weißes Rauschen dient als deskriptive Kontrolle.",
        size=9,
    )
    return fig


def summary_files(records):
    """Show every registered block, including incomplete pairs, on the primary grid."""
    records = list(records)
    specs = inputs.case_specs()
    if [r["case_id"] for r in records] != [s["id"] for s in specs]:
        raise ValueError("Incomplete or reordered scientific plot inventory.")
    rows = [
        {
            "case_id": record["case_id"],
            "signal": spec["signal_id"],
            "noise": spec["noise_model"],
            "block": spec["block"],
            **{
                key: record["deltas"]["main"][key]
                for key in ("short", "long", "value", "reason")
            },
        }
        for spec, record in zip(specs, records, strict=True)
    ]
    return {"deltas.csv": graphics._csv(rows), "deltas.pdf": _pdf(_overview, rows)}
