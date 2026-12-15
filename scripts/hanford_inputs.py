"""Bind the technical probes and paired H1 case inputs before any worker starts."""

import io
from pathlib import Path
from zipfile import ZipFile

import check_hanford_case as control
import hanford_case_calibration as calibration
import hanford_case_plan as design
import numpy as np
import window_comparison_grid as grid
from hanford_case_calibration import FS, LONG, SHORT, START
from main_study_resume_budget import measured

from ringdown_sr import assessment_sources as sources
from ringdown_sr import main_study_inputs as synthetic
from ringdown_sr.constant_diagnostic import backend_seed


def _probe_block(plan):
    """Use one separate diagnostic start per package, disjoint from the trial."""
    used = design._forbidden()
    for block in plan["blocks"]:
        for signal in block["cases"]:
            used.update(signal["seeds"])
            used.update(signal["backend_seeds"])
    signals = []
    for f, tau in design.SIGNALS.items():
        packages = []
        for n, arm in design.ORDER:
            seed = 1 + design._word(f"technical/{f}/{n}/{arm}") % 2147483647
            pair = {seed, backend_seed(seed)}
            if len(pair) != 2 or pair & used:
                raise ValueError("H1 technical seed collision.")
            used.update(pair)
            packages.append(
                {"id": f"h1-00-f{f}-n{n}-{arm}", "n": n, "arm": arm, "seeds": [seed]}
            )
        signals.append({"frequency_hz": f, "decay_time_s": tau, "packages": packages})
    return {
        "block": 0,
        "gps_second": START + 264,
        "sample_in_second": 0,
        "start_sample": 264 * FS,
        "cases": signals,
    }


def _windows(measurements, blocks):
    """Read the seven prescribed slices only on the scientific execution path."""
    # Re-bind the exact ZIP whose masks were checked before the development replay.
    raw = sources.bounded_read(measurements)
    if sources.sha256(raw) != calibration.SOURCE:
        raise ValueError("Changed H1 archive after calibration.")
    windows = []
    with (
        ZipFile(io.BytesIO(raw)) as archive,
        archive.open(f"{START}/strain.npy") as stream,
    ):
        prefix = calibration._prefix(stream)
        payload = stream.tell() - prefix.nbytes
        for second, row in zip(range(*design.RESERVE), blocks, strict=True):
            offset = row["sample_in_second"]
            start = row["start_sample"]
            if (
                row["gps_second"] != START + second
                or start != second * FS + offset
                or not FS // 4 <= offset < 3 * FS // 4
                or offset + LONG > FS
            ):
                raise ValueError("Invalid H1 scientific sample position.")
            stream.seek(payload + start * prefix.itemsize)
            chunk = stream.read(LONG * prefix.itemsize)
            if len(chunk) != LONG * prefix.itemsize:
                raise ValueError("Incomplete H1 scientific window.")
            with np.errstate(over="raise", invalid="raise"):
                values = np.frombuffer(chunk, dtype=prefix.dtype) * 1e20
            if not np.isfinite(values).all():
                raise ValueError("Nonfinite H1 scientific window.")
            windows.append(values)
    return windows


def _cases(blocks, windows, matrices, data, examples):
    for block, noise in zip(blocks, windows, strict=True):
        for signal in block["cases"]:
            f = signal["frequency_hz"]
            # The archived injection and both matrices have passed bytewise replay.
            if noise is None:
                t, y = data["time_s"], data[f"observed_{f}"]
                truth = data[f"truth_{f}"]
            else:
                t, y, truth, _ = control.inject(noise, f, matrices[SHORT])
                control._check_exact(data, "time_s", t)
                control._check_exact(data, f"truth_{f}", truth)
            for package in signal["packages"]:
                n = package["n"]
                arrays = {
                    "time_s": t[:n],
                    "observed": y[:n],
                    "truth": truth[:n],
                    # Used for common evaluation even for O. Never pass it to O.
                    "covariance": matrices[n],
                }
                for array in arrays.values():
                    array.flags.writeable = False
                yield {
                    "case_id": package["id"],
                    "block": block["block"],
                    "frequency_hz": f,
                    "decay_time_s": signal["decay_time_s"],
                    "gps_second": block["gps_second"],
                    "sample_in_second": block["sample_in_second"],
                    "arm": package["arm"],
                    "n": n,
                    "amplitude": examples[str(f)]["amplitude"],
                    "seeds": list(
                        package["seeds"] if noise is None else signal["seeds"]
                    ),
                    "arrays": arrays,
                }


def fingerprint(case):
    """Keep scalar fields and bind all arrays, including assessment-only inputs."""
    return {
        **case,
        "seeds": list(case["seeds"]),
        "arrays": {key: sources.fingerprint(a) for key, a in case["arrays"].items()},
    }


def prepare(*, technical: bool, measurements: Path, development: Path):
    """Return the deterministic registration inputs and the ordered package data."""
    if type(technical) is not bool:
        raise ValueError("Require an explicit H1 execution mode.")
    plan = design.checked_schedule()
    probe = _probe_block(plan)
    common, _ = synthetic.derive_common_inputs()
    times = grid.evaluation_times(common["main_time_s"])
    with measured("hanford_calibration_and_development"):
        summary, matrices = calibration.calibrate(measurements)
        data = control.development(development)
        examples = control.check_development(data, matrices, summary["variance"])
    if technical:
        blocks, windows = [probe], [None]
    else:
        blocks = plan["blocks"]
        windows = _windows(measurements, blocks)

    cases = list(_cases(blocks, windows, matrices, data, examples))
    forms = {f: control.unit_signal(f, data["time_s"]) for f in design.SIGNALS}
    with measured("hanford_reference_fits"):
        for case in cases:
            arrays = case["arrays"]
            case["reference_amplitude"] = control.fit_amplitude(
                forms[case["frequency_hz"]][: case["n"]],
                arrays["observed"],
                arrays["covariance"] if case["arm"] == "E64" else None,
            )
    entries = {case["case_id"]: fingerprint(case) for case in cases}
    if len(cases) != len(entries) or len(entries) != (8 if technical else 56):
        raise ValueError("Invalid H1 package inventory.")
    manifest = {
        "technical": technical,
        "protocol_sha256": design.PROTOCOL_SHA256,
        "schedule_sha256": design.PLAN_SHA256,
        "schedule": plan,
        "measurements_sha256": calibration.SOURCE,
        "development_sha256": control.DEVELOPMENT,
        "development_inputs_sha256": control.budget.NPZ,
        "development_gps": probe["gps_second"],
        "development": examples,
        "calibration": summary,
        "unit_strain": 1e-20,
        "matrix_units": "(1e-20 strain)^2",
        "evaluation_grid": sources.fingerprint(times),
        "case_order": list(entries),
        "cases": entries,
    }
    return manifest, cases
