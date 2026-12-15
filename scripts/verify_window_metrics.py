"""Verify the synthetic window comparison independently from Manjaro 001 plot CSVs.

The plots supply predictions. The per-package records supply costs and statuses.
This checks the reported metrics, without rerunning workers or selecting formulas.
The CSV residual is prediction minus truth, whereas the native training residual
is observation minus prediction. Both injected amplitudes are one.
"""

import argparse
import csv
import hashlib
import io
import json
import math
import statistics
import struct
from collections import Counter, defaultdict
from pathlib import Path

CHECKSUMS = "2e87cc8124ed4085c2e012f8f4d591b47f1b2706673ff24f8206274fe79c883f"
RESULTS = "009c98c8984105e5810544b38ed8d26b8c85ef5d8228071b1f9d4ec151456f41"
GRIDS = ("main", "training", "support", "endpoints")
COSTS = ("worker_wall_seconds", "fit_wall_seconds", "callback_calls_during_fit")
SIGNALS = {"signal_200_4ms": (200, 0.004), "signal_250_6ms": (250, 0.006)}
WIDTH = "reference_width_exceeds_bound"


def require(condition, label):
    if not condition:
        raise ValueError(f"Window metrics mismatch: {label}")


def read(path, expected):
    require(path.is_file() and path.resolve() == path, path)
    raw = path.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == expected, path)
    return raw


class Comparisons:
    """Track roundoff from independent reductions, elementary functions and quantiles."""

    def __init__(self):
        self.counts = Counter()
        self.absolute = Counter()
        self.scaled = Counter()

    def __call__(self, label, actual, saved):
        if actual is None or saved is None:
            require(actual is saved, label)
            return
        scale = max(1, abs(actual), abs(saved))
        error = abs(actual - saved)
        require(math.isfinite(error) and error <= 256 * math.ulp(1.0) * scale, label)
        self.counts[label] += 1
        self.absolute[label] = max(self.absolute[label], error)
        self.scaled[label] = max(self.scaled[label], error / scale)

    def report(self):
        print("checks, maximum absolute and scaled absolute differences")
        for key in sorted(self.counts):
            print(key, self.counts[key], self.absolute[key], self.scaled[key])


def reference(rows, saved):
    for key in ("time_s", "truth"):
        raw = struct.pack(f"<{len(rows)}d", *(float(r[key]) for r in rows))
        sha = hashlib.sha256(raw).hexdigest()
        require(
            saved[key] == {"dtype": "<f8", "shape": [len(rows)], "sha256": sha}, key
        )


def grids(rows, signal, length, compare):
    samples = defaultdict(list)
    freq, tau = SIGNALS[signal]
    for row in rows:
        key = row["grid"]
        index = len(samples[key])
        require(int(row["index_zero_based"]) == index, key)
        t = float(row["time_s"])
        if key == "training":
            require(t == index / 4096 and math.isfinite(float(row["observed"])), key)
        else:
            require(not row["observed"], key)
        compare(
            "analytic truth",
            math.exp(-t / tau) * math.cos(math.tau * freq * t),
            float(row["truth"]),
        )
        samples[key].append(row)
    expected = {"training": length, "main": 1024, "support": 1024, "endpoints": 2}
    if length == 205:
        expected.update(extra=1024, end_50=1)
    require({k: len(v) for k, v in samples.items()} == expected, "plot grids")
    return samples


def curve(rows, saved, label, compare, *alert):
    """Use a Euclidean norm for L2, and a separate accurate sum of squares for RMS."""
    errors = {
        "relative_l2": None,
        "rms_over_amplitude": None,
        "max_over_amplitude": None,
    }
    if rows[0]["prediction"]:
        y = [float(r["truth"]) for r in rows]
        residuals = [float(r["prediction"]) - v for r, v in zip(rows, y, strict=True)]
        for row, e in zip(rows, residuals, strict=True):
            require(math.isfinite(e) and e == float(row["residual"]), "plot residual")
            require(not row["reason"], label)
        peak = max(map(abs, residuals))
        errors.update(
            relative_l2=math.hypot(*residuals) / math.hypot(*y),
            rms_over_amplitude=math.sqrt(
                math.fsum(e * e for e in residuals) / len(rows)
            ),
            max_over_amplitude=peak,
        )
        if alert and peak > 1:
            point = max(rows, key=lambda r: abs(float(r["residual"])))
            print(*alert, peak, "at t [s]", point["time_s"])
        require(saved["status"] == "available" and saved["reason"] is None, label)
    else:
        for row in rows:
            require(
                row["prediction"] == row["residual"] == "" and row["reason"] == WIDTH,
                label,
            )
        require(saved["status"] == "not_available" and saved["reason"] == WIDTH, label)
    for k in errors.keys() & saved.keys():
        compare(label + " " + k, errors[k], saved[k])
    return errors


