"""Cross-check H1 Manjaro 001 metrics from plot CSVs, raw strain and archived E64 arrays.

No worker replay or selection. Direct LU differences are reported separately
from scalar arithmetic checks and never change the recorded comparisons.
"""

import argparse
import csv
import hashlib
import io
import json
import math
from collections import Counter
from pathlib import Path

import numpy as np
from check_hanford_case import development
from check_hanford_technical import _dot
from hanford_preprocessing import read_strain
from verify_window_metrics import Comparisons, curve, read, statistics_for

CHECKSUMS = "e50ea177d1e5b87942d31ef32e5cbfbe1a0b5851107d5ab59a2f0d842f731fa2"
RESULTS = "4bbdf69f04e121df9f5013e043725579b7f3a79da7d7be87241e55362a351238"
OFFSETS = (1248, 1427, 2045, 2804, 2276, 1094, 2536)
SIGNALS = {200: 0.004, 250: 0.006}


def require(ok, label):
    if not ok:
        raise ValueError(f"H1 metric mismatch: {label}")


def axes(n):
    """Regenerate each of the pinned grids with a single PCG64 vector draw."""

    def sample(seed, end):
        u = np.random.PCG64(seed)
        return (np.arange(1024) + np.random.Generator(u).random(1024)) / 1024 * end

    grids = {
        "training": np.arange(n) / 4096,
        "main": sample(2026112702, 0.025),
        "support": sample(2026112703, 102 / 4096),
        "endpoints": [0.0, 0.025],
    }
    if n == 205:
        grids.update(extra=0.025 + sample(2026112707, 0.025), end_50=[0.05])
    return grids


def check_csv(record, rows, observed, truth, compare):
    """Check all plotted values, including the missing prediction and its reference."""
    f, n, a = record["frequency_hz"], record["n"], record["amplitude"]
    times = axes(n)
    samples = {key: [] for key in times}
    for row in rows:
        samples[row["grid"]].append(row)
    for name, grid in times.items():
        for i, (t, row) in enumerate(zip(grid, samples[name], strict=True)):
            require(
                int(row["index_zero_based"]) == i
                and float(row["time_s"]) == t
                and row["case_id"] == record["case_id"]
                and int(row["gps_second"]) == record["gps_second"]
                and int(row["sample_in_second"]) == record["sample_in_second"]
                and row["fit"] == record["reference_method"]
                and row["unit"] == "1e-20 strain",
                name,
            )
            h = math.exp(-t / SIGNALS[f]) * math.cos(math.tau * f * t)
            compare("injection", h * a, float(row["truth"]))
            compare(
                "reference", h * record["reference_amplitude"], float(row["reference"])
            )
            if name == "training":
                require(
                    float(row["observed"]) == observed[i]
                    and float(row["truth"]) == truth[i],
                    name,
                )
            else:
                require(not row["observed"], name)

    # The window checker assumes unit amplitude. Scale its raw RMS and peak,
    # leaving both L2 norms in the same units for the dimensionless ratio.
    def normalized(label, actual, saved):
        if label.endswith("_over_amplitude") and actual is not None:
            actual /= a
        compare(label, actual, saved)

    grids = {**samples, "training": samples["training"][:103]}
    if n == 205:
        grids.update(
            full=samples["main"] + samples["extra"],
            extra_training=samples["training"][103:],
        )
    for name, saved in record["errors"].items():
        curve(grids[name], saved, name, normalized)
    for row in samples["endpoints"] + samples.get("end_50", []):
        ms = str(round(float(row["time_s"]) * 1000))
        curve([row], record["edges_ms"][ms], "edge", normalized)
    if record["candidate"] is not None:
        predictions = [float(row["prediction"]) for row in samples["training"]]
        require(predictions == record["candidate"]["prediction"], "training vector")
    return sum(map(len, samples.values()))


def direct(h, y, signal, covariance, weighted, prediction):
    """Use LU solves and scalar products, including the embedded information ratio."""

    def energy(x):
        return _dot(x, np.linalg.solve(covariance, x))

    precision_h = np.linalg.solve(covariance, h)
    direction = precision_h if weighted else h
    result = {"reference_amplitude": _dot(direction, y) / _dot(direction, h)}
    if len(h) == 205:
        prefix = np.linalg.solve(covariance[:103, :103], h[:103])
        result["extra_information_fraction"] = 1 - _dot(prefix, h[:103]) / _dot(
            precision_h, h
        )
    elif len(h) == 103:
        result["amplitude"] = 10 / math.sqrt(_dot(precision_h, h))
    if prediction is not None:
        error, residual = prediction - signal, y - prediction

        result["weighted_relative_l2"] = math.sqrt(energy(error) / energy(signal))
        result["loss"] = (
            energy(residual) if weighted else _dot(residual, residual)
        ) / len(h)
    return result


