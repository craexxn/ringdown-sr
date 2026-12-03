"""Execute and replay supplementary scientific slots with the pinned v2 search."""

from pathlib import Path

import numpy as np

from ringdown_sr import assessment_publication as publication
from ringdown_sr import assessment_sources as sources
from ringdown_sr import confirmed_search as search
from ringdown_sr import main_study as study
from ringdown_sr import main_study_assessment as assessment

FORMAT = "ringdown-sr-matrix-supplement-assessment-1"
DURATIONS = {"estimated_64s": 64, "estimated_512s": 512, "estimated_4096s": 4096}


def _check_inputs(prepared, case, condition, arrays, estimator):
    sources._same(
        case.spec,
        prepared.cases.get(case.spec["id"]),
        "Supplementary package refers to a different registered block.",
    )
    if condition not in ("ordinary", "known_covariance", *DURATIONS):
        raise ValueError("Unknown supplementary condition.")
    duration = DURATIONS.get(condition)
    if duration is not None and (
        estimator["background_prefix"]["sample_start"] != 0
        or estimator["background_prefix"]["sample_stop"]
        != duration * study.inputs.SAMPLE_RATE
    ):
        raise ValueError("Covariance prefix differs from its supplementary condition.")
    ready = estimator["status"] == "ready"
    if not ready and (
        duration is None
        or estimator["status"] != "not_run"
        or estimator["reason"] != "covariance_estimation_failed"
    ):
        raise ValueError("Only a documented estimation failure can prevent execution.")
    if ready and estimator["reason"] is not None:
        raise ValueError("Ready supplementary condition has a contradictory failure.")
    matrix = arrays["covariance"]
    if (matrix is None) != (condition == "ordinary" or not ready):
        raise ValueError("Supplementary covariance presence disagrees with its slot.")
    if matrix is not None:
        original = arrays[
            "covariance_true" if duration is None else "covariance_estimated"
        ]
        if original is None or sources.fingerprint(matrix) != sources.fingerprint(
            original
        ):
            raise ValueError("Search covariance differs from the declared estimator.")
    return ready


def _checked_package(path, prepared, case, arrays, gates, run):
    native = search._arrays(arrays["time_s"], arrays["observed"], arrays["covariance"])
    if run:
        if path.exists():
            raise ValueError("A fresh supplementary package needs a new path.")
        search.run_confirmed_package(
            native["time_s"],
            native["observed"],
            covariance=native.get("covariance"),
            output=path,
            seeds=case.spec["search_seeds"],
            withhold_on_reference_width=True,
        )
    completion = path / "completion"
    inventory = completion / "raw_checksums.json"
    checksums = inventory.read_bytes()
    report = search.verify_confirmed_package(path)
    raw = (completion / publication.REPORT).read_bytes()
    if raw != sources.json_bytes(report) or inventory.read_bytes() != checksums:
        raise ValueError("Supplementary package publication changed during replay.")
    if (
        report["technical"] is not False
        or report["profile"] != search.PROFILE
        or report["prediction_failure_policy"] != search.WIDTH_POLICY
        or report["seeds"] != case.spec["search_seeds"]
        or report["search_calls"] != 4
    ):
        raise ValueError("Verified package differs from the scientific v2 search slot.")
    sources._same(
        report["software"],
        prepared.manifest["software"],
        "Supplementary package software differs from the original execution.",
    )
    sources._same(
        report["input_fingerprints"],
        search._fingerprints(native),
        "Supplementary package inputs differ from the bound observation or covariance.",
    )
    # The pinned verifier permits a missing environment only if the original
    # workers failed before recording their numerical environment.
    if (
        report["numerical_environment"] is not None
        or report["package_status"] == "success"
    ):
        sources._same(
            report["numerical_environment"],
            gates["numerical_environment"],
            "Supplementary package differs from the technical numerical environment.",
        )
    return report, sources.sha256(raw), sources.sha256(checksums)


