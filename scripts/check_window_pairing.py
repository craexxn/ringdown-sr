"""Audit the archived 25 ms observations and their proposed 50 ms prefixes. No fits."""

import argparse
import csv
import io
import tarfile
import time
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from matrix_supplement_plan import _case_slots
from matrix_supplement_report import _validate_slot
from run_matrix_supplement import _binding_for, _check_import, _digest, derive

from ringdown_sr import assessment_sources as sources
from ringdown_sr import main_study as study
from ringdown_sr import main_study_assessment as assessment
from ringdown_sr import main_study_inputs as inputs
from ringdown_sr.noise import ar1_covariance, gaussian_ar1_noise, gaussian_white_noise
from ringdown_sr.pilot import _provenance
from ringdown_sr.signals import ringdown_signal, sample_times

MAIN = "fc14638eb5480040aedbde28816bb35c8b30a61cc6d90922b778bc25a9e3691a"
MATRIX = "e91865fc853a9fbc676bb4e922b2ae8f73883a980ec8c6077832633d06bb9ff8"
METHODS = ("ordinary", "known_covariance", "estimated_64s")
SHORT, LONG = 103, 205
ROLES = ("time_s", "signal", "noise", "observed", "covariance_true")


def require(ok, label):
    if not ok:
        raise ValueError(f"Window pairing mismatch: {label}")


def read_transfers(main_path, matrix_path):
    """Pin archive bytes before reading named JSON members, without extracting files."""

    def read(path, digest, prefix, names):
        raw = path.read_bytes()
        require(sources.sha256(raw) == digest, f"SHA-256 of {path.name}")
        with tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz") as archive:
            return [
                archive.extractfile(prefix + name + ".json").read() for name in names
            ]

    (original,) = read(main_path, MAIN, "", ["final/results"])
    results, reg, manifest, execution = read(
        matrix_path,
        MATRIX,
        "main-study-matrix-manjaro-001/",
        ["final/results", "registration", "inputs", "execution"],
    )
    record = sources.read_json(execution)
    require(
        record["original_002"]["results_sha256"] == sources.sha256(original)
        and record["registration_sha256"] == sources.sha256(reg)
        and record["input_manifest_sha256"] == sources.sha256(manifest),
        "transfer linkage",
    )
    plan = sources.read_json(reg)["plan"]
    matrix = sources.read_json(results)
    bindings = sources.read_json(manifest)
    require(
        matrix["execution"] == record and bindings["plan_sha256"] == _digest(plan),
        "registered plan",
    )
    return sources.read_json(original), matrix, plan, bindings


def extended_arrays(spec, sigma):
    """Extend a whole realization, retaining the archived order of scaling operations."""
    t = sample_times(LONG, inputs.SAMPLE_RATE)
    signal = ringdown_signal(t, **spec["signal"])
    rng = np.random.Generator(np.random.PCG64(spec["noise_seed"]))
    base = spec["standard_deviation"]
    factor = sigma / base
    if spec["noise_model"] == "ar1":
        rho = spec["correlation"]
        noise = gaussian_ar1_noise(
            LONG, standard_deviation=base, correlation=rho, rng=rng
        )
        covariance = ar1_covariance(LONG, standard_deviation=base, correlation=rho)
    else:
        require(spec["noise_model"] == "white", "noise model")
        noise = gaussian_white_noise(LONG, standard_deviation=base, rng=rng)
        covariance = base**2 * np.eye(LONG)
    noise = noise * factor
    return {
        "time_s": t,
        "signal": signal,
        "noise": noise,
        "observed": signal + noise,
        "covariance_true": covariance * (factor * factor),
    }


def check_prefix(short, long):
    for name in ROLES:
        a, b = short[name], long[name]
        ndim = 2 if name == "covariance_true" else 1
        require(
            a.dtype == b.dtype == np.float64
            and a.shape == (SHORT,) * ndim
            and b.shape == (LONG,) * ndim
            and np.isfinite(b).all()
            and a.tobytes() == b[(slice(SHORT),) * ndim].tobytes(),
            name,
        )


def additional_information(signal, rho):
    """Fraction of amplitude information in new stationary AR(1) innovations."""
    innovations = signal.copy()
    innovations[1:] = (signal[1:] - rho * signal[:-1]) / np.sqrt(1 - rho**2)
    return float(
        (innovations[SHORT:] @ innovations[SHORT:]) / (innovations @ innovations)
    )


