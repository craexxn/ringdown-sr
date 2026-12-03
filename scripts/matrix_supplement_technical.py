"""Run four pinned ten-iteration E512 probes and replay their original evidence."""

import os
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path

import numpy as np
from main_study_resume_cases import _fsync, sync_tree
from matrix_supplement_inputs import derive
from matrix_supplement_plan import LEVELS, SCIENCE_COMMIT
from run_main_study_resume import _locked

from ringdown_sr import assessment_publication as publication
from ringdown_sr import assessment_sources as sources
from ringdown_sr import confirmed_profile as profile
from ringdown_sr import confirmed_search as search
from ringdown_sr import global_restarts as restarts
from ringdown_sr import iteration_time as costs
from ringdown_sr import main_study as study

FORMAT = "ringdown-sr-matrix-supplement-technical-1"
ATTEMPT_PREFIX = ".technical-attempt-"


def _digest(document):
    return sources.sha256(sources.json_bytes(document))


def _slots(source, plan, gates, guard):
    prepared = study.inputs.verify_inputs(source / "technical/inputs", guard)
    software = prepared.manifest["software"]
    if software["software_commit"] != SCIENCE_COMMIT:
        raise ValueError(
            "Supplementary technical inputs require the original scientific commit."
        )
    sources._same(
        study._gates(prepared, source / "technical", guard),
        gates,
        "Supplementary source differs from the original technical gate.",
    )
    slots = {}
    for case in study.technical._cases(prepared, guard):
        signal = case.spec["signal_id"]
        levels = plan["signals"][signal]["levels"]
        if set(levels) != set(LEVELS):
            raise ValueError("Unexpected supplementary power levels.")
        for level in LEVELS:
            sigma = levels[level]["sigma"]
            arms = derive(prepared, case, sigma, (512,), clock=guard.clock)
            arrays, info = arms["estimated_512s"]
            if (
                info["status"] != "ready"
                or info["reason"] is not None
                or arrays["covariance"] is None
                or info["target_sigma_hex"] != float(sigma).hex()
                or info["background_prefix"]["sample_start"] != 0
                or info["background_prefix"]["sample_stop"]
                != 512 * study.inputs.SAMPLE_RATE
                or not np.array_equal(arrays["time_s"], np.arange(103) / 4096)
            ):
                raise ValueError(
                    "Every technical probe requires its bound N103 E512 inputs."
                )
            native = search._arrays(
                arrays["time_s"], arrays["observed"], arrays["covariance"]
            )
            slots[f"{signal}/{level}"] = (
                native,
                {
                    "case_id": case.spec["id"],
                    "seed": case.spec["search_seeds"][0],
                    "sigma_hex": float(sigma).hex(),
                    "estimator_sha256": _digest(info),
                    "input_fingerprints": search._fingerprints(native),
                },
            )
    guard.check()
    return slots, software


def _run(root, slots, software, guard):
    for key, (arrays, slot) in slots.items():
        member = root / "workers" / key
        profile.prepare_main_width_member(
            member, **arrays, seed=slot["seed"], technical=True
        )
        request, _, manifest = profile.verify_prepared(member)
        if (
            request["format"] != profile.MAIN_WIDTH_FORMAT
            or request["seed"] != slot["seed"]
            or request["technical"] is not True
            or request["budget"]["niterations"] != 10
        ):
            raise ValueError("Technical worker preparation differs from its slot.")
        search._check_provenance(manifest["provenance"], software)
        sources._same(
            manifest["input_fingerprints"],
            slot["input_fingerprints"],
            "Wrong prepared technical arrays.",
        )
        restarts.freeze_files(guard, member, profile.prepared_files(member))
    for key in slots:
        guard.check()
        profile.run_member(
            root / "workers" / key,
            deadline=min(
                time.monotonic() + study.technical.WORKER_SECONDS,
                guard.clock.started + guard.clock.seconds,
            ),
        )
        study._hold_tree(root / "workers" / key, guard)


