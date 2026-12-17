"""Summarize the pinned H1 Manjaro 001 transfer without touching the selections."""

import argparse
from pathlib import Path

from hanford_assessment import index_records
from hanford_case_plan import LONG, SHORT, SIGNALS
from window_plots import _pdf

from ringdown_sr import assessment_sources as sources
from ringdown_sr import noise_background_plots as graphics

SHA256 = "4bbdf69f04e121df9f5013e043725579b7f3a79da7d7be87241e55362a351238"
INK, MUTED, GRID = "#152e47", "#43566b", "#dce4ec"
METHODS = {
    "O": ("#25579e", "s", "O  ·  ungewichtet"),
    "E64": ("#007262", "o", "E64  ·  gewichtet"),
    "OLS": ("#a85213", "^", "OLS  ·  Form bekannt"),
    "GLS": ("#81478c", "D", "GLS  ·  Form bekannt"),
}


def _rows(raw):
    """Retain the unpaired 25 ms estimate and both of its classical controls."""
    if sources.sha256(raw) != SHA256:
        raise ValueError("Expected the original H1 Manjaro 001 final/results.json.")
    report = sources.read_json(raw)
    index = index_records(report["records"])
    for f, tau in SIGNALS.items():
        for block in range(1, 8):
            row = {
                "frequency_hz": f,
                "decay_time_s": tau,
                "block": block,
                "null_L25": report["summary"]["null_relative_l2"],
            }
            for arm in ("O", "E64"):
                for n, ms in ((SHORT, 25), (LONG, 50)):
                    r = index[f, block, n, arm]
                    row[f"{arm}_{ms}ms_case_id"] = r["case_id"]
                    row[f"{arm}_{ms}ms_L25"] = r["errors"]["main"]["relative_l2"]
                    row[f"{arm}_{ms}ms_reason"] = r["reason"]
                    row[f"{r['reference_method']}_{ms}ms_L25"] = r[
                        "reference_relative_l2"
                    ]
                long = row[f"{arm}_50ms_L25"]
                row[f"{arm}_delta_L25"] = (
                    None if long is None else long - row[f"{arm}_25ms_L25"]
                )
            yield row


def _panel(fig, rect):
    ax = fig.add_axes(rect, ylim=(7.55, 0.45), yticks=range(1, 8))
    ax.spines[:].set_visible(False)
    ax.tick_params(which="both", length=0, labelsize=9, colors=MUTED, pad=6)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color=GRID, linewidth=0.65)
    return ax


def _errors(fig, x, rows):
    ax = _panel(fig, (x, 0.568, 0.385, 0.186))
    ax.set_xscale("log")
    ax.set_xticks(
        [0.01, 0.1, 1, 10, 100, 1000], ["0,01", "0,1", "1", "10", "100", "1.000"]
    )
    ax.set_xlim(0.006, 1200)
    ax.grid(axis="x", color=GRID, linewidth=0.65)
    ax.set_ylabel("Block", color=MUTED)
    ax.axvline(1, ls="--", color=INK, lw=1.1, label="Nullkurve")
    for method, (color, marker, label) in METHODS.items():
        values = [r[f"{method}_25ms_L25"] for r in rows]
        offset = 0.16 if method in ("E64", "GLS") else -0.16
        ax.scatter(
            values,
            [r["block"] + offset for r in rows],
            s=54,
            c=color,
            marker=marker,
            label=label,
            edgecolors="white",
            linewidth=0.7,
            zorder=3,
        )
    return ax


def _changes(fig, x, rows, arm):
    # The differences for O are orders of magnitude smaller than those for E64.
    ax = _panel(fig, (x, 0.162, 0.11, 0.159))
    color = METHODS[arm][0]
    if arm == "O":
        ax.set_ylabel("Block", color=MUTED)
    else:
        ax.tick_params(labelleft=False)
    ticks = [-1, -0.5, 0] if arm == "O" else [-600, 0, 200]
    ax.set_xticks(ticks, [str(v).replace(".", ",").replace("-", "−") for v in ticks])
    ax.set_xlim((-1.2, 0.35) if arm == "O" else (-700, 250))
    ax.axvline(0, color=INK, lw=0.8)
    values = [r[f"{arm}_delta_L25"] for r in rows]
    valid = [v for v in values if v is not None]
    for i, v in enumerate(values, 1):
        if v is not None:
            ax.barh(i, v, color=color, height=0.42)
        label = (
            "fehlt" if v is None else f"{v:+.3g}".replace(".", ",").replace("-", "−")
        )
        ax.text(
            1.68,
            i,
            label,
            transform=ax.get_yaxis_transform(),
            va="center",
            ha="right",
            color=INK if v is not None else "#9b311f",
            fontsize=9,
        )
    count = sum(v < 0 for v in valid)
    fig.text(
        x,
        0.337,
        f"{arm}    ·    {count}/{len(valid)} mit Δ < 0",
        size=10,
        weight="bold",
        color=color,
    )


