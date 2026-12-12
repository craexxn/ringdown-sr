"""Plot the H1 development results using only the archived summary."""

import argparse
import json
from pathlib import Path

from matplotlib.figure import Figure


def overview(cases):
    fig = Figure(figsize=(12, 6.1))
    axes = fig.subplots(1, 3, gridspec_kw={"width_ratios": [1.35, 1, 1.4]})
    fig.subplots_adjust(left=0.195, right=0.97, top=0.73, bottom=0.22, wspace=0.28)
    fig.text(
        0.04,
        0.90,
        "Hanford O3b   /   Wie gut helfen 64 Vorwerte?",
        size=20,
        weight="bold",
        color="#163449",
    )
    fig.text(
        0.04,
        0.83,
        "128 gepaarte Rauschfenster aus einer H1-Epoche   ·   64 s Schätzertraining   ·   4096 Hz",
        size=12,
    )
    names = ("Rohdaten", "Vorwertmittel", "Lineare Vorhersage")
    labels = [f"{name}   {ms} ms" for ms in (25, 50) for name in names]
    axes[0].set_yticks(range(6), labels)
    for i, (ax, title) in enumerate(
        zip(
            axes,
            ("Gesamt-RMS [10⁻²⁰ Strain]", "Mittel von Q/N", "Mittel von z²"),
            strict=True,
        )
    ):
        ax.set_title(title, loc="left", weight="bold", pad=12, fontsize=11)
        ax.set_ylim(5.5, -0.5)
        ax.axhline(2.5, color="#9ba9b2", linewidth=1)
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=6)
        ax.grid(axis="x", color="#dddddd", linewidth=0.7)
        if i:
            ax.set_yticks([])
            delta = 0.25 if i == 1 else 0.4
            ax.axvspan(1 - delta, 1 + delta, color="#dfefe8", zorder=-1)
            ax.axvline(1, color="#608178", linestyle="--", linewidth=1)
        ax.set_xlim(left=0)
    colors = ("#005E73", "#B74917", "#60429C")
    for group, n in enumerate((103, 205)):
        for j, arm in enumerate(("raw", "mean", "linear")):
            y = 3 * group + j
            case = cases[f"{arm}_{n}"]
            for ax, metric in zip(axes[:2], ("total_rms", "q_per_sample"), strict=True):
                value = case[metric]
                ax.barh(y, value, height=0.45, color=colors[j])
                ax.annotate(
                    f"{value:.3f}".replace(".", ","),
                    (value, y),
                    xytext=(4, 0),
                    textcoords="offset points",
                    va="center",
                    size=9,
                )
                ax.set_xlim(right=max(ax.get_xlim()[1], 1.3 * value))
            for k, (key, label, marker) in enumerate(
                zip(
                    ("constant", "f200", "f250"),
                    ("Konstante", "200 Hz", "250 Hz"),
                    ("o", "s", "^"),
                    strict=True,
                )
            ):
                axes[2].plot(
                    case[key]["z2_mean"],
                    y + (k - 1) * 0.19,
                    marker=marker,
                    color=colors[j],
                    markersize=6,
                    linestyle="none",
                    label=label if y == 0 else None,
                )
    largest = max(
        case[key]["z2_mean"]
        for case in cases.values()
        for key in ("constant", "f200", "f250")
    )
    axes[2].set_xlim(right=max(2.2, 1.08 * largest))
    legend = axes[2].legend(
        loc="upper center",
        bbox_to_anchor=(0.5, -0.12),
        ncol=3,
        fontsize=9,
        frameon=False,
        handletextpad=0.3,
        columnspacing=0.8,
    )
    for handle in legend.legend_handles:
        handle.set_color("#313e46")
    fig.text(
        0.04,
        0.105,
        "Grün markiert die vorab festgelegten Bereiche für die Rauschkalibrierung.",
        size=10,
    )
    fig.text(
        0.04,
        0.05,
        "Q/N misst die gewichtete Leistung pro Messpunkt. z ist die normierte Projektion auf die jeweilige Prüfrichtung.",
        size=10,
    )
    return fig


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("summary", type=Path)
    parser.add_argument("png", type=Path)
    args = parser.parse_args()
    figure = overview(json.loads(args.summary.read_text())["cases"])
    with args.png.open("xb") as file:
        figure.savefig(file, format="png", dpi=170)
