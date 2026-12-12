"""Reproduce the registered H1 diagnostics from completed, verified packages."""

import argparse
import copy
import csv
import json
from datetime import datetime
from fractions import Fraction
from pathlib import Path

import numpy as np
from budget import BASE, CASES, SEEDS, checked, digest, inputs, verify, write
from scipy.linalg import norm

from ringdown_sr.iteration_time import cost_totals
from ringdown_sr.losses import CovarianceLoss
from ringdown_sr.main_study_inputs import _evaluation_grid
from ringdown_sr.noise_background_plots import _replay
from ringdown_sr.signals import ringdown_signal
from ringdown_sr.structure_algebra import Algebra, Expr
from ringdown_sr.structure_proof import assess_structure


def relative(prediction, truth):
    if not np.all(np.isfinite(prediction)):
        return None
    return float(norm(prediction - truth) / norm(truth))


def correlation(prediction, noise):
    if np.ptp(prediction) == 0 or np.ptp(noise) == 0:
        return None
    return float(np.corrcoef(prediction, noise)[0, 1])


def expr(record):
    """Deserialize a certified exclusion for plotting its coordinate only."""
    if record["kind"] == "rational":
        return Expr(
            "q",
            value=Fraction(
                int(record["numerator_hex"], 16), int(record["denominator_hex"], 16)
            ),
        )
    return Expr(record["kind"], tuple(map(expr, record["children"])))


def point_ms(point):
    low, high = Algebra().interval(expr(point), 256)
    if abs(float(high - low)) > 1e-15:
        raise ValueError("Exclusion too uncertain for display.")
    return 1000 * float((low + high) / 2)


def structural(tree, n):
    proof = assess_structure(tree, (0, Fraction(1, 40 if n == 103 else 20)))
    locations = [
        {"kind": row["kind"], "ms": point_ms(row["point"])}
        for row in proof["domain"]["exclusions"]
    ]
    return {
        "domain_status": proof["domain"]["status"],
        "family_status": proof["original_family"]["status"],
        "poles_ms": [it["ms"] for it in locations if it["kind"] == "nonremovable"],
        "locations": locations,
        "project_proof": proof,
    }


def axes(data, f, n):
    def truth(t):
        # Match the original H1 injection, which scales the complete unit template.
        return data[f"truth_{f}"][0] * ringdown_signal(
            t,
            amplitude=1.0,
            frequency_hz=f,
            decay_time_s=0.004 if f == 200 else 0.006,
        )

    samples = data["time_s"][:n]
    dense = np.linspace(0, 0.025 if n == 103 else 0.050, 4097)
    irregular = _evaluation_grid(2026112702, 0.025, samples[:103])[0]
    np.testing.assert_array_equal(truth(samples), data[f"truth_{f}"][:n])
    return {
        "sample": (samples, data[f"truth_{f}"][:n]),
        "dense": (dense, truth(dense)),
        "irregular": (irregular, truth(irregular)),
    }


def predict(candidate, grids):
    results = {}
    for role, (times, truth) in grids.items():
        prediction, reasons = (
            (np.asarray(candidate["prediction"]), [None] * len(times))
            if role == "sample"
            else _replay(candidate["tree"], times)
        )
        results[role] = (prediction, reasons)
    return results


def save_points(destination, name, grids, predictions, noise, observed):
    with (destination / (name + ".csv")).open("x", newline="") as file:
        out = csv.writer(file)
        out.writerow(
            [
                "t_s",
                "grid",
                "observed",
                "truth",
                "prediction",
                "noise",
                "missing_reason",
            ]
        )
        for role, (times, truth) in grids.items():
            values, reasons = predictions[role]
            for i, (t, y, p, why) in enumerate(
                zip(times, truth, values, reasons, strict=True)
            ):
                out.writerow(
                    [
                        t,
                        role,
                        observed[i] / 1e20 if role == "sample" else "",
                        y / 1e20,
                        p / 1e20 if np.isfinite(p) else "",
                        noise[i] / 1e20 if role == "sample" else "",
                        why,
                    ]
                )


def metrics(candidate, grids, weight, noise):
    bundle = predict(candidate, grids)
    native = bundle["sample"][0]
    truth = grids["sample"][1]
    measured = {
        "nrmse25": relative(native[:103], truth[:103]),
        "nrmse_full": relative(native, truth),
        "corr_noise": correlation(native[:103], noise[:103]),
        "loss": candidate["loss"],
        "complexity": candidate["complexity"],
    }
    # Whiten the residual itself, avoiding loss of precision in nearly equal curves.
    measured["weighted_relative_error"] = float(
        norm(weight.whiten(native - truth)) / norm(weight.whiten(truth))
    )
    for role in ["irregular", "dense"]:
        prediction = bundle[role][0]
        measured[role + "_nrmse"] = relative(prediction, grids[role][1])
        measured[role + "_missing"] = int(np.count_nonzero(~np.isfinite(prediction)))
    return measured, bundle


