"""Bind the H1 protocol and expose only y, t and the requested loss to PySR."""

import os
import time

import hanford_case_plan as design
import numpy as np
import window_execution as window
from matrix_supplement_source import _git

from ringdown_sr import assessment_publication as publication
from ringdown_sr import assessment_sources as sources
from ringdown_sr import confirmed_profile as profile
from ringdown_sr import confirmed_search as search
from ringdown_sr import iteration_time as costs
from ringdown_sr import main_study as study

ROOT = window.ROOT
PLAN_COMMIT = "f1ccddf4a1839df52c617fe2879395b6fd45e3e6"


def freeze(guard, execution_commit):
    """Reuse the locked runtime and evaluation grid, then bind the H1 inputs."""
    runtime = window.freeze(guard)
    head = runtime["software"]["software_commit"]
    if execution_commit is not None and execution_commit != head:
        raise ValueError("Wrong Hanford execution commit.")
    _git(ROOT, "merge-base", "--is-ancestor", PLAN_COMMIT, head)
    design.checked_schedule()
    hashes = runtime["controller_sha256"]
    for path in (design.PROTOCOL, design.PLAN):
        name = path.relative_to(ROOT).as_posix()
        raw = guard.git_file(PLAN_COMMIT, name)
        if (
            path.resolve() != path
            or path.read_bytes() != raw
            or guard.git_file(head, name) != raw
        ):
            raise ValueError("H1 input differs from its protocol commit.")
        guard.add(path, raw)
        hashes[name] = sources.sha256(raw)
    for name in (
        "run_hanford_case",
        "hanford_execution",
        "hanford_inputs",
        "hanford_assessment",
        "hanford_plots",
    ):
        if f"scripts/{name}.py" not in hashes:
            raise ValueError("Missing H1 controller source: " + name)
    simd = np.show_config(mode="dicts")["SIMD Extensions"]
    if set(simd["found"]) & {"X86_V4", "AVX512_ICL", "AVX512_SPR"}:
        raise ValueError("Use the H1 NumPy profile for exact E64 replay.")
    return {
        **runtime,
        "grid_plan_commit": runtime["plan_commit"],
        "plan_commit": PLAN_COMMIT,
        "numpy_simd": simd,
        "numpy_disabled_features": os.environ.get("NPY_DISABLE_CPU_FEATURES"),
    }


def native(case):
    """Exclude the injection, noise, reference estimates and assessment points."""
    arrays = case["arrays"]
    if (case["n"], case["arm"]) not in design.ORDER or arrays["time_s"].shape != (
        case["n"],
    ):
        raise ValueError("Unknown H1 window or loss.")
    covariance = arrays["covariance"] if case["arm"] == "E64" else None
    return search._arrays(arrays["time_s"], arrays["observed"], covariance)


def _require(record, expected):
    sources._same(
        {key: record[key] for key in expected},
        expected,
        "H1 worker or package differs from the preregistered inputs.",
    )


def probe(directory, case, software, *, run, clock):
    """Require one completed ten-iteration member per development cell."""
    arrays = native(case)
    (seed,) = case["seeds"]
    fingerprints = search._fingerprints(arrays)
    if run:
        profile.prepare_hanford_width_member(
            directory, **arrays, seed=seed, technical=True
        )
        request, _, manifest = profile.verify_prepared(directory)
        search._check_provenance(manifest["provenance"], software)
        sources._same(
            manifest["input_fingerprints"], fingerprints, "Wrong technical inputs."
        )
        _require(
            request,
            {"format": profile.HANFORD_WIDTH_FORMAT, "seed": seed, "technical": True},
        )
        if request["budget"]["niterations"] != 10:
            raise ValueError("Unexpected H1 technical budget.")
        clock.check()
        fresh = profile.run_member(
            directory,
            deadline=min(
                time.monotonic() + study.technical.WORKER_SECONDS,
                clock.started + clock.seconds,
            ),
        )
    record = profile.verify_member(directory)
    window._check_extension(directory)
    if run:
        sources._same(record, fresh, "H1 technical replay differs.")
    _require(
        record,
        {
            "format": profile.HANFORD_WIDTH_FORMAT,
            "profile": search.PROFILE,
            "technical": True,
            "requested_iterations": 10,
            "status": "completed",
            "seed": seed,
            "input_fingerprints": fingerprints,
        },
    )
    search._check_provenance(record["provenance"], software)
    totals = costs.cost_totals([record])
    if (
        record["selected"] is None
        or not record["numerical_environment"]
        or any(x is None for x in totals.values())
        or totals["worker_wall_seconds"] >= study.technical.WORKER_SECONDS
    ):
        raise ValueError("Missing H1 technical candidate, environment or costs.")
    return {
        "costs": totals,
        "search_calls": 1,
        "status": "success",
        "reason": None,
        "candidate": record["selected"],
        "selected_index": record["selected_index"],
        "numerical_environment": record["numerical_environment"],
        "record_sha256": sources.sha256(sources.json_bytes(record)),
    }


def package(path, *, case, software, environment, run, clock):
    """Replay all members and retain the original native selection or full failure."""
    arrays = native(case)
    if run:
        clock.check()
        search.run_confirmed_package(
            **arrays,
            output=path,
            seeds=case["seeds"],
            withhold_on_reference_width=True,
            hanford_width=True,
        )
    completion = path / "completion"
    inventory = completion / "raw_checksums.json"
    hashes = inventory.read_bytes()
    report = search.verify_confirmed_package(path)
    for member in range(1, 5):
        window._check_extension(path / f"member-{member:02d}")
    raw = (completion / publication.REPORT).read_bytes()
    if raw != sources.json_bytes(report) or inventory.read_bytes() != hashes:
        raise ValueError("Published H1 package changed during replay.")
    _require(
        report,
        {
            "technical": False,
            "profile": search.PROFILE,
            "prediction_failure_policy": search.WIDTH_POLICY,
            "hanford_width": True,
            "seeds": case["seeds"],
            "search_calls": 4,
            "input_fingerprints": search._fingerprints(arrays),
            "software": software,
        },
    )
    status = report["package_status"]
    if report["numerical_environment"] is not None or status == "success":
        sources._same(
            report["numerical_environment"],
            environment,
            "H1 numerical environments differ.",
        )
    selected = report["selected_member"]
    candidate = report["selected_candidate"]
    member_path = report["selected_candidate_path"]
    if status == "success":
        if (
            candidate is None
            or type(selected) is not int
            or not 0 <= selected < 4
            or member_path != f"member-{selected + 1:02d}/result.json"
            or report["reference_width_members"]
        ):
            raise ValueError("Invalid selected H1 member.")
    elif status != "failed" or any(
        v is not None for v in (selected, candidate, member_path)
    ):
        raise ValueError("A failed H1 package cannot supply a candidate.")
    clock.check()
    return {
        "costs": report["costs"],
        "search_calls": report["search_calls"],
        "status": status,
        "reason": None
        if status == "success"
        else report.get("failure_reason", "package_failed"),
        "reference_width_members": report["reference_width_members"],
        "selected_member": selected,
        "selected_candidate_path": member_path,
        "candidate": candidate,
        "report_sha256": sources.sha256(raw),
        "raw_checksums_sha256": sources.sha256(hashes),
        "member_statuses": [member["status"] for member in report["members"]],
    }