def _overview(rows):
    fig = graphics._figure((10, 13))

    def text(y, s, size=10, color=MUTED, bold=False, x=0.058):
        fig.text(
            x, y, s, fontsize=size, color=color, weight="bold" if bold else "normal"
        )

    text(
        0.956,
        "LIGO HANFORD    /    O3b      •      FALLSTUDIE 001",
        10,
        "#007262",
        True,
    )
    text(0.911, "Ringdown-Rekonstruktion im Detektorrauschen", 20, INK, True)
    text(
        0.878,
        "Zwei künstliche Signale an denselben sieben Zeitpunkten in einem einzigen H1-Abschnitt.",
    )
    text(
        0.855,
        "L₂₅ ist der relative ungewichtete L₂-Fehler auf 1.024 Prüfzeiten der ersten 25 ms. Kleinere Werte sind besser.",
    )
    text(0.811, "01    Methodenvergleich bei 25 ms Suchfenster", 14, INK, True)
    for (f, tau), x in zip(SIGNALS.items(), (0.107, 0.572), strict=True):
        group = [r for r in rows if r["frequency_hz"] == f]
        label = f"{f} Hz   /   {tau * 1000:g} ms Abklingzeit"
        for y in (0.774, 0.365):
            text(y, label, 11, INK, True, x)
        ax = _errors(fig, x, group)
        count = sum(r["E64_25ms_L25"] < r["O_25ms_L25"] for r in group)
        text(0.493, f"E64 liegt in {count} von 7 Blöcken unter O.", 10, INK, True, x)
        _changes(fig, x, group, "O")
        _changes(fig, x + 0.202, group, "E64")
    handles, labels = ax.get_legend_handles_labels()
    fig.legend(
        handles[1:] + handles[:1],
        labels[1:] + labels[:1],
        ncols=5,
        frameon=False,
        loc="center",
        bbox_to_anchor=(0.5, 0.521),
        fontsize=9.6,
        columnspacing=1.35,
        handletextpad=0.45,
        labelcolor=INK,
    )
    text(
        0.464,
        "Logarithmische Skala. L₂₅ < 1 bei allen 14 GLS-Fits, einem OLS-Fit und zwei E64-Formeln (250 Hz, Blöcke 2 und 5).",
    )
    text(0.419, "02    Wie ändert sich L₂₅ mit dem Suchfenster?", 14, INK, True)
    text(
        0.393,
        "Δ = L₂₅ bei 50 ms − L₂₅ bei 25 ms. Negative Werte begünstigen 50 ms. O und E64 haben verschiedene Skalen.",
    )
    best = next(
        r["E64_50ms_L25"] for r in rows if r["frequency_hz"] == 250 and r["block"] == 2
    )
    text(
        0.115,
        f"Bei 50 ms schlägt eine freie Formel die Nullkurve, E64 in Block 2 bei 250 Hz (L₂₅ = {best:.3f})".replace(
            ".", ","
        )
        + ".",
    )
    text(
        0.093,
        "Bei E64 ändert sich mit der Fensterlänge auch die aus 64 s Hintergrund geschätzte Kovarianz.",
    )
    text(
        0.071,
        "Block 6 bei 250 Hz und 50 ms blieb für E64 wegen zu breiter Referenzintervalle ohne Formelauswahl.",
    )
    text(
        0.049,
        "OLS und GLS schätzen nur die Amplitude. Die freien Suchen O und E64 erhalten keine vorgegebene Signalform.",
    )
    text(
        0.018,
        "hanford-case-manjaro-001   /   final/results.json     •     SHA-256   "
        + SHA256,
        7.6,
    )
    return fig


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    rows = list(_rows(args.results.read_bytes()))
    pdf = _pdf(_overview, rows)
    args.output.mkdir(parents=True, exist_ok=True)
    for ext, raw in (("pdf", pdf), ("csv", graphics._csv(rows))):
        with (args.output / f"hanford-kurzbefund.{ext}").open("xb") as stream:
            stream.write(raw)


if __name__ == "__main__":
    main()
