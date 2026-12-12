"""Paired H1 noise diagnostics. No injections, searches or method selection."""

import argparse
import csv
import hashlib
import io
import json
import time
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from scipy.linalg import solve

from ringdown_sr.covariance_estimation import estimate_covariance
from ringdown_sr.losses import CovarianceLoss
from ringdown_sr.pilot import _provenance
from ringdown_sr.signals import ringdown_signal, sample_times

SOURCE = "886a6ebe7f7b57df31145c43d8775ab7e03c8288733e20ab8b0433967e91b373"
FS, PRE, SHORT, LONG = 4096, 64, 103, 205
BLOCK = PRE + LONG
ROLES = {
    "train": (32, 96, BLOCK),
    "validation": (104, 136, 1024),
    "control": (224, 256, 1024),
}
ALPHAS = (
    0,
    1e-8,
    3e-8,
    1e-7,
    3e-7,
    1e-6,
    3e-6,
    1e-5,
    3e-5,
    1e-4,
    3e-4,
    0.001,
    0.01,
    0.05,
    0.1,
    0.2,
    0.5,
    1,
)


def read_strain(path):
    """Only accept the December channel from the mask-checked, pinned ZIP."""
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SOURCE:
        raise ValueError("Unexpected H1 archive SHA-256")
    with ZipFile(io.BytesIO(raw)) as archive:
        # Bit order is fixed by the pinned manifest. CBC_CAT3 is not required.
        for name, mask in (("dq", 0b1110111), ("inj", 0b11111)):
            data = archive.read(f"1260703366/{name}.npy")
            flags = np.load(io.BytesIO(data), allow_pickle=False)
            for start, stop, _ in ROLES.values():
                if flags.shape != (295,) or not np.all(
                    (flags[start:stop] & mask) == mask
                ):
                    raise ValueError(f"Missing H1 {name} clearance")
        data = archive.read("1260703366/strain.npy")
        strain = np.load(io.BytesIO(data), allow_pickle=False)
    if strain.shape != (295 * FS,) or strain.dtype != np.float64:
        raise ValueError("Unexpected H1 sampling or dtype")
    return strain


def windows(strain):
    """Select complete pre-onset and target blocks strictly inside each role."""
    if strain.shape != (295 * FS,):
        raise ValueError("Wrong length for the December H1 excerpt")
    result = {}
    for name, (start, stop, step) in ROLES.items():
        segment = strain[start * FS : stop * FS]
        blocks = np.lib.stride_tricks.sliding_window_view(segment, BLOCK)[::step] * 1e20
        if not np.isfinite(blocks).all():
            raise ValueError(f"Nonfinite {name} data")
        result[name] = blocks
    return result


def prediction_matrix(covariance):
    """Solve the joint linear prediction problem once for both lengths."""
    return solve(covariance[:PRE, :PRE], covariance[:PRE, PRE:], assume_a="pos").T


def transform(blocks, predictor):
    """Subtract a baseline using only the preceding samples, never the target."""
    p, x = blocks[:, :PRE], blocks[:, PRE:]
    if predictor is None:
        return x
    if isinstance(predictor, str):
        if predictor != "mean":
            raise ValueError("Unknown transformation")
        return x - p.mean(axis=1, keepdims=True)
    return x - p @ predictor.T


def tone_gain(frequency_hz, n):
    """RMS ratio for a continuous tone, averaging power over uniform phase."""
    oscillation = np.exp(2j * np.pi * frequency_hz * np.arange(-PRE, n) / FS)
    return np.sqrt(np.mean(np.abs(oscillation[PRE:] - oscillation[:PRE].mean()) ** 2))


def fit(train, validation):
    estimate = estimate_covariance(
        train,
        validation,
        alpha_candidates=ALPHAS,
        kappa_max=1e8,
        mean_mode="known_zero",
    )
    grid = [
        {
            "alpha": c.alpha,
            "score": c.score,
            "condition": c.condition_number,
            "rejection": c.reason,
        }
        for c in estimate.candidates
    ]
    return estimate.covariance, {"alpha": estimate.alpha_selected, "grid": grid}