def extended(case, arm, samples, compare):
    full = samples["main"] + samples["extra"]
    reference(full, arm["full_reference"])
    out = {}
    for key, rows in (
        ("full", full),
        ("extra", samples["extra"]),
        ("extra_training", samples["training"][103:]),
    ):
        alert = ("Late error above A", case) if key == "extra" else ()
        out[key] = curve(rows, arm["errors"][key], "late", compare, *alert)
    for ms, row in zip(
        ("0", "25", "50"), samples["endpoints"] + samples["end_50"], strict=True
    ):
        edge = arm["edges_ms"][ms]
        prediction = float(row["prediction"]) if row["prediction"] else None
        require(
            float(row["time_s"]) == edge["time_s"] == int(ms) / 1000
            and float(row["truth"]) == edge["truth"]
            and prediction == edge["prediction"],
            f"{case} edge {ms}",
        )
        curve([row], edge, "edge", compare)
    return out


def block(record, plotted, csv_rows, counts, failures, compare):
    cid = record["case_id"]
    require(
        all(record[k] == plotted[k] for k in ("case_id", "signal", "noise"))
        and int(cid.split("-")[-1]) == int(plotted["block"]),
        cid,
    )
    data, original = {}, {}
    for side, n, ms in (("short", 103, 25), ("long", 205, 50)):
        arm = record[side]
        samples = grids(
            csv_rows(f"plots/{cid}/{ms}ms.csv"), record["signal"], n, compare
        )
        counts[side] += sum(map(len, samples.values()))
        candidate = arm["candidate"]
        if candidate is None:
            members = record["package"]["reference_width_members"]
            failures[cid] = (side, arm["reason"], members if side == "long" else None)
        else:
            training = samples["training"]
            predicted = [float(x["prediction"]) for x in training]
            residual = [float(x["observed"]) - float(x["prediction"]) for x in training]
            require(predicted == candidate["prediction"], cid)
            require(residual == candidate["residual"], cid)
        data[side] = {}
        for key in GRIDS:
            rows = samples[key][:103] if key == "training" else samples[key]
            reference(rows, arm["common_references"][key])
            prefix = [(x["time_s"], x["truth"], x["observed"]) for x in rows]
            require(original.setdefault(key, prefix) == prefix, f"{cid} shared {key}")
            alert = ("Absolute error above A", cid, side, key)
            values = curve(rows, arm["errors"][key], "arm", compare, *alert)
            data[side][key] = values["relative_l2"]
            compare("per block " + side, data[side][key], record["deltas"][key][side])
        if side == "long":
            data[side].update(extended(cid, arm, samples, compare))
    for key in GRIDS:
        short, long = data["short"][key], data["long"][key]
        delta = long - short if None not in (short, long) else None
        saved = record["deltas"][key]
        compare("deltas", delta, saved["value"])
        require((saved["reason"] is None) == (delta is not None), cid)
        data[key] = delta
        if key == "main":
            for k, v in (("short", short), ("long", long), ("value", delta)):
                compare("CSV deltas", v, float(plotted[k]) if plotted[k] else None)
            require((saved["reason"] or "") == plotted["reason"], cid)
    data["full_domain"] = record["long"]["proofs"]["full"]["domain"]["status"]
    data["short_cost"] = record["short"]["costs"]
    data["package_cost"] = record["package"]["costs"]
    return data


def critical_value():
    """Compute the 97.5% central t bound using t = sqrt(29) tan(theta)."""

    def integral(theta):
        # Integrate cos(theta)^28 by recurrence from zero.
        value = theta
        for k in range(2, 29, 2):
            value = ((k - 1) * value + math.sin(theta) * math.cos(theta) ** (k - 1)) / k
        return value

    low, high = 0, math.pi / 2
    target = integral(high) * 0.975
    for _ in range(100):
        mid = (low + high) / 2
        if integral(mid) > target:
            high = mid
        else:
            low = mid
    return math.sqrt(29) * math.tan((low + high) / 2)