def _scientific_fields(candidate, arrays, amplitude, reason):
    references, observed, objective = assessment._inputs(arrays)
    errors = {role: assessment._unavailable(reason) for role in assessment.ROLES}
    diagnostics = {
        key: {"status": "not_available", "reason": reason, "value": None}
        for key in ("ordinary_mse", "q_true_per_sample")
    }
    proof = {
        key: {"status": "not_assessed"}
        for key in (
            "algebraic_identity",
            "domain",
            "original_family",
            "continuous_extension",
            "remainder",
            "new_parameter_match",
            "physical_identification",
        )
    }
    topology = None
    if candidate is not None:
        predictions = assessment.prediction_by_role(candidate, arrays)
        errors = {
            role: assessment.curve_metrics(
                predictions[role]["prediction"],
                reference["truth"],
                amplitude,
                reason=predictions[role]["reason"],
            )
            for role, reference in references.items()
        }
        with np.errstate(over="ignore", invalid="ignore"):
            residual = predictions["training"]["prediction"] - observed
        diagnostics = {
            "ordinary_mse": assessment.pilot._scalar_diagnostic(
                assessment.mean_squared_error, residual
            ),
            "q_true_per_sample": assessment.pilot._scalar_diagnostic(
                objective.mean_squared, residual
            ),
        }
        proof = {
            **sources.read_json(
                sources.json_bytes(
                    assessment.assess_structure(
                        candidate["tree"], assessment.MAIN_INTERVAL
                    )
                )
            ),
            "physical_identification": {"status": "not_assessed"},
        }
        topology = assessment.topology_descriptor(candidate["tree"])
    endpoint = errors["main"]
    return {
        "primary_endpoint": assessment.PRIMARY_ENDPOINT,
        "primary": {
            "status": "available"
            if endpoint["relative_l2"] is not None
            else "not_available",
            "reason": endpoint["relative_l2_reason"],
            "value": endpoint["relative_l2"],
        },
        "errors": errors,
        "diagnostics": diagnostics,
        "prediction_evaluation": {
            "training": "verified_native_selected_prediction",
            **{
                role: "original_binary_tree_float64_python"
                for role in assessment.ROLES[1:]
            },
            "purpose": "post_selection_only",
        },
        "reference_binding": {
            role: {key: sources.fingerprint(value) for key, value in reference.items()}
            for role, reference in references.items()
        },
        "supplemental": proof,
        "topology_descriptor": topology,
    }


def evaluate(path, prepared, case, condition, arrays, estimator, gates, *, run=False):
    """Run at most one new package; verification reads immutable worker evidence."""
    path = Path(path).absolute()
    if type(run) is not bool:
        raise ValueError("Supplementary search execution must be explicitly boolean.")
    if path != path.resolve():
        raise ValueError("Expected supplementary package path without symbolic links.")
    if not gates.get("numerical_environment"):
        raise ValueError("Missing bound technical numerical environment.")
    ready = _check_inputs(prepared, case, condition, arrays, estimator)
    candidate = selected = member_path = digest = inventory_digest = None
    width_members = []
    if ready:
        report, digest, inventory_digest = _checked_package(
            path, prepared, case, arrays, gates, run
        )
        selected = report["selected_member"]
        member_path = report["selected_candidate_path"]
        candidate = report["selected_candidate"]
        status = report["package_status"]
        if status == "success":
            if candidate is None or type(selected) is not int or not 0 <= selected < 4:
                raise ValueError(
                    "Successful supplementary package lacks its selected member."
                )
            if member_path != f"member-{selected + 1:02d}/result.json":
                raise ValueError(
                    "Supplementary candidate path differs from selected member."
                )
        elif status != "failed" or any(
            value is not None for value in (candidate, selected, member_path)
        ):
            raise ValueError(
                "Expected failed supplementary package without a selection."
            )
        reason = (
            None
            if status == "success"
            else report.get("failure_reason", "package_failed")
        )
        costs = assessment.followup._costs(report)
        width_members = report["reference_width_members"]
    else:
        if path.exists() or path.is_symlink():
            raise ValueError(
                "Unavailable supplementary arm contains package artifacts."
            )
        status, reason = "not_run", estimator["reason"]
        costs = dict.fromkeys(study.COST_FIELDS, 0.0)
    amplitude = abs(case.spec["signal"]["amplitude"])
    return {
        "format": FORMAT,
        "source_identity": {
            "signal_id": case.spec["signal_id"],
            "case_id": case.spec["id"],
            "model": case.spec["noise_model"],
            "block": case.spec["block"],
            "condition": condition,
            "grid": "uniform",
            "package_sha256": digest,
            "input_sha256": study._input_hash(arrays),
            "selected_member_path": member_path,
        },
        "raw_checksums_sha256": inventory_digest,
        "estimator": estimator,
        "status": status,
        "reason": reason,
        "reference_width_members": width_members,
        "original_candidate": candidate,
        "selected_member": selected,
        "planned_members": 4,
        "search_calls": 4 if ready else 0,
        "costs": costs,
        "amplitude": amplitude,
        "background_duration_seconds": DURATIONS.get(condition),
        **_scientific_fields(candidate, arrays, amplitude, reason),
    }