def rms(values):
    return float(np.sqrt(np.mean(np.square(values))))


def summarize(control, covariance):
    """Return descriptive controls and all paired values in 10^-20 strain units."""
    n = control.shape[1]
    loss = CovarianceLoss(covariance)
    white = np.stack([loss.whiten(row) for row in control])
    means = control.mean(axis=1)
    points = {
        "mean": means,
        "rms": np.sqrt(np.mean(control**2, axis=1)),
        "centered_rms": np.sqrt(np.mean((control - means[:, None]) ** 2, axis=1)),
        "q_per_sample": np.mean(white**2, axis=1),
    }
    summary = {
        "mean_rms": rms(means),
        "total_rms": rms(control),
        "centered_rms": rms(points["centered_rms"]),
        "q_per_sample": float(np.mean(points["q_per_sample"])),
    }
    directions = {"constant": np.ones(n)}
    for f, tau in ((200, 0.004), (250, 0.006)):
        directions[f"f{f}"] = ringdown_signal(
            sample_times(n, FS), amplitude=1, frequency_hz=f, decay_time_s=tau
        )
    for name, u in directions.items():
        v = loss.whiten(u)
        info = float(v @ v)
        z = (white @ v) / np.sqrt(info)
        points[f"z_{name}"] = z
        summary[name] = {
            "information": info,
            "z_mean": float(z.mean()),
            "z2_mean": float(np.mean(z**2)),
            "amplitude_rms": rms(z) / np.sqrt(info),
        }
        if n == LONG:
            # The first rows of a lower Cholesky solve use only the principal block.
            summary[name]["extra_fraction"] = float(v[SHORT:] @ v[SHORT:]) / info
    return summary, points


def diagnose(blocks):
    joint, grid = fit(blocks["train"], blocks["validation"])
    forecast = prediction_matrix(joint)
    report = {"joint": grid, "cases": {}}
    matrices = {"joint": joint, "forecast": forecast}
    rows = []
    for arm, predictor in (("raw", None), ("mean", "mean"), ("linear", forecast)):
        y = {role: transform(data, predictor) for role, data in blocks.items()}
        for n in (SHORT, LONG):
            key = f"{arm}_{n}"
            covariance, grid = fit(y["train"][:, :n], y["validation"][:, :n])
            matrices[key] = covariance
            summary, points = summarize(y["control"][:, :n], covariance)
            report["cases"][key] = {**grid, **summary}
            start, _, stride = ROLES["control"]
            for i, values in enumerate(zip(*points.values(), strict=True)):
                rows.append(
                    dict(
                        arm=arm,
                        n=n,
                        index=i,
                        start_sample=start * FS + stride * i + PRE,
                        **dict(zip(points, values, strict=True)),
                    )
                )
    return report, matrices, rows


