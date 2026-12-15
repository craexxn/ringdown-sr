"""Plot the two fixed-shape amplitude controls on the development grid only."""

import io

import matplotlib as mpl
import numpy as np
from hanford_case_calibration import FS, LONG, SHORT, START
from hanford_case_plan import SIGNALS
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.ticker import FuncFormatter

from ringdown_sr import assessment_sources as sources
from ringdown_sr import noise_background_plots as graphics
from ringdown_sr.signals import ringdown_signal

INK, MEASURED, OLS, GLS = "#183049", "#536e91", "#bc4c13", "#008476"


def _windows(data, example, f, tau):
    """Keep archived observations, truth and signed coefficients in 10⁻²⁰ strain."""
    t, y, truth = data["time_s"], data[f"observed_{f}"], data[f"truth_{f}"]
    h = ringdown_signal(t, amplitude=1.0, frequency_hz=f, decay_time_s=tau)
    if (
        not np.array_equal(t, np.arange(LONG) / FS)
        or not np.array_equal(truth, example["amplitude"] * h)
        or not np.array_equal(y, data["noise"] + truth)
        or not np.isfinite(y).all()
    ):
        raise ValueError("Wrong development inputs for the H1 control plot.")
    for n, ms in ((SHORT, 25), (LONG, 50)):
        packages = [example["packages"][f"{n}-{arm}"] for arm in ("O", "E64")]
        for package in packages:
            bindings = package["input_sha256"]
            if bindings["time_s"] != sources.fingerprint(t[:n]) or bindings[
                "observed"
            ] != sources.fingerprint(y[:n]):
                raise ValueError("Different H1 observations in the control plot.")
        amplitudes = [example["amplitude"], *(p["amplitude"] for p in packages)]
        if not np.isfinite(amplitudes).all():
            raise ValueError("Invalid H1 amplitude.")
        yield (
            ms,
            amplitudes,
            (t[:n], y[:n], truth[:n], *(a * h[:n] for a in amplitudes[1:])),
        )


def _page(pdf, rows, data, report, f, tau):
    gps = report["development_gps"]
    example = report["development"][str(f)]
    fig = graphics._figure((11.7, 8.3))
    axes = fig.subplots(2, 2, sharex="col", sharey="row")
    fig.subplots_adjust(
        left=0.1, right=0.962, top=0.77, bottom=0.32, hspace=0.2, wspace=0.09
    )
    text = fig.text
    text(
        0.055,
        0.94,
        "HANFORD   /   O3b     •     TECHNISCHE VORPRÜFUNG",
        size=10,
        weight="bold",
        color=GLS,
    )
    text(
        0.055,
        0.885,
        f"Amplitudenschätzung bei {f} Hz und {tau * 1000:g} ms Abklingzeit",
        size=19,
        weight="bold",
        color=INK,
    )
    text(
        0.055,
        0.842,
        f"Entwicklungsinjektion bei GPS {gps}   ·   {FS} Hz   ·   Phase 0   ·   Vorgegebene Wellenform ohne freie Suche",
        color=INK,
    )
    formula = f"A * (exp(-t / {tau}) * cos(2 * pi * {f} * t))"
    text(0.055, 0.184, "Originalmodell", weight="bold", color=INK)
    text(0.21, 0.184, f"s(t) = {formula}", family="monospace", color=INK)
    text(0.055, 0.141, "Amplitude A", weight="bold", color=INK)
    for x, name, color in zip(
        (0.21, 0.47, 0.73),
        ("Injektion", "OLS", "GLS mit E64"),
        (INK, OLS, GLS),
        strict=True,
    ):
        text(x, 0.141, name, weight="bold", color=color)
    for col, (ms, amplitudes, points) in enumerate(_windows(data, example, f, tau)):
        t, y, truth, ols, gls = points
        top, bottom = axes[:, col]
        top.set_title(
            f"{ms} ms   ·   {len(t)} Messpunkte", color=INK, weight="bold", pad=10
        )
        observed = top.scatter(t, y, s=7, color=MEASURED, label="H1 mit Injektion")
        (first,) = top.plot(t, ols, color=OLS, lw=1.6, label="OLS ohne Gewichtung")
        (second,) = bottom.plot(t, gls, color=GLS, lw=2, label="GLS mit E64")
        (actual,) = bottom.plot(
            t, truth, color=INK, lw=1.35, ls="--", label="Injektion"
        )
        for ax in (top, bottom):
            ax.spines[["top", "right"]].set_visible(False)
            ax.spines[["left", "bottom"]].set_color("#bac8d1")
            ax.grid(axis="y", color="#dce4ea", lw=0.6)
            ax.set_axisbelow(True)
            ax.tick_params(length=0, pad=6, labelsize=9, colors=INK)
            ax.margins(x=0.025, y=0.1)
            if not col:
                ax.set_ylabel("Strain [10⁻²⁰]", color=INK)
            ax.yaxis.set_major_formatter(
                FuncFormatter(lambda v, _: f"{v:g}".replace(".", ","))
            )
        bottom.set_xticks(np.linspace(0, ms / 1000, 6))
        bottom.xaxis.set_major_formatter(
            FuncFormatter(lambda v, _: f"{v:.3f}".replace(".", ","))
        )
        bottom.set_xlabel("Zeit t seit Beginn [s]", color=INK, labelpad=6)
        line = 0.103 - 0.034 * col
        text(0.055, line, f"{ms} ms", color=INK)
        for x, a in zip((0.21, 0.47, 0.73), amplitudes, strict=True):
            text(x, line, repr(a), family="monospace", color=INK)
        for j, (time, measured, injected, o, e) in enumerate(zip(*points, strict=True)):
            rows.append(
                {
                    "development_gps": gps,
                    "frequency_hz": f,
                    "decay_time_s": tau,
                    "phase_rad": 0,
                    "window_ms": ms,
                    "sample_index": j,
                    "time_s": float(time),
                    "unit": "1e-20 strain",
                    "observed": float(measured),
                    "truth": float(injected),
                    "ols": float(o),
                    "gls": float(e),
                    "amplitude_true": amplitudes[0],
                    "amplitude_ols": amplitudes[1],
                    "amplitude_gls": amplitudes[2],
                    "formula": formula,
                }
            )
    fig.legend(
        handles=[observed, first, actual, second],
        loc="center",
        bbox_to_anchor=(0.5, 0.235),
        ncol=4,
        frameon=False,
        labelcolor=INK,
    )
    text(
        0.055,
        0.023,
        "A und s(t) in Einheiten von 10⁻²⁰ Strain, t in Sekunden. Die Linien verbinden nur die Werte an den Messzeiten.",
        size=9,
        color=INK,
    )
    pdf.savefig(fig)
    fig.clear()


def plot_files(raw: bytes, data: dict) -> dict[str, bytes]:
    """Generate a deterministic two-page PDF and its complete sample table."""
    report = sources.read_json(raw)
    if (
        report["format"] != "ringdown-sr-hanford-case-001-preflight"
        or report["development_gps"] != START + 264
        or report["searches_performed"] != 0
    ):
        raise ValueError("Expected the H1 technical development preflight.")
    stream, rows = io.BytesIO(), []
    defaults = {k: v for k, v in mpl.rcParamsDefault.items() if k != "backend"}
    defaults["path.simplify"] = False
    with (
        mpl.rc_context(defaults),
        PdfPages(stream, metadata={"CreationDate": None}) as pdf,
    ):
        for f, tau in SIGNALS.items():
            _page(pdf, rows, data, report, f, tau)
    return {
        "development.pdf": stream.getvalue(),
        "development.csv": graphics._csv(rows),
    }
