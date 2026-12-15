"""Cross-check a verified eight-worker H1 development run without using its fitter."""

import argparse
import hashlib
import json
import math
from pathlib import Path

import numpy as np

CELLS = {
    f"h1-00-f{f}-n{n}-{arm}": (f, n, arm)
    for f in (200, 250)
    for n in (103, 205)
    for arm in ("O", "E64")
}
FORMAT = "ringdown-sr-hanford-case-001-run"


def _read(path):
    if path.resolve() != path or not path.is_file():
        raise ValueError(f"Missing or redirected H1 evidence: {path}")
    return path.read_bytes()


def _dot(x, y):
    return math.fsum(float(a) * float(b) for a, b in zip(x, y, strict=True))


def _diagnostics(f, t, y, matrix, candidates, reference):
    """Report differences, never gate or reorder by the independently solved values."""
    h = np.array(
        [
            math.exp(-x / {200: 0.004, 250: 0.006}[f]) * math.cos(math.tau * f * x)
            for x in t
        ]
    )
    residuals = []
    for c in candidates:
        pred = np.asarray(c["prediction"], dtype=float)
        if (
            pred.shape != y.shape
            or not np.isfinite(pred).all()
            or not math.isfinite(c["loss"])
            or c["loss"] < 0
            or not np.array_equal(y - pred, c["residual"])
        ):
            raise ValueError("Invalid technical prediction, residual or loss.")
        residuals.append(y - pred)

    # General LU solve for all right-hand sides, without any native Cholesky factor.
    rhs = np.column_stack([h, *residuals])
    weighted = rhs if matrix is None else np.linalg.solve(matrix, rhs)
    fit = _dot(weighted[:, 0], y) / _dot(weighted[:, 0], h)
    differences = []
    for i, (c, r) in enumerate(zip(candidates, residuals, strict=True)):
        loss = _dot(r, weighted[:, i + 1]) / len(y)
        diff = abs(loss - c["loss"])
        differences.append(
            {
                "index": i,
                "native_loss": c["loss"],
                "direct_loss": loss,
                "absolute_difference": diff,
                "relative_difference": diff / c["loss"] if c["loss"] else None,
            }
        )
    return {
        "direct_reference_amplitude": fit,
        "absolute_reference_difference": abs(fit - reference),
        "candidates": differences,
    }


def _costs(directory, front):
    outcome = json.loads(_read(directory / "outcome.json"))
    metadata = json.loads(_read(directory / "metadata.json"))
    costs = {
        key: outcome[key]
        for key in (
            "worker_wall_seconds",
            "adapter_call_wall_seconds",
            "cpu_user_seconds",
            "cpu_system_seconds",
        )
    }
    calls = front["callback_calls_during_fit"]
    costs.update(
        fit_wall_seconds=metadata["fit_wall_seconds"], callback_calls_during_fit=calls
    )
    if (
        outcome["returncode"] != 0
        or outcome["timed_out"] is not False
        or outcome["status"] != "completed"
        or metadata["phase"] != "success"
        or type(calls) is not int
        or calls <= 0
        or not all(math.isfinite(x) and x >= 0 for x in costs.values())
    ):
        raise ValueError("Missing or invalid completed-worker costs.")
    return costs


def _inputs(directory, n, arm, registered):
    path = directory / "inputs.npz"
    if path.resolve() != path:
        raise ValueError("Redirected H1 inputs.")
    with np.load(path, allow_pickle=False) as archive:
        arrays = dict(archive)
    keys = {"time_s", "observed"} | ({"covariance"} if arm == "E64" else set())
    if set(arrays) != keys:
        raise ValueError("Wrong H1 input roles.")
    for name, a in arrays.items():
        if (
            a.shape != ((n, n) if name == "covariance" else (n,))
            or a.dtype != np.dtype("<f8")
            or not np.isfinite(a).all()
            or hashlib.sha256(a.tobytes()).hexdigest() != registered[name]["sha256"]
        ):
            raise ValueError("Changed H1 input.")
    if not np.array_equal(arrays["time_s"], np.arange(n) / 4096):
        raise ValueError("Wrong H1 sample times.")
    return arrays["time_s"], arrays["observed"], arrays.get("covariance")


