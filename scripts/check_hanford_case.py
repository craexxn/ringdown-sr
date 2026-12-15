"""Reproduce the original E64 calibration and development inputs. Never run a search."""

import argparse
import io
import math
import os
import sys
import time
from importlib.metadata import version
from pathlib import Path
from zipfile import ZipFile

import hanford_case_calibration as calibration
import hanford_case_plan as design
import hanford_preprocessing
import numpy as np
import plot_hanford_case_control as graphics
import window_comparison_grid as grid
from hanford_case_calibration import FS, LONG, SHORT
from hanford_e64_001 import budget

from ringdown_sr import assessment_sources as sources
from ringdown_sr import confirmed_search as search
from ringdown_sr import main_study_inputs as synthetic
from ringdown_sr.losses import CovarianceLoss
from ringdown_sr.pilot import _provenance
from ringdown_sr.signals import ringdown_signal, sample_times

DEVELOPMENT = "0d07cb156c68affe43ca6329f8abff21b3aacb5f3753dd492a0c3b94d8e8d8ef"
INPUT = "hanford-e64-001/inputs/hanford-pysr-eingaben-001.npz"


def development(path):
    raw = path.read_bytes()
    if sources.sha256(raw) != DEVELOPMENT:
        raise ValueError("Wrong E64 development archive.")
    with ZipFile(io.BytesIO(raw)) as archive:
        data = archive.read(INPUT)
    if sources.sha256(data) != budget.NPZ:
        raise ValueError("Wrong E64 input bytes.")
    with np.load(io.BytesIO(data), allow_pickle=False) as arrays:
        return dict(arrays)


def unit_signal(frequency, times):
    return ringdown_signal(
        times,
        amplitude=1.0,
        frequency_hz=frequency,
        decay_time_s=design.SIGNALS[frequency],
    )


def inject(noise, frequency, short_covariance):
    """Inject once into a copy. Both windows and arms share the same prefix."""
    if (
        noise.shape != (LONG,)
        or noise.dtype != np.float64
        or not np.isfinite(noise).all()
    ):
        raise ValueError("Need one finite scaled H1 noise vector.")
    t = sample_times(LONG, FS)
    h = unit_signal(frequency, t)
    weight = CovarianceLoss(short_covariance)
    amplitude = 10 / math.sqrt(weight.quadratic_form(h[:SHORT]))
    # Preserve the development calculation's operation order.
    truth = amplitude * h
    with np.errstate(over="raise", invalid="raise"):
        observed = noise + truth
    return t, observed, truth, amplitude


def worker_inputs(t, observed, matrices, n, arm):
    """Expose just the selected objective and the two training vectors."""
    if (
        type(n) is not int
        or (n, arm) not in design.ORDER
        or t.shape != (LONG,)
        or observed.shape != (LONG,)
        or t.dtype != np.float64
        or observed.dtype != np.float64
    ):
        raise ValueError("Invalid H1 package.")
    if not np.array_equal(t, sample_times(LONG, FS)):
        raise ValueError("Unexpected H1 observation times.")
    return search._arrays(t[:n], observed[:n], matrices[n] if arm == "E64" else None)


def fit_amplitude(h, observed, covariance=None):
    """Signed OLS or GLS coefficient with frequency, decay and phase supplied."""
    if (
        h.ndim != 1
        or h.shape != observed.shape
        or h.dtype != np.float64
        or observed.dtype != np.float64
        or not np.isfinite(h).all()
        or not np.isfinite(observed).all()
    ):
        raise ValueError("Invalid reference vectors.")
    if covariance is not None:
        loss = CovarianceLoss(covariance)
        h, observed = loss.whiten(h), loss.whiten(observed)
    with np.errstate(over="raise", divide="raise", invalid="raise"):
        denominator = h @ h
        if not math.isfinite(denominator) or denominator <= 0:
            raise ValueError("Degenerate reference.")
        value = float((h @ observed) / denominator)
    if not math.isfinite(value):
        raise ValueError("Nonfinite amplitude.")
    return value


def _check_exact(data, key, actual):
    expected = data[key]
    if (
        expected.dtype != np.float64
        or expected.shape != actual.shape
        or actual.tobytes() != expected.tobytes()
    ):
        raise ValueError(f"Changed E64 development input: {key}")


def _reference(h, arrays, amplitude):
    """Compare whitening with a direct solve on development data only."""
    y = arrays["observed"]
    matrix = arrays.get("covariance")
    estimate = fit_amplitude(h, y, matrix)
    direct = h if matrix is None else np.linalg.solve(matrix, h)
    alternative = float((direct @ y) / (direct @ h))
    # Fixed independent check, separate from bytewise historical input replay.
    if not math.isclose(estimate, alternative, rel_tol=2e-8, abs_tol=0.0):
        raise ValueError("Disagreement on reference amplitude.")
    return {
        "input_sha256": search._fingerprints(arrays),
        "amplitude": estimate,
        "direct_solve": alternative,
        "signed_relative_error": (estimate - amplitude) / amplitude,
    }


