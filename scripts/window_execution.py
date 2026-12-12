"""Bind the preregistered window protocol and replay its K searches on Linux."""

import os
import sys
import time
from pathlib import Path

from matrix_supplement_source import _checkout, _git

from ringdown_sr import assessment_publication as publication
from ringdown_sr import assessment_sources as sources
from ringdown_sr import confirmed_profile as profile
from ringdown_sr import confirmed_search as search
from ringdown_sr import iteration_time as costs
from ringdown_sr import main_study as study

ROOT = Path(__file__).resolve().parents[1]
PLAN_COMMIT = "ab96ea54bacf808618c22e584dec73319b1d4ffc"


class WindowClock(publication.Deadline):
    """Check suspend separately even if the host also adjusts the real-time clock."""

    def __init__(self, seconds):
        super().__init__(seconds)
        self.offsets = self._offsets()

    @staticmethod
    def _offsets():
        before = time.monotonic()
        boot = time.clock_gettime(time.CLOCK_BOOTTIME)
        real = time.time()
        after = time.monotonic()
        if after - before > 1:
            raise ValueError("Clock check interrupted.")
        return boot - before, real - after

    def check(self):
        super().check()
        if any(
            abs(a - b) > 1 for a, b in zip(self.offsets, self._offsets(), strict=True)
        ):
            raise ValueError("Window run clock difference exceeds one second.")


def freeze(guard):
    """Bind the unmodified plan commit, local execution commit and controller sources."""
    if (
        sources.ROOT != ROOT
        or Path(sys.prefix).resolve() != (ROOT / ".venv").resolve()
        or len(os.sched_getaffinity(0)) != 1
        or os.environ.get("OPENBLAS_CORETYPE") != "Haswell"
        or any(
            os.environ.get(key) != "1"
            for key in (
                "OPENBLAS_NUM_THREADS",
                "OMP_NUM_THREADS",
                "MKL_NUM_THREADS",
                "NUMEXPR_NUM_THREADS",
            )
        )
    ):
        raise ValueError(
            "Use the locked checkout, single CPU and window thread settings."
        )
    head = _checkout(ROOT)
    _git(ROOT, "merge-base", "--is-ancestor", PLAN_COMMIT, head)
    software = search.freeze_software(guard)
    if software["software_commit"] != head:
        raise ValueError("Search and window controller commits differ.")
    inputs = study.inputs
    protocols = {
        profile.WINDOW_PLAN: profile.WINDOW_PLAN_SHA256,
        inputs.WIDTH_PLAN_PATH: inputs.WIDTH_PLAN_SHA256,
        inputs.PLAN_PATH: inputs.PLAN_SHA256,
        inputs.SEEDS_PATH: inputs.SEEDS_SHA256,
    }
    scripts = (
        _git(ROOT, "ls-tree", "-r", "--name-only", head, "scripts")
        .decode()
        .splitlines()
    )
    names = {name for name in scripts if name.endswith((".py", ".sh"))}
    if not {"scripts/run_window_comparison.py", "scripts/window_execution.py"} <= names:
        raise ValueError("Missing window controller at the execution commit.")
    hashes = {}
    for name in sorted(names | protocols.keys()):
        path = ROOT / name
        raw = guard.git_file(head, name)
        if path.resolve() != path or path.read_bytes() != raw:
            raise ValueError("Unbound window source: " + name)
        guard.add(path, raw)
        hashes[name] = sources.sha256(raw)
        if name in protocols and (
            protocols[name] != hashes[name] or raw != guard.git_file(PLAN_COMMIT, name)
        ):
            raise ValueError("Window protocol differs from its fixed revision: " + name)
    guard.callbacks.append(lambda: _checkout(ROOT, head))
    return {
        "plan_commit": PLAN_COMMIT,
        "software": software,
        "controller_sha256": hashes,
    }


def native(case):
    """Only these three arrays cross the search boundary."""
    arrays = case["arrays"]
    return search._arrays(
        arrays["time_s"], arrays["observed"], arrays["covariance_true"]
    )