def _receipt(root, slots, software, gates, plan, guard):
    workers = root / "workers"
    if {p.name for p in workers.iterdir()} != set(study.SIGNALS) or any(
        {p.name for p in (workers / s).iterdir()} != set(LEVELS) for s in study.SIGNALS
    ):
        raise ValueError("Supplementary technical worker inventory differs.")
    hashes = study._hold_tree(workers, guard)
    members = {}
    for key, (_, slot) in slots.items():
        record = profile.verify_member(workers / key)
        expected = {
            "format": profile.MAIN_WIDTH_FORMAT,
            "profile": profile.PROFILE,
            "technical": True,
            "requested_iterations": 10,
            "status": "completed",
            "seed": slot["seed"],
            "input_fingerprints": slot["input_fingerprints"],
            "numerical_environment": gates["numerical_environment"],
        }
        sources._same(
            {name: record.get(name) for name in expected},
            expected,
            "Technical member differs from the registered seed, budget, environment or inputs.",
        )
        search._check_provenance(record["provenance"], software)
        measured = costs.cost_totals([record])
        if (
            set(record["costs"]) != set(costs.COST_FIELDS)
            or any(v is None for v in measured.values())
            or measured["worker_wall_seconds"] >= study.technical.WORKER_SECONDS
        ):
            raise ValueError(
                "Technical member exceeds its wall limit or lacks measured costs."
            )
        members[key] = {**slot, "record_sha256": _digest(record), "costs": measured}
    guard.check()
    return {
        "format": FORMAT,
        "status": "completed",
        "technical": True,
        "scientific_success_assessed": False,
        "plan_sha256": _digest(plan),
        "original_technical_gate": gates,
        "original_software_sha256": _digest(software),
        "prediction_failure_policy": search.WIDTH_POLICY,
        "niterations": 10,
        "search_calls": len(members),
        "workers_sha256": _digest(hashes),
        "members": members,
    }


@contextmanager
def _attempt(parent):
    root = Path(tempfile.mkdtemp(prefix=ATTEMPT_PREFIX, dir=parent))
    try:
        # A crash during a native search must leave a durable reservation.
        _fsync(parent)
        yield root
    except BaseException as error:
        if root.exists():
            error.add_note(f"Technical attempt retained for diagnosis: {root}")
        raise


def preflight(source, output, plan, gates, *, verify_only=False):
    """Verify an existing gate read-only, or atomically publish four successful new probes."""
    source, output = Path(source).absolute(), Path(output).absolute()
    if (
        source != source.resolve()
        or output != output.resolve()
        or source.is_relative_to(output)
        or output.is_relative_to(source)
    ):
        raise ValueError("Expected separate regular source and technical output paths.")
    limit = (
        study.technical.VERIFY_SECONDS if verify_only else study.technical.TOTAL_SECONDS
    )
    guard = publication.Consumption(publication.Deadline(limit))
    with _locked(source / "technical", exclusive=not verify_only):
        attempts = sorted(
            str(p) for p in output.parent.iterdir() if p.name.startswith(ATTEMPT_PREFIX)
        )
        if attempts:
            raise ValueError(
                "Unresolved technical attempt evidence; inspect the retained paths "
                "before retrying: " + ", ".join(attempts)
            )
        existing = output.exists()
        if verify_only and not existing:
            raise ValueError("Missing supplementary technical preflight.")
        slots, software = _slots(source, plan, gates, guard)
        if existing:
            if not output.is_dir() or {p.name for p in output.iterdir()} != {
                "workers",
                "receipt.json",
            }:
                raise ValueError("Incomplete supplementary technical preflight.")
            receipt = _receipt(output, slots, software, gates, plan, guard)
            if study._read(output / "receipt.json", guard) != sources.json_bytes(
                receipt
            ):
                raise ValueError("Technical receipt differs from replay.")
            guard.check()
            if not verify_only:
                # The previous invocation may have been interrupted just after rename.
                _fsync(output.parent)
            return receipt
        publication.validate_output(output)
        with _attempt(output.parent) as root, guard.clock.active():
            _run(root, slots, software, guard)
            receipt = _receipt(root, slots, software, gates, plan, guard)
            study._write_exclusive(root / "receipt.json", receipt)
            sync_tree(root)
            guard.check()
            if {p.name for p in root.iterdir()} != {"workers", "receipt.json"} or (
                (root / "receipt.json").read_bytes() != sources.json_bytes(receipt)
            ):
                raise ValueError("Technical publication changed before release.")
            os.rename(root, output)
            _fsync(output.parent)
        return receipt