def check_development(data, matrices, variance):
    """Validate all eight development packages before any scientific observation."""
    if not math.isfinite(variance) or variance <= 0:
        raise ValueError("Invalid training variance.")
    for n in (SHORT, LONG):
        _check_exact(data, f"covariance_{n}", matrices[n])
    result = {}
    for f in design.SIGNALS:
        t, y, truth, amplitude = inject(data["noise"], f, matrices[SHORT])
        _check_exact(data, "time_s", t)
        _check_exact(data, f"truth_{f}", truth)
        _check_exact(data, f"observed_{f}", y)
        h = unit_signal(f, t)
        z = CovarianceLoss(matrices[LONG]).whiten(h)
        packages = {}
        for n, arm in design.ORDER:
            arrays = worker_inputs(t, y, matrices, n, arm)
            packages[f"{n}-{arm}"] = _reference(h[:n], arrays, amplitude)
        result[str(f)] = {
            "amplitude": amplitude,
            "power_ratio": {
                str(n): float(np.mean(truth[:n] ** 2) / variance) for n in (SHORT, LONG)
            },
            "extra_information_fraction": float(z[SHORT:] @ z[SHORT:] / (z @ z)),
            "packages": packages,
        }
    return result


def preflight(measurements, previous):
    plan = design.checked_schedule()
    common, _ = synthetic.derive_common_inputs()
    times = grid.evaluation_times(common["main_time_s"])
    summary, matrices = calibration.calibrate(measurements)
    data = development(previous)
    examples = check_development(data, matrices, summary["variance"])
    packages = [p for b in plan["blocks"] for c in b["cases"] for p in c["packages"]]
    report = {
        "format": "ringdown-sr-hanford-case-001-preflight",
        "protocol_sha256": design.PROTOCOL_SHA256,
        "schedule_sha256": sources.sha256(sources.json_bytes(plan)),
        "planned_packages": len(packages),
        "planned_starts": sum(
            len(c["seeds"]) * len(c["packages"])
            for b in plan["blocks"]
            for c in b["cases"]
        ),
        "searches_performed": 0,
        "evaluation_grid": sources.fingerprint(times),
        "calibration": summary,
        "development_gps": calibration.START + 264,
        "unit_strain": 1e-20,
        "matrix_units": "(1e-20 strain)^2",
        "development_sha256": DEVELOPMENT,
        "development_inputs_sha256": budget.NPZ,
        "development": examples,
    }
    raw = sources.json_bytes(report)
    return {"preflight.json": raw, **graphics.plot_files(raw, data)}


def _scripts():
    modules = (calibration, design, grid, graphics, hanford_preprocessing, budget)
    paths = [Path(__file__), *(Path(m.__file__) for m in modules)]
    return {p.name: sources.sha256(p.read_bytes()) for p in paths}


def export(root, files, *, verify, start, cpu):
    """Keep the original invocation costs separate from regenerated result bytes."""
    files = dict(files)
    if verify:
        log = root / "run.json"
        if root.is_symlink() or log.is_symlink() or not log.is_file():
            raise ValueError("Invalid preflight receipt.")
        receipt = log.read_bytes()
        meta = sources.read_json(receipt)
        if meta["scripts"] != _scripts():
            raise ValueError("Changed H1 preflight scripts.")
        for field in ("wall_seconds", "cpu_seconds"):
            if not (type(meta[field]) is float and 0 <= meta[field] < math.inf):
                raise ValueError("Invalid original timing.")
    else:
        receipt = sources.json_bytes(
            {
                "provenance": _provenance(),
                "scripts": _scripts(),
                "python": sys.version,
                "versions": {n: version(n) for n in ("numpy", "scipy", "matplotlib")},
                "environment": {
                    k: os.environ.get(k)
                    for k in (
                        "OPENBLAS_CORETYPE",
                        "OPENBLAS_NUM_THREADS",
                        "OMP_NUM_THREADS",
                        "MKL_NUM_THREADS",
                        "NUMEXPR_NUM_THREADS",
                        "NPY_DISABLE_CPU_FEATURES",
                    )
                },
                "wall_seconds": time.perf_counter() - start,
                "cpu_seconds": time.process_time() - cpu,
            }
        )
    files["run.json"] = receipt
    sums = "".join(
        f"{sources.sha256(b)}  {k}\n" for k, b in sorted(files.items())
    ).encode()
    files["SHA256SUMS"] = sums
    if verify:
        if root.is_symlink() or set(root.iterdir()) != {root / k for k in files}:
            raise ValueError("Changed H1 preflight inventory.")
        for name, raw in files.items():
            path = root / name
            if path.is_symlink() or not path.is_file() or path.read_bytes() != raw:
                raise ValueError(f"Changed H1 preflight file: {name}")
    else:
        root.mkdir(parents=True, exist_ok=False)
        for name, raw in files.items():
            with (root / name).open("xb") as stream:
                stream.write(raw)
    print(sums.decode(), end="")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--measurements", type=Path, required=True)
    parser.add_argument("--development", type=Path, required=True)
    dest = parser.add_mutually_exclusive_group(required=True)
    dest.add_argument("--output", type=Path, help="New directory for preflight only.")
    dest.add_argument(
        "--verify", type=Path, help="Recompute the original preflight read-only."
    )
    args = parser.parse_args()
    start, cpu = time.perf_counter(), time.process_time()
    try:
        files = preflight(args.measurements, args.development)
    except calibration.CalibrationError as exc:
        print(sources.json_bytes(exc.summary).decode())
        raise
    export(
        args.verify or args.output,
        files,
        verify=args.verify is not None,
        start=start,
        cpu=cpu,
    )


if __name__ == "__main__":
    main()
