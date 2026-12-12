"""Rebind the paired 25 ms evidence to the exact 205-sample inputs, without fitting."""

import csv
import io
import os
import subprocess
import sys
from contextlib import ExitStack
from pathlib import Path

import check_window_pairing as pairing
import matrix_supplement_source as legacy
import numpy as np
import verify_window_pairing
import window_comparison_grid as grid
from run_main_study_resume import _locked

from ringdown_sr import assessment_sources as sources
from ringdown_sr import main_study as study
from ringdown_sr import main_study_inputs as inputs

MATRIX_COMMIT = "1ef9622f0ba245ec1618233785b2c0d3929365ea"
WRAPPER = "scripts/run_matrix_supplement_manjaro.sh"
SIGMA = {"signal_200_4ms": 0.05, "signal_250_6ms": 0.05938553758660309}
BLOCKS_SHA256 = "b7fe2f91aa7ff3ed49d5558c6f4e81269938a62ee23d95970a37b70cca7894b3"

# Members read by check_window_pairing.read_transfers, in the same order.
# Live originals must match these bytes even when no transfer archives are present.
MEMBERS = {
    "continuation/final/results.json": "187e059574367afb55de206c8c2ffdccd82537943710ec465cf334bcc6032c2e",
    "matrix/final/results.json": "a4693ae14ef9ebb92d7867c2d66a570b3955e765d7b89785678cab53331920b1",
    "matrix/registration.json": "327800ff33a05d10dfe49fb70ac749ab22823aacb7c025ce2358e8dc7b62cd4f",
    "matrix/inputs.json": "64bd62d8743310283d230368c3ebb7bcaf3e6120e4f4785cf988af1f0816e737",
    "matrix/execution.json": "4c17fcf32f7f28d534700f6dbc1b1d74f5c5844c961a82404d194b399c76815b",
}


def _digest(obj):
    return sources.sha256(sources.json_bytes(obj))


def _members(continuation, matrix):
    roots = {"continuation": continuation, "matrix": matrix}
    for name, digest in MEMBERS.items():
        key, rest = name.split("/", 1)
        path = roots[key] / rest
        if path.resolve() != path or not path.is_file():
            raise ValueError(f"Missing or redirected historical file: {name}")
        raw = path.read_bytes()
        if sources.sha256(raw) != digest:
            raise ValueError(f"Historical transfer SHA-256 mismatch: {name}")
        yield raw


def _replay(source, continuation, original_controller, matrix_controller, matrix):
    """Use the frozen wrapper, which also runs PR 110 in the original 002 venv."""
    science = Path(legacy._git(source, "rev-parse", "--show-toplevel").decode().strip())

    def check_revisions():
        legacy._checkout(science, legacy.SCIENCE)
        legacy._checkout(original_controller, legacy.CONTINUATION)
        legacy._checkout(matrix_controller, MATRIX_COMMIT)
        legacy._file_digests(
            matrix_controller,
            MATRIX_COMMIT,
            [WRAPPER, "scripts/run_matrix_supplement.py"],
        )

    with ExitStack() as stack:
        for directory in (source, continuation, matrix):
            stack.enter_context(_locked(directory, exclusive=False))
        check_revisions()
        # Reject the wrong series before a potentially long historical replay.
        for _ in _members(continuation, matrix):
            pass
        env = os.environ.copy()
        for key in (
            "PYTHONHOME",
            "PYTHONPATH",
            "PYTHONSAFEPATH",
            "VIRTUAL_ENV",
            "UV_PROJECT",
            "UV_PROJECT_ENVIRONMENT",
            "NPY_DISABLE_CPU_FEATURES",
            "NPY_ENABLE_CPU_FEATURES",
            "JULIA_PROJECT",
            "JULIA_PYTHONCALL_EXE",
            "PYTHON_JULIACALL_PROJECT",
            "PYTHON_JULIACALL_EXE",
        ):
            env.pop(key, None)
        subprocess.run(
            [
                "bash",
                matrix_controller / WRAPPER,
                "verify",
                "--source",
                source,
                "--continuation",
                continuation,
                "--original-controller",
                original_controller,
                "--output",
                matrix,
            ],
            check=True,
            cwd=science,
            env=env,
            stdout=sys.stderr,
        )
        check_revisions()
        original, report, registration, bindings, execution = map(
            sources.read_json, _members(continuation, matrix)
        )
        plan = registration["plan"]
        if report["execution"] != execution or bindings["plan_sha256"] != _digest(plan):
            raise ValueError("Inconsistent matrix registration.")
        return original, report, plan, bindings