def _check_extension(directory):
    # Julia can finish a fit despite a precompilation or extension error.
    # Such a session is not evidence for the locked PythonCall environment.
    with (directory / "worker.log").open("rb") as log:
        if any(
            b"Error during loading of extension SymbolicRegressionPythonCallExt" in line
            or b"Failed to precompile SymbolicRegressionPythonCallExt" in line
            for line in log
        ):
            raise ValueError(f"PythonCall extension failure in {directory}.")


def probe(directory, case, software, *, run, clock):
    """One ten-iteration technical member, with the same checks as a K package."""
    arrays = native(case)
    (seed,) = case["seeds"]
    fingerprints = search._fingerprints(arrays)
    if run:
        profile.prepare_window_width_member(
            directory, **arrays, seed=seed, technical=True
        )
        request, _, manifest = profile.verify_prepared(directory)
        search._check_provenance(manifest["provenance"], software)
        sources._same(
            manifest["input_fingerprints"], fingerprints, "Wrong technical K inputs."
        )
        if (
            request["format"] != profile.WINDOW_WIDTH_FORMAT
            or request["seed"] != seed
            or request["technical"] is not True
            or request["budget"]["niterations"] != 10
        ):
            raise ValueError("Unexpected technical window worker request.")
        clock.check()
        fresh = profile.run_member(
            directory,
            deadline=min(
                time.monotonic() + study.technical.WORKER_SECONDS,
                clock.started + clock.seconds,
            ),
        )
    record = profile.verify_member(directory)
    _check_extension(directory)
    if run:
        sources._same(record, fresh, "Technical worker replay differs.")
    expected = {
        "format": profile.WINDOW_WIDTH_FORMAT,
        "profile": search.PROFILE,
        "technical": True,
        "requested_iterations": 10,
        "status": "completed",
        "seed": seed,
        "input_fingerprints": fingerprints,
    }
    sources._same(
        {k: record.get(k) for k in expected},
        expected,
        "Technical window member differs from the planned K probe.",
    )
    search._check_provenance(record["provenance"], software)
    measured = costs.cost_totals([record])
    if (
        record["selected"] is None
        or not record["numerical_environment"]
        or any(x is None for x in measured.values())
        or measured["worker_wall_seconds"] >= study.technical.WORKER_SECONDS
    ):
        raise ValueError(
            "Missing technical candidate, environment or complete in-budget costs."
        )
    return {
        "costs": measured,
        "search_calls": 1,
        "status": "success",
        "reason": None,
        "candidate": record["selected"],
        "selected_index": record["selected_index"],
        "numerical_environment": record["numerical_environment"],
        "record_sha256": sources.sha256(sources.json_bytes(record)),
    }


def package(path, *, case, software, environment, run, clock):
    """Return the originally published choice, including withheld packages."""
    arrays = native(case)
    if run:
        search.run_confirmed_package(
            **arrays,
            output=path,
            seeds=case["seeds"],
            withhold_on_reference_width=True,
            window_width=True,
        )
    completion = path / "completion"
    inventory = completion / "raw_checksums.json"
    hashes = inventory.read_bytes()
    report = search.verify_confirmed_package(path)
    for member in range(1, 5):
        _check_extension(path / f"member-{member:02d}")
    raw = (completion / publication.REPORT).read_bytes()
    if raw != sources.json_bytes(report) or inventory.read_bytes() != hashes:
        raise ValueError("Published window package changed during replay.")
    expected = {
        "technical": False,
        "profile": search.PROFILE,
        "prediction_failure_policy": search.WIDTH_POLICY,
        "window_width": True,
        "seeds": case["seeds"],
        "search_calls": 4,
        "input_fingerprints": search._fingerprints(arrays),
        "software": software,
    }
    sources._same(
        {key: report.get(key) for key in expected},
        expected,
        "Wrong K package registration.",
    )
    status = report["package_status"]
    if report["numerical_environment"] is not None or status == "success":
        sources._same(
            report["numerical_environment"],
            environment,
            "Technical and scientific environments differ.",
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
            raise ValueError("Invalid selected window member.")
    elif status != "failed" or any(
        v is not None for v in (selected, candidate, member_path)
    ):
        raise ValueError("A failed window package cannot supply a candidate.")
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