def write_table(path, rows):
    with path.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def plot(path, tones, rows):
    from matplotlib.backends.backend_pdf import PdfPages
    from matplotlib.figure import Figure

    colors = ("#005E73", "#B74917", "#60429C")
    with PdfPages(path, metadata={"CreationDate": None}) as pdf:
        fig = Figure(figsize=(9, 5))
        fig.subplots_adjust(left=0.1, right=0.96, top=0.8, bottom=0.24)
        ax = fig.subplots()
        fig.text(
            0.1,
            0.9,
            "Was bewirkt der Abzug des Vorwertmittels?",
            size=17,
            weight="bold",
        )
        fig.text(
            0.1,
            0.84,
            "Rechenbeispiel  ·  kontinuierlicher Sinus  ·  4096 Hz  ·  64 Vorwerte  ·  gleichverteilte Phase",
        )
        ax.axhline(1, color="0.4", linestyle="--", label="unverändert")
        for n, label, color in zip(
            (SHORT, LONG), ("25 ms", "50 ms"), colors[:2], strict=True
        ):
            ax.plot(
                [row["hz"] for row in tones],
                [row[f"gain_{n}"] for row in tones],
                color=color,
                label=label,
            )
        ax.set(
            xlabel="Frequenz [Hz]",
            ylabel="RMS nach Abzug / Roh-RMS",
            xlim=(0, 20),
            ylim=(0, None),
        )
        ax.legend(loc="lower right")
        ax.grid(alpha=0.2)
        fig.text(
            0.1,
            0.08,
            "xⱼ = cos(2π f j / 4096 + φ)    ·    yⱼ = xⱼ − Mittel(x₋₆₄, …, x₋₁)    ·    j = 0, …, N−1",
        )
        fig.text(
            0.1,
            0.035,
            "Über die Phase gemittelte Leistung vor dem Wurzelziehen. Kein gemessenes H1-Spektrum.",
            size=9,
        )
        pdf.savefig(fig)
        if not rows:
            return

        fig = Figure(figsize=(11, 8))
        axes = fig.subplots(3, 2, sharex=True, sharey="row")
        fig.subplots_adjust(
            left=0.11, right=0.97, top=0.82, bottom=0.12, hspace=0.25, wspace=0.1
        )
        fig.text(
            0.11,
            0.926,
            "H1 O3b   /   Rauschen in den 128 Kontrollfenstern",
            size=17,
            weight="bold",
        )
        fig.text(
            0.11,
            0.886,
            "Je 64 Vorwerte und identischer Start für beide Längen  ·  alle Werte in 10⁻²⁰ Strain",
        )
        for column, n in enumerate((SHORT, LONG)):
            axes[0, column].set_title(
                f"{25 if n == SHORT else 50} ms   ·   {n} Messpunkte"
            )
            for i, (metric, title) in enumerate(
                (
                    ("mean", "Fenstermittel"),
                    ("centered_rms", "Zentrierter RMS"),
                    ("rms", "Gesamt-RMS"),
                )
            ):
                ax = axes[i, column]
                for arm, label, color, marker in zip(
                    ("raw", "mean", "linear"),
                    ("Rohdaten", "Vorwertmittel", "Lineare Vorhersage"),
                    colors,
                    ("o", "x", "+"),
                    strict=True,
                ):
                    samples = [r for r in rows if r["arm"] == arm and r["n"] == n]
                    ax.scatter(
                        [r["index"] for r in samples],
                        [r[metric] for r in samples],
                        s=16,
                        color=color,
                        label=label,
                        marker=marker,
                        linewidths=0.9,
                    )
                ax.grid(alpha=0.18)
                if column == 0:
                    ax.set_ylabel(title)
                if i == 2:
                    ax.set_xlabel("Nummer des Kontrollfensters")
        fig.legend(
            *axes[0, 0].get_legend_handles_labels(),
            loc="lower center",
            ncol=3,
            frameon=False,
        )
        pdf.savefig(fig)


def run(output, archive):
    started, cpu = time.perf_counter(), time.process_time()
    output.mkdir(parents=True, exist_ok=False)
    tones = [
        {"hz": f, "gain_103": tone_gain(f, SHORT), "gain_205": tone_gain(f, LONG)}
        for f in np.linspace(0, 20, 401)
    ]
    write_table(output / "tones.csv", tones)
    rows = []
    if archive is not None:
        report, matrices, rows = diagnose(windows(read_strain(archive)))
        (output / "summary.json").write_text(
            json.dumps(report, indent=2, allow_nan=False) + "\n"
        )
        write_table(output / "controls.csv", rows)
        np.savez(output / "matrices.npz", **matrices)
    plot(output / "diagnostic.pdf", tones, rows)
    receipt = {
        "input_sha256": SOURCE if archive else None,
        "driver_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "provenance": _provenance(),
        "wall_s": time.perf_counter() - started,
        "cpu_s": time.process_time() - cpu,
    }
    (output / "run.json").write_text(
        json.dumps(receipt, indent=2, allow_nan=False) + "\n"
    )
    checks = [
        f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n"
        for p in sorted(output.iterdir())
    ]
    (output / "SHA256SUMS").write_text("".join(checks))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument(
        "--archive", type=Path, help="Omit for analytic tone controls only"
    )
    args = parser.parse_args()
    run(args.output, args.archive)