def _row(case, sigma, rho, indexed):
    """Repeat the audit CSV serialization without re-estimating any background."""
    cid, arrays = case["case_id"], case["arrays"]
    signal = arrays["signal"]
    row = {
        "case_id": cid,
        "sigma": sigma,
        "additional_information": pairing.additional_information(signal, rho),
        "power_ratio_205": float(np.mean(signal**2) / sigma**2),
    }
    for role in pairing.ROLES:
        row[role + "_sha256"] = sources.fingerprint(arrays[role])["sha256"]
    for arm in pairing.METHODS:
        primary = indexed[cid, "reference", arm]["primary"]
        row[arm] = primary["reason"] or primary["status"]
    return row


def _check_audit(rows):
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    if len(rows) != 80 or sources.sha256(stream.getvalue().encode()) != BLOCKS_SHA256:
        raise ValueError(
            "Reconstructed blocks.csv differs from the frozen pairing audit."
        )


def prepare(
    *,
    technical,
    source=None,
    continuation=None,
    original_controller=None,
    matrix_controller=None,
    matrix=None,
):
    """Return a deterministic manifest and the complete ordered cases, including failures."""
    paths = (source, continuation, original_controller, matrix_controller, matrix)
    if type(technical) is not bool or any((p is None) != technical for p in paths):
        raise ValueError("Supply all five historical paths for scientific runs only.")
    specs = {spec["id"]: spec for spec in inputs.case_specs(technical=technical)}
    common, _ = inputs.derive_common_inputs()
    full = grid.evaluation_times(common["main_time_s"])
    history = None
    if not technical:
        original, report, plan, bindings = _replay(*map(study._identity, paths))
        _, indexed = pairing.index_reports(
            original, report, plan, bindings, specs, common
        )
        history = {
            "scientific_commit": legacy.SCIENCE,
            "original_controller_commit": legacy.CONTINUATION,
            "matrix_controller_commit": MATRIX_COMMIT,
            "main_transfer_sha256": pairing.MAIN,
            "matrix_transfer_sha256": pairing.MATRIX,
            "members_sha256": dict(MEMBERS),
            "blocks_sha256": BLOCKS_SHA256,
        }
    manifest = {
        "technical": technical,
        "seed_table_sha256": inputs.SEEDS_SHA256,
        "late_grid_seed": grid.SEED,
        "history": history,
        "case_order": list(specs),
        "cases": {},
    }
    cases, rows = [], []
    for cid, spec in specs.items():
        signal = spec["signal_id"]
        sigma = SIGMA[signal]
        arrays = {
            **inputs.common_for_case(common, spec),
            **pairing.extended_arrays(spec, sigma),
            "full_time_s": full,
        }
        for array in arrays.values():
            array.flags.writeable = False
        short = None if technical else indexed[cid, "reference", "known_covariance"]
        case = {
            "case_id": cid,
            "signal": signal,
            "noise": spec["noise_model"],
            "seeds": list(spec["search_seeds"]),
            "arrays": arrays,
            "short": short,
        }
        manifest["cases"][cid] = {
            "noise_seed": spec["noise_seed"],
            "seeds": list(case["seeds"]),
            "sigma": sigma,
            "arrays": {k: sources.fingerprint(a) for k, a in arrays.items()},
            "short_sha256": None if technical else _digest(short),
        }
        cases.append(case)
        if not technical:
            rows.append(_row(case, sigma, spec["correlation"], indexed))
    if not technical:
        _check_audit(rows)
        verify_window_pairing.verify(report, plan, rows)
    return manifest, cases