def index_reports(original, matrix, plan, bindings, specs, common):
    """Match the two inventories, including failures and imported selections."""
    require(original["status"] == matrix["status"] == "completed", "completion")
    require(
        plan["case_order"] == list(specs)
        and plan["search_profile"] == study.search.PROFILE
        and plan["prediction_failure_policy"] == study.search.WIDTH_POLICY,
        "inventory or profile",
    )
    baseline, references = {}, {}
    for sig, section in original["sections"].items():
        arrays = inputs.common_for_case(common, {"signal_id": sig})
        references[sig] = {
            role: {name: sources.fingerprint(value) for name, value in item.items()}
            for role, item in assessment._references(arrays).items()
        }
        for r in section["assessments"]:
            identity = r["source_identity"]
            key = identity["case_id"], identity["condition"]
            require(
                key not in baseline
                and r["reference_binding"] == references[sig]
                and sig == specs[key[0]]["signal_id"] == identity["signal_id"],
                "002 references",
            )
            baseline[key] = r
    require(
        set(baseline) == {(cid, arm) for cid in specs for arm in inputs.ARMS},
        "002 slots",
    )
    indexed = {}
    for r in matrix["records"]:
        key = cid, level, arm = (
            r["matrix_case_id"],
            r["matrix_level"],
            r["matrix_condition"],
        )
        spec = specs[cid]
        _validate_slot(spec, level, arm, r)
        require(
            key not in indexed
            and r["reference_binding"] == references[spec["signal_id"]],
            "matrix references",
        )
        if r["matrix_origin"] == "main_002":
            source = {k: v for k, v in r.items() if not k.startswith("matrix_")}
            require(
                sources.json_bytes(source) == sources.json_bytes(baseline[cid, arm]),
                "imported result",
            )
        else:
            binding = bindings["cases"][cid][level][arm]
            require(
                binding["input_sha256"] == r["source_identity"]["input_sha256"]
                and binding["estimator_sha256"] == _digest(r["estimator"]),
                "fresh result",
            )
        indexed[key] = r
    for cid, spec in specs.items():
        expected = {
            key: spec[key]
            for key in (
                "signal_id",
                "block",
                "noise_seed",
                "background_seed",
                "search_seeds",
            )
        }
        expected.update(model=spec["noise_model"], slots=_case_slots(spec))
        require(plan["cases"][cid] == expected, f"schedule {cid}")
        for slot in expected["slots"]:
            require(
                (cid, slot["level"], slot["condition"]) in indexed,
                f"missing slot {cid}",
            )
    require(len(indexed) == 800, "matrix slots")
    return baseline, indexed


def replay_case(directory, spec, common, baseline, indexed, plan, bindings):
    """Regenerate one historical case at a time and verify all roles of O, K and E64."""
    cid, sig = spec["id"], spec["signal_id"]
    case = inputs.derive_case(spec, common, directory / "train.npy", write=True)
    for arm in inputs.ARMS:
        require(
            study._input_hash(inputs.arm_arrays(common, case, arm))
            == baseline[cid, arm]["source_identity"]["input_sha256"],
            f"002 {cid} {arm}",
        )
    sigma = plan["signals"][sig]["levels"]["reference"]["sigma"]
    arms = derive(common, case, sigma, (64,))
    for arm, binding in _binding_for({"reference": arms})["reference"].items():
        require(
            binding == bindings["cases"][cid]["reference"][arm],
            f"matrix input {cid} {arm}",
        )
        record = indexed[cid, "reference", arm]
        if record["matrix_origin"] == "main_002":
            _check_import(common, case, arm, arms[arm][0], record)

    extended = extended_arrays(spec, sigma)
    for arm in METHODS:
        check_prefix(arms[arm][0], extended)
    h = extended["signal"]
    row = {
        "case_id": cid,
        "sigma": sigma,
        "additional_information": additional_information(h, spec["correlation"]),
        "power_ratio_205": float(np.mean(h**2) / sigma**2),
    }
    for role in ROLES:
        row[role + "_sha256"] = sources.fingerprint(extended[role])["sha256"]
    for arm in METHODS:
        primary = indexed[cid, "reference", arm]["primary"]
        row[arm] = primary["reason"] or primary["status"]
    return row


def run(main, matrix, output):
    start, cpu = time.perf_counter(), time.process_time()
    output.mkdir(parents=True, exist_ok=False)
    original, supplement, plan, bindings = read_transfers(main, matrix)
    specs = {spec["id"]: spec for spec in inputs.case_specs()}
    common, _ = inputs.derive_common_inputs()
    baseline, indexed = index_reports(
        original, supplement, plan, bindings, specs, common
    )
    rows = []
    with (output / "blocks.csv").open("x", encoding="utf-8", newline="") as stream:
        for i, spec in enumerate(specs.values(), 1):
            with TemporaryDirectory() as directory:
                row = replay_case(
                    Path(directory), spec, common, baseline, indexed, plan, bindings
                )
            if not rows:
                writer = csv.DictWriter(stream, fieldnames=row, lineterminator="\n")
                writer.writeheader()
            writer.writerow(row)
            stream.flush()
            rows.append(row)
            print(f"{i}/{len(specs)} {spec['id']}", flush=True)
    report = {
        "format": "ringdown-sr-window-pairing-audit-1",
        "main_sha256": MAIN,
        "matrix_sha256": MATRIX,
        "blocks_sha256": sources.sha256((output / "blocks.csv").read_bytes()),
        "replayed_main_inputs": len(baseline),
        "matrix_inventory": len(indexed),
        "replayed_reference_inputs": len(rows) * len(METHODS),
        "paired_blocks": len(rows),
        "unavailable": {
            arm: {r["case_id"]: r[arm] for r in rows if r[arm] != "available"}
            for arm in METHODS
        },
        "provenance": _provenance(),
        "wall_s": time.perf_counter() - start,
        "cpu_s": time.process_time() - cpu,
    }
    (output / "audit.json").write_bytes(sources.json_bytes(report))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--main", type=Path, required=True)
    parser.add_argument("--matrix", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    run(args.main, args.matrix, args.output)