def statistics_for(values, saved, label, compare):
    stats = {
        "mean": statistics.fmean(values),
        "median": statistics.median(values),
        "sample_sd": statistics.stdev(values),
        "minimum": min(values),
        "maximum": max(values),
    }
    if "range" in saved:
        stats["range"] = max(values) - min(values)
    for k, v in stats.items():
        compare(label + " " + k, v, saved[k])
    require(
        saved["available"] == len(values) == saved["planned"] - saved["unavailable"],
        label,
    )
    return stats


def interval(stats, saved, compare):
    iv = saved["interval"]
    require(
        iv["confidence"] == 0.975
        and iv["family_confidence"] == 0.95
        and iv["degrees_of_freedom"] == 29
        and iv["simultaneous_family_size"] == 2,
        "t interval",
    )
    se = stats["sample_sd"] / math.sqrt(30)
    t = critical_value()
    low, high = stats["mean"] - se * t, stats["mean"] + se * t
    print("t,mcse, CI:", t, se, low, high)
    compare("mcse", se, saved["mcse"])
    for k, v in (("critical_value", t), ("lower", low), ("upper", high)):
        compare("interval " + k, v, iv[k])


def contrast(group, key, saved, primary, compare):
    pairs = {cid: row[key] for cid, row in group.items() if row[key] is not None}
    values = list(pairs.values())
    presence = Counter()
    for (cid, row), entry in zip(group.items(), saved["values"], strict=True):
        require(cid == entry["case_id"], cid)
        sides = [s for s in ("short", "long") if row[s][key] is not None]
        if len(sides) == 1:
            presence[f"only_{sides[0]}_available"] += 1
        else:
            presence["both_available" if sides else "both_unavailable"] += 1
        for k in ("short", "long", "value"):
            compare("group deltas", row[key] if k == "value" else row[k][key], entry[k])
    require(
        presence == Counter(saved["pair_availability"])
        and saved["is_primary"] == primary
        and saved["conditional_on_available_pairs"] == (len(pairs) < len(group)),
        "availability",
    )
    st = statistics_for(values, saved, "group", compare)
    signs = (sum(x < 0 for x in values), sum(x > 0 for x in values), values.count(0))
    require(
        signs == (saved["negative"], saved["positive"], saved["equal"]), "directions"
    )
    columns = ("mean", "median", "sample_sd", "minimum", "maximum")
    extrema = [fn(pairs, key=pairs.get)[-2:] for fn in (min, max)]
    report = [f"{st[k]:+.10g}" for k in columns]
    print(key, len(values), *signs, "mean,med,sd,min,max", *report, *extrema)
    if primary and len(values) == 30:
        interval(st, saved, compare)
    else:
        require(saved["interval"] is saved["mcse"] is None, "unexpected interval")
    if key == "main":
        for side in ("short", "long"):
            available = [
                r[side][key] for r in group.values() if r[side][key] is not None
            ]
            paired = [group[c][side][key] for c in pairs]
            stats = [
                fn(v)
                for v in (available, paired)
                for fn in (statistics.fmean, statistics.median)
            ]
            print(side, "all n/mean/median; paired mean/med:", len(available), *stats)
        ranked = sorted((abs(v), c, v) for c, v in pairs.items())
        print("largest 3 abs deltas", ranked[-3:][::-1])
    else:
        changed = [
            c[-2:] for c, v in pairs.items() if (v < 0) != (group[c]["main"] < 0)
        ]
        print("direction changes", len(changed), changed)


def check_group(signal, noise, group, saved, compare):
    print("\n", signal, noise)
    for key in GRIDS:
        primary = key == "main" and noise == "ar1"
        contrast(group, key, saved["contrasts"][key], primary, compare)
    for key in ("full", "extra", "extra_training"):
        section = saved["long_errors"][key]
        if key == "full":
            section = {"relative_l2": section}
        for metric in ("relative_l2", "rms_over_amplitude", "max_over_amplitude"):
            if metric not in section:
                continue
            stats = section[metric]
            values = []
            for (cid, row), entry in zip(group.items(), stats["values"], strict=True):
                require(cid == entry["case_id"], cid)
                v = row["long"][key][metric]
                compare("late details", v, entry["value"])
                if v is not None:
                    values.append(v)
            actual = statistics_for(values, stats, "long groups", compare)
            print(key, metric, len(values), actual["median"], actual["maximum"])
    for key in COSTS:
        old, new = (
            math.fsum(r[q][key] for r in group.values())
            for q in ("short_cost", "package_cost")
        )
        print(key, old, new, 100 * (new / old - 1))