def assess(name, report, baselines, data, destination):
    f, n = CASES[name]
    observed = data[f"observed_{f}"][:n]
    noise = data["noise"][:n]
    truth = data[f"truth_{f}"][:n]
    weight = CovarianceLoss(data[f"covariance_{n}"])
    grids = axes(data, f, n)
    baseline = baselines[name]
    if (
        baseline["iterations"] != 10
        or baseline["seed"] != SEEDS[f][0]
        or baseline["status"] != "completed"
    ):
        raise ValueError("Invalid reference worker")
    old_irregular, _ = _replay(baseline["tree"], grids["irregular"][0])
    selected = report["selected_member"]
    rows = []
    for i, rec in enumerate(report["members"]):
        worker = {
            "member": i + 1,
            "selected_for_package": i == selected,
            "seed": rec["seed"],
            "status": rec["status"],
            "costs": rec["costs"],
            "front_size": len(rec["candidates"]),
            "selected_index": rec["selected_index"],
        }
        if rec["status"] == "completed":
            candidate = rec["selected"]
            values, points = metrics(candidate, grids, weight, noise)
            worker.update(values, display_equation=candidate["display_equation"])
            if i == selected:
                save_points(destination, name, grids, points, noise, observed)
        rows.append(worker)
    task = {
        "id": name,
        "frequency_hz": f,
        "n": n,
        "arm": "E64",
        "iterations": 1000,
        "completed_members": sum(r["status"] == "completed" for r in rows),
        "status": "completed" if selected is not None else "failed",
        "members": rows,
        "costs": report["costs"],
        "first_nrmse25": rows[0].get("nrmse25"),
        "previous_nrmse25": baseline["nrmse25"],
        "previous_irregular_nrmse": relative(old_irregular, grids["irregular"][1]),
        "previous_loss": baseline["loss"],
        "loss_zero": float(weight.mean_squared(observed)),
        "loss_injected": float(weight.mean_squared(observed - truth)),
    }
    if selected is None:
        return task, {"status": "no_output"}
    member = rows[selected]
    task.update(
        {
            k: v
            for k, v in member.items()
            if k not in ("member", "costs", "status", "selected_for_package")
        }
    )
    task["selected_member"] = selected + 1
    tree = report["selected_candidate"]["tree"]
    task["tree"] = tree
    analysis = structural(tree, n)
    task.update(
        {k: analysis[k] for k in ("poles_ms", "domain_status", "family_status")}
    )
    source = BASE / "originals" / name / f"member-{selected + 1:02d}" / "result.json"
    analysis.update(
        result_sha256=digest(source.read_bytes()),
        selected_index=member["selected_index"],
        selected_member=selected + 1,
    )
    return task, analysis


def validate_runtime(reports):
    comparison = None
    starts = []
    ends = []
    cpus = {}
    for name, report in reports.items():
        start = json.loads((BASE / (name + "-start.json")).read_bytes())
        end = json.loads((BASE / (name + "-end.json")).read_bytes())
        starts.append(datetime.fromisoformat(start["at"]))
        ends.append(datetime.fromisoformat(end["at"]))
        if (
            any(state["case"] != name for state in (start, end))
            or end["costs"] != report["costs"]
            or end["selected_member_zero_based"] != report["selected_member"]
            or end["status"] != report["package_status"]
        ):
            raise ValueError(f"{name}: inconsistent execution records")
        environment = copy.deepcopy(report["numerical_environment"])
        if environment is None:
            if (
                report["package_status"] != "failed"
                or report["selected_member"] is not None
            ):
                raise ValueError(f"{name}: missing numerical environment")
            # A package of four early timeouts has no worker-side CPU record.
            cpus[name] = None
            continue
        cpus[name] = environment["runtime"].pop("affinity")
        if cpus[name] != start["cpus"] or len(cpus[name]) != 1:
            raise ValueError("Changed CPU assignment")
        if comparison is not None and comparison != environment:
            raise ValueError("Numerical environment mismatch")
        comparison = environment
    return {
        "affinity": cpus,
        "sum_overlapping": cost_totals(reports.values()),
        "first_start": min(starts).isoformat(),
        "last_finish": max(ends).isoformat(),
        "utc_span_seconds": (max(ends) - min(starts)).total_seconds(),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    folder = parser.parse_args().destination
    if folder.exists():
        raise FileExistsError(folder)
    data = inputs()
    arrays = checked()
    baselines = {
        row["id"]: row for row in json.loads((BASE / "inputs/tasks.json").read_bytes())
    }
    reports = {name: verify(name, arrays) for name in CASES}
    runtime = validate_runtime(reports)
    folder.mkdir()
    tasks = []
    domains = {}
    for name, report in reports.items():
        task, domains[name] = assess(name, report, baselines, data, folder)
        tasks.append(task)
    write(folder / "domain.json", {"members": domains})
    write(folder / "tasks.json", tasks)
    write(folder / "costs.json", runtime)
    with (folder / "comparison.csv").open("x", newline="") as file:
        columns = [
            "id",
            "status",
            "completed_members",
            "selected_member",
            "previous_nrmse25",
            "first_nrmse25",
            "nrmse25",
            "previous_irregular_nrmse",
            "irregular_nrmse",
            "nrmse_full",
            "weighted_relative_error",
            "corr_noise",
            "previous_loss",
            "loss",
            "loss_injected",
            "loss_zero",
            "domain_status",
            "family_status",
            "display_equation",
        ]
        writer = csv.DictWriter(file, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(tasks)
    print(runtime, flush=True)


if __name__ == "__main__":
    main()
