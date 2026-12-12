"""Show the marginal amplitude information under the two known noise laws."""

import argparse
import csv
from pathlib import Path

from check_window_pairing import LONG, SHORT, additional_information
from matplotlib.figure import Figure

from ringdown_sr import main_study_inputs as inputs
from ringdown_sr.signals import ringdown_signal, sample_times


def plot(output):
    output.mkdir(parents=True, exist_ok=False)
    times = sample_times(LONG, inputs.SAMPLE_RATE)
    data = {"t_s": times}
    fig = Figure(figsize=(11, 6.3))
    fig.subplots_adjust(left=0.09, right=0.95, top=0.72, bottom=0.36, wspace=0.17)
    fig.text(
        0.055,
        0.91,
        "Wie viel Amplitudeninformation kommt nach 25 ms hinzu?",
        weight="bold",
        size=18,
    )
    fig.text(
        0.055,
        0.85,
        "Bekannte Signalform und Kovarianz   ·   4096 Hz   ·   Anteil der letzten 102 Messpunkte an allen 205",
        size=11,
    )
    labels = [("Weiß", 0.0), ("AR(1), ρ = 0,65", inputs.RHO)]
    for i, (ax, (name, pars)) in enumerate(
        zip(fig.subplots(1, 2), inputs.SIGNALS.items(), strict=True)
    ):
        h = ringdown_signal(times, **pars)
        data[name] = h
        f, tau = pars["frequency_hz"], pars["decay_time_s"]
        ax.set_title(
            f"{f:g} Hz   /   {tau * 1000:g} ms", weight="bold", size=13, pad=10
        )
        ax.axvspan(25, 50, color="#e1eff5")
        ax.axhline(0, color="0.5", lw=0.7)
        ax.axvline(25, color="#327395", ls="--", lw=1)
        for group, color in (
            (slice(0, SHORT), "#253c56"),
            (slice(SHORT, None), "#086c89"),
        ):
            ax.scatter(1000 * times[group], h[group], s=10, color=color)
        ax.text(
            37.5, 0.77, "Zusätzliche\nMesspunkte", ha="center", color="#055b77", size=10
        )
        ax.set(
            xlim=(-0.7, 50),
            ylim=(-0.8, 1.08),
            xlabel="Zeit seit Beginn [ms]",
            xticks=[0, 10, 20, 25, 30, 40, 50],
        )
        if i == 0:
            ax.set_ylabel("Signal [dimensionslos]")
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", alpha=0.17)
        left, right = ax.get_position().x0, ax.get_position().x1
        for j, (label, rho) in enumerate(labels):
            pct = 100 * additional_information(h, rho)
            y = 0.207 - 0.06 * j
            fig.text(left, y, label, size=11)
            fig.text(
                right,
                y,
                f"{pct:.6f} %".replace(".", ","),
                weight="bold",
                ha="right",
                color="#055b77",
                size=13,
            )
    fig.text(
        0.055,
        0.063,
        "h(t) = exp(−t/τ) cos(2πft)   ·   t und τ in s, f in Hz   ·   Anteil = (I₂₀₅ − I₁₀₃) / I₂₀₅   ·   I = hᵀ K⁻¹ h",
        size=10,
    )
    fig.text(
        0.055,
        0.021,
        "Die Rechnung setzt die Form voraus. Sie liefert keine Fehlerprognose für eine freie Formelsuche.",
        size=9,
        color="#415065",
    )
    with (output / "signals.csv").open("x", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(data)
        writer.writerows(zip(*data.values(), strict=True))
    fig.savefig(output / "information.pdf", metadata={"CreationDate": None})
    fig.savefig(output / "information.png", dpi=130)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    plot(parser.parse_args().output)