def costs(report, data, compare):
    attempts = []
    members = Counter()
    timing_keys = ("wall_seconds", "cpu_user_seconds", "cpu_system_seconds")
    for record in report["records"]:
        cid = record["case_id"]
        (attempt,) = report["attempts"][cid]
        timing = attempt["controller_timing"]
        require(
            attempt["number"] == 1
            and attempt["outcome"] == "completed"
            and attempt["reason"] is None
            and not attempt["partial_costs"],
            cid,
        )
        require(
            timing["cpu_measurement_complete"] and timing["status"] == "completed", cid
        )
        package = record["package"]
        require(package["search_calls"] == len(package["member_statuses"]) == 4, cid)
        members.update(package["member_statuses"])
        for k in timing_keys:
            worker_key = "worker_wall_seconds" if k == "wall_seconds" else k
            require(timing[k] >= package["costs"][worker_key], cid)
        attempts.append(timing)
    print("members", members)
    totals = [math.fsum(a[k] for a in attempts) for k in timing_keys]
    print("attempts", len(attempts), *totals)
    for field, label in (
        ("short_cost", "historical_package_costs"),
        ("package_cost", "new_package_costs"),
    ):
        agg = {
            k: math.fsum(row[field][k] for row in data.values()) for k in report[label]
        }
        print(field, agg)
        for k, v in agg.items():
            compare("costs", v, report[label][k])
            if field == "short_cost":
                historical = report["summary"][label][k]
                compare("costs", v, historical["total"])
                require(historical["missing_packages"] == 0, k)


def highlights(data, report):
    clear = {"defined_everywhere", "unresolved", "not_assessed"}
    alerts = [
        (cid, d["full_domain"], d["long"]["extra"]["max_over_amplitude"])
        for cid, d in data.items()
        if d["full_domain"] not in clear
    ]
    print("domain alerts", alerts)
    for key in GRIDS:
        count = sum(d[key] is not None and d[key] < 0 for d in data.values())
        print("aggregate", key, "n-neg", count)
    old, new = report["historical_package_costs"], report["new_package_costs"]
    print("worker costs delta", *(100 * (new[k] / old[k] - 1) for k in COSTS))
    for key in COSTS:
        count = sum(
            d["package_cost"][key] > d["short_cost"][key] for d in data.values()
        )
        print("More costly at 50 ms", key, count)
    for key in ("extra", "extra_training"):
        peaks = [(d["long"][key]["max_over_amplitude"], cid) for cid, d in data.items()]
        values = [p for p in peaks if p[0] is not None]
        count = sum(v > 1 for v, _ in values)
        print("Late errors", key, "above A", count, "maximum and ID", max(values))


def verify(final):
    """Check all paired blocks in the authenticated final directory without writing."""
    final = Path(final).resolve(strict=True)
    hashes = json.loads(read(final / "checksums.json", CHECKSUMS))
    require(hashes["results.json"] == RESULTS, "results hash")
    report = json.loads(read(final / "results.json", RESULTS))

    def csv_rows(name):
        raw = read(final / name, hashes[name])
        return csv.DictReader(io.StringIO(raw.decode("utf-8"), newline=""))

    compare = Comparisons()
    counts = Counter()
    cohorts = defaultdict(dict)
    data, failures = {}, {}
    for record, plotted in zip(
        report["records"], csv_rows("plots/deltas.csv"), strict=True
    ):
        cid = record["case_id"]
        require(cid not in data, cid)
        data[cid] = block(record, plotted, csv_rows, counts, failures, compare)
        cohorts[record["signal"], record["noise"]][cid] = data[cid]
    require(
        set(data)
        == set(report["attempts"])
        == {p.name for p in (final / "plots").iterdir() if p.is_dir()},
        "case inventory",
    )
    require(counts == {"short": 172240, "long": 262400}, "sample counts")
    require(
        {k: len(v) for k, v in cohorts.items()}
        == {(s, m): n for s in SIGNALS for m, n in (("ar1", 30), ("white", 10))},
        "groups",
    )
    print("counts", counts, failures)
    costs(report, data, compare)
    for (signal, noise), group in cohorts.items():
        saved = report["summary"]["signals"][signal]["models"][noise]
        check_group(signal, noise, group, saved, compare)
    compare.report()
    highlights(data, report)
    print("All requested metric checks passed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("final", type=Path)
    verify(parser.parse_args().final)
