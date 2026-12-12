"""Compare two H1 residual covariance estimates for a single fixed predictor."""

import argparse
import hashlib
import json
import math
import time
from pathlib import Path

import numpy as np
from hanford_preprocessing import (
    BLOCK,
    FS,
    LONG,
    PRE,
    ROLES,
    SHORT,
    SOURCE,
    fit,
    prediction_matrix,
    read_strain,
    summarize,
    transform,
    windows,
    write_table,
)

from ringdown_sr.pilot import _provenance

TRAIN_ROWS = 974
GUARD = math.ceil(8 * FS / BLOCK)
DIRECTIONS = ("constant", "f200", "f250")


def folds():
    """Yield the held-out interval and the mask for fitting its predictor."""
    rows = np.arange(TRAIN_ROWS)
    for group in np.array_split(rows, 8):
        start, stop = int(group[0]), int(group[-1]) + 1
        yield start, stop, (rows < start - GUARD) | (rows >= stop + GUARD)


def cross_fit(train, validation):
    """Predict each training block once with a model fitted outside its guards."""
    residuals = np.empty((TRAIN_ROWS, LONG))
    records, matrices = [], {}
    for i, (start, stop, keep) in enumerate(folds()):
        joint, grid = fit(train[keep], validation)
        forecast = prediction_matrix(joint)
        residuals[start:stop] = transform(train[start:stop], forecast)
        records.append(dict(start=start, stop=stop, fit_count=int(keep.sum()), **grid))
        matrices[f"fold_joint_{i}"] = joint
        matrices[f"fold_forecast_{i}"] = forecast
    return residuals, records, matrices


def warnings(summary):
    """Report all violations of the fixed calibration limits from 001."""
    flags = [] if 0.75 <= summary["q_per_sample"] <= 1.25 else ["q_per_sample"]
    for name in DIRECTIONS:
        if abs(summary[name]["z_mean"]) > 0.3:
            flags.append(name + ".z_mean")
        if not 0.6 <= summary[name]["z2_mean"] <= 1.4:
            flags.append(name + ".z2_mean")
    return flags


def diagnose(blocks):
    train, validation = blocks["train"], blocks["validation"]
    joint, grid = fit(train, validation)
    forecast = prediction_matrix(joint)
    residuals, records, matrices = cross_fit(train, validation)
    matrices.update(joint=joint, forecast=forecast, residuals=residuals)
    report = {"joint": grid, "folds": records, "cases": {}}
    # Only the training residuals for covariance estimation differ between arms.
    valid = transform(validation, forecast)
    control = transform(blocks["control"], forecast)
    start, _, stride = ROLES["control"]
    rows = []
    for arm, training in (
        ("linear", transform(train, forecast)),
        ("blocked", residuals),
    ):
        for n in (SHORT, LONG):
            key = f"{arm}_{n}"
            covariance, grid = fit(training[:, :n], valid[:, :n])
            matrices[key] = covariance
            summary, points = summarize(control[:, :n], covariance)
            report["cases"][key] = {**grid, **summary, "warnings": warnings(summary)}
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


def plot(path, cases):
    from matplotlib.figure import Figure
    from matplotlib.lines import Line2D

    fig = Figure(figsize=(10.5, 6.4))
    fig.subplots_adjust(left=0.15, right=0.96, top=0.74, bottom=0.23, wspace=0.23)
    fig.text(
        0.055,
        0.92,
        "Wie gut passt die Gewichtung zum Restrauschen?",
        size=18,
        weight="bold",
    )
    fig.text(
        0.055,
        0.857,
        "H1 O3b   /   128 gemeinsame Kontrollzeiten   /   lineare Vorhersage aus 64 Vorwerten",
        size=11,
    )
    styles = [
        ("linear", "bisherige Schätzung", "#ae4a18", "o"),
        ("blocked", "ausgelassene Blöcke", "#075c80", "D"),
    ]
    labels = ["Q/N", "z² konstant", "z²  200 Hz", "z²  250 Hz"]
    right = max(
        1.6,
        max(
            max(case["q_per_sample"], *(case[d]["z2_mean"] for d in DIRECTIONS))
            for case in cases.values()
        )
        + 0.2,
    )
    for j, (ax, n) in enumerate(zip(fig.subplots(1, 2), (SHORT, LONG), strict=True)):
        ax.set_title(f"{25 if n == SHORT else 50} ms   ·   {n} Messpunkte", pad=10)
        for i in range(4):
            lo, hi = (0.75, 1.25) if i == 0 else (0.60, 1.40)
            ax.fill_betweenx([i - 0.42, i + 0.42], lo, hi, color="#e1efe9")
        ax.axvline(1, color="#649481", lw=1, ls="--")
        for offset, (arm, _, color, marker) in zip((-0.15, 0.15), styles, strict=True):
            case = cases[f"{arm}_{n}"]
            values = [case["q_per_sample"], *(case[d]["z2_mean"] for d in DIRECTIONS)]
            for i, value in enumerate(values):
                ax.plot(value, i + offset, marker, color=color, markersize=7)
                ax.annotate(
                    f"{value:.3f}".replace(".", ","),
                    (value, i + offset),
                    xytext=(9, 0),
                    textcoords="offset points",
                    va="center",
                    color=color,
                    size=10,
                    weight="bold",
                )
        ax.set(
            xlim=(0, right + 0.24),
            ylim=(3.55, -0.55),
            xlabel="Mittelwert (dimensionslos)",
        )
        ax.set_yticks(range(4), labels if not j else [])
        ax.tick_params(length=0, pad=6)
        ax.spines[:].set_visible(False)
        ax.grid(axis="x", alpha=0.13)
    handles = [
        Line2D([], [], ls="", marker=marker, color=color, label=label)
        for _, label, color, marker in styles
    ]
    fig.legend(
        handles=handles,
        loc="lower center",
        bbox_to_anchor=(0.5, 0.078),
        frameon=False,
        ncol=2,
    )
    fig.text(
        0.055,
        0.042,
        "Grün zeigt die Orientierungsbereiche für Q/N und z².   Q = rᵀ C⁻¹ r    ·    z = uᵀ C⁻¹ r / √(uᵀ C⁻¹ u)",
        size=10,
    )
    fig.savefig(path, metadata={"CreationDate": None})


def run(output, archive):
    started, cpu = time.perf_counter(), time.process_time()
    output.mkdir(parents=True, exist_ok=False)
    report, matrices, rows = diagnose(windows(read_strain(archive)))
    (output / "summary.json").write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n"
    )
    write_table(output / "controls.csv", rows)
    np.savez(output / "matrices.npz", **matrices)
    plot(output / "diagnostic.pdf", report["cases"])
    receipt = {
        "input_sha256": SOURCE,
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
    parser.add_argument("--archive", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    run(args.output, args.archive)