def check(root):
    """Audit the original selection, pairing and costs. No external data or search."""
    root = Path(root).absolute()
    raw = _read(root / "registration.json")
    registration = json.loads(raw)
    inputs = registration["inputs"]
    if (
        registration["format"] != FORMAT
        or registration["gate"] is not None
        or inputs["technical"] is not True
        or inputs["case_order"] != list(CELLS)
    ):
        raise ValueError("Expected the eight H1 technical workers.")
    report = json.loads(_read(root / "final/results.json"))
    if (
        report["format"] != FORMAT + "-results"
        or report["technical"] is not True
        or report["registration_sha256"] != hashlib.sha256(raw).hexdigest()
        or report["search_calls"] != 8
        or report["successful_packages"] != 8
        or [r["case_id"] for r in report["records"]] != list(CELLS)
    ):
        raise ValueError("Incomplete or inconsistent development report.")

    cases, observations = {}, {}
    for record in report["records"]:
        cid = record["case_id"]
        f, n, arm = CELLS[cid]
        bound = inputs["cases"][cid]
        directory = root / "slots" / cid
        request = json.loads(_read(directory / "request.json"))
        if (
            request["technical"] is not True
            or request["budget"]["niterations"] != 10
            or [request["seed"]] != bound["seeds"]
            or record["reference_amplitude"] != bound["reference_amplitude"]
            or any(
                (
                    r["gps_second"],
                    r["sample_in_second"],
                    r["block"],
                    r["frequency_hz"],
                    r["n"],
                    r["arm"],
                )
                != (1260703630, 0, 0, f, n, arm)
                for r in (record, bound)
            )
        ):
            raise ValueError("Wrong H1 development slot or worker.")
        t, y, matrix = _inputs(directory, n, arm, bound["arrays"])
        observations[f, n, arm] = y.tobytes()
        front = json.loads(_read(directory / "result.json"))
        package = record["package"]
        candidates = front["candidates"]
        index = min(
            range(len(candidates)),
            key=lambda i: (candidates[i]["loss"], candidates[i]["complexity"], i),
        )
        if (
            index != front["selected_index"]
            or index != package["selected_index"]
            or candidates[index] != record["candidate"]
        ):
            raise ValueError("H1 technical selection mismatch.")
        costs = _costs(directory, front)
        if package["costs"] != costs:
            raise ValueError("H1 worker cost mismatch.")
        cases[cid] = {
            "selected_index": index,
            "costs": costs,
            **_diagnostics(f, t, y, matrix, candidates, record["reference_amplitude"]),
        }
    # Match the original Python 3.12 sum reduction exactly, including CPU timings.
    totals = {
        key: sum(case["costs"][key] for case in cases.values())
        for key in next(iter(cases.values()))["costs"]
    }
    if totals != report["new_package_costs"]:
        raise ValueError("H1 total cost mismatch.")
    if any(
        y != observations[f, 205, "O"][: 8 * n] for (f, n, _), y in observations.items()
    ):
        raise ValueError("H1 observation prefixes are not paired.")
    rows = [r for case in cases.values() for r in case["candidates"]]
    return {
        "candidate_count": len(rows),
        "zero_native_losses": sum(r["native_loss"] == 0 for r in rows),
        "max_absolute_loss_difference": max(r["absolute_difference"] for r in rows),
        "max_relative_loss_difference": max(
            (r["relative_difference"] for r in rows if r["native_loss"]), default=None
        ),
        "max_absolute_reference_difference": max(
            c["absolute_reference_difference"] for c in cases.values()
        ),
        "costs": totals,
        "cases": cases,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    print(json.dumps(check(parser.parse_args().root), indent=2, allow_nan=False))