def compare_pairs(left, right, saved, compare):
    """Recombine checked endpoints at their recorded precision before subtraction."""
    counts = {
        "both_available": 0,
        "both_unavailable": 0,
        "only_left_available": 0,
        "only_right_available": 0,
    }
    values = []
    for b, (x, y, row) in enumerate(zip(left, right, saved["values"], strict=True), 1):
        require((b, x, y) == (row["block"], row["left"], row["right"]), "pair identity")
        delta = None
        if x is not None and y is not None:
            counts["both_available"] += 1
            delta = x - y
            values.append(delta)
        elif x is None and y is None:
            counts["both_unavailable"] += 1
        else:
            counts["only_left_available" if y is None else "only_right_available"] += 1
        require(
            row["value"] == delta and (row["reason"] is None) == (delta is not None),
            "pair delta",
        )
    require(
        counts == saved["pair_availability"]
        and saved["conditional_on_available_pairs"] == (len(values) != 7)
        and sum(v < 0 for v in values) == saved["negative"]
        and sum(v > 0 for v in values) == saved["positive"]
        and values.count(0) == saved["equal"],
        "pair availability or signs",
    )
    return statistics_for(values, saved, "contrast", compare)


def contrasts(group, summary, compare):
    def series(arm, n):
        return [group[b, n, arm] for b in range(1, 8)]

    pairs = {}
    for n, ms in [(103, 25), (205, 50)]:
        for arm, other in [("E64", "O"), ("O", "OLS"), ("E64", "GLS")]:
            pairs[f"{arm}_minus_{other}_{ms}"] = series(arm, n), series(other, n)
    for arm in ("O", "E64"):
        pairs[f"{arm}_50_minus_25"] = series(arm, 205), series(arm, 103)
    require(pairs.keys() == summary.keys(), "contrast inventory")
    for key, (x, y) in pairs.items():
        stats = compare_pairs(x, y, summary[key], compare)
        print(
            key,
            "n, negative, mean, median",
            summary[key]["available"],
            summary[key]["negative"],
            stats["mean"],
            stats["median"],
        )


def verify(final, measurements, previous):
    final = final.resolve(strict=True)
    hashes = json.loads(read(final / "checksums.json", CHECKSUMS))
    report = json.loads(read(final / "results.json", RESULTS))
    strain, data = read_strain(measurements), development(previous)
    compare = Comparisons()
    differences, counts = Counter(), Counter()
    groups = {f: {} for f in SIGNALS}
    points = 0
    for row in report["records"]:
        cid = row["case_id"]
        b, f, n, arm = (row[k] for k in ("block", "frequency_hz", "n", "arm"))
        ref = {"O": "OLS", "E64": "GLS"}[arm]
        require(
            cid == f"h1-{b:02d}-f{f}-n{n}-{arm}"
            and row["gps_second"] == 1260703637 + b
            and row["sample_in_second"] == OFFSETS[b - 1]
            and row["reference_method"] == ref
            and row["decay_time_s"] == SIGNALS[f]
            and (b, n, arm) not in groups[f],
            cid,
        )
        start = (271 + b) * 4096 + OFFSETS[b - 1]
        signal = data[f"truth_{f}"][:n]
        matrix = data[f"covariance_{n}"]
        y = 1e20 * strain[start : start + n] + signal
        for array, key in [
            (y, "observation"),
            (y[:103], "prefix"),
            (matrix, "covariance"),
        ]:
            require(
                hashlib.sha256(array.tobytes()).hexdigest() == row[key + "_sha256"], cid
            )
        require(signal[0] == row["amplitude"], cid)
        path = f"plots/{cid}/curve.csv"
        raw = read(final / path, hashes[path])
        points += check_csv(
            row, csv.DictReader(io.StringIO(raw.decode())), y, signal, compare
        )
        a = row["reference_amplitude"]
        compare(
            "reference L2", abs(a - signal[0]) / signal[0], row["reference_relative_l2"]
        )
        c = row["candidate"]
        pred = None if c is None else np.array(c["prediction"])
        if pred is not None:
            e = (pred - signal)[:103]
            compare(
                "constant fraction",
                math.fsum(e) ** 2 / (103 * _dot(e, e)),
                row["constant_error_fraction"],
            )
            require(np.array_equal(y - pred, c["residual"]), cid)
        t = np.arange(n) / 4096
        h = np.array(
            [math.exp(-x / SIGNALS[f]) * math.cos(math.tau * f * x) for x in t]
        )
        result = direct(h, y, signal, matrix, arm == "E64", pred)
        for k, value in result.items():
            saved = c[k] if k == "loss" else row[k]
            diff = abs(value - saved)
            require(math.isfinite(diff), k)
            differences[k] = max(differences[k], diff)
            counts[k] += 1
        groups[f][b, n, arm] = row["errors"]["main"]["relative_l2"]
        groups[f][b, n, ref] = row["reference_relative_l2"]
    for f, group in groups.items():
        print(f, "Hz")
        contrasts(group, report["summary"]["signals"][str(f)]["contrasts"], compare)
    print("CSV rows", points)
    compare.report()
    print("LU diagnostics, counts and maximum absolute differences (no selection)")
    for k in counts:
        print(k, counts[k], differences[k])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("final", type=Path)
    parser.add_argument("--measurements", type=Path, required=True)
    parser.add_argument("--development", type=Path, required=True)
    args = parser.parse_args()
    verify(args.final, args.measurements, args.development)
