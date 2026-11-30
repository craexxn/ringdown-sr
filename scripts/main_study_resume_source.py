"""Read the original, pinned Manjaro 002 evidence for a case-level continuation."""

import math

from ringdown_sr import assessment_publication as publication
from ringdown_sr import assessment_sources as sources
from ringdown_sr import confirmed_profile as profile
from ringdown_sr import confirmed_search as search
from ringdown_sr import main_study as study
from ringdown_sr.noise_pilot import _identity, _inventory

SOURCE_COMMIT = "b13a8eef308959bffcca4cf4ffa5cc11feebf781"
FAILED_CASE = "signal_200_4ms-ar1-15"
ORIGINAL_FIT_SECONDS = 219.58607583100093
# SHA-256 of json_bytes([[case_id, case_report_sha256], ...]) in run order.
# Original local read-only audit from 2026-11-30, before any suffix execution.
PREFIX_SHA256 = "273db3def3471816b7c1e0c2f876411be2b7cd3dafb9aa091dcf582847273e66"
WRAPPER_ERROR = "ValueError: Unclassified worker failure or integrity violation."
CLOCK_ERROR = "JuliaError: Native wall clock changed relative to the monotonic clock."


def _aborted_call(path, kind, signal_id, case_id, ids, guard, *, error=WRAPPER_ERROR):
    call = study._json(path, guard)
    costs = {}
    for key in ("wall_seconds", "cpu_user_seconds", "cpu_system_seconds"):
        value = call.get(key)
        if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
            raise ValueError("Invalid measured aborted-call cost: " + key)
        costs[key] = value
    sources._same(
        call,
        {
            "format": study.CALL_FORMAT,
            "kind": kind,
            "signal_id": signal_id,
            "case_id": case_id,
            "new_case_ids": list(ids),
            "status": "aborted",
            "scope": study.CALL_SCOPE,
            "cpu_scope": "self_plus_reaped_children",
            **costs,
            "source_report_sha256": None,
            "error": error,
            "cpu_measurement_complete": False,
        },
        "Aborted-call identity, scope or failure differs.",
    )
    return call


def _check_package_inputs(package, case, arm, prepared, guard):
    software = prepared.manifest["software"]
    declaration = study._json(package / "preparation.json", guard)
    actual = search._input_arrays(study._read(package / "inputs.npz", guard))
    search._check_preparation(declaration, software, actual, guard)
    expected = study.inputs.arm_arrays(prepared, case, arm)
    expected = search._arrays(
        expected["time_s"], expected["observed"], expected.get("covariance")
    )
    if (
        declaration["technical"]
        or declaration["software"] != software
        or declaration["seeds"] != case.spec["search_seeds"]
        or declaration.get("prediction_failure_policy") != search.WIDTH_POLICY
    ):
        raise ValueError("Aborted package differs from its registered v2 slot.")
    sources._same(
        declaration["input_fingerprints"],
        search._fingerprints(expected),
        "Aborted package has wrong registered inputs.",
    )
    sources._same(
        study._json(package / "prepared_bindings.json", guard),
        {
            name: sources.sha256(raw)
            for name, raw in search._prepared_files(package).items()
        },
        "Aborted package prepared bindings differ.",
    )
    return declaration


def _check_worker(worker, request, manifest, guard):
    metadata = study._json(worker / "metadata.json", guard)
    profile._verify_origin(
        metadata,
        profile.read(worker, "metadata_initial.json"),
        manifest,
        completed=False,
    )
    if (
        metadata.get("phase") != "failed"
        or metadata.get("failed_during") != "replay"
        or str(metadata.get("error", "")).split("\n", 1)[0] != CLOCK_ERROR
        or "SearchBudgetClock.jl:90" not in metadata["error"]
    ):
        raise ValueError(
            "The failed worker does not document the pinned native clock error."
        )
    log = study._read(worker / "worker.log", guard)
    if CLOCK_ERROR.encode() not in log or b"SearchBudgetClock.jl:90" not in log:
        raise ValueError("The worker log does not corroborate the clock failure.")
    forbidden = [
        "search_clock.json",
        "native_verification.json",
        "backend_options.json",
        "search_state.jls",
        "search_options.jls",
        "result.json",
        "outcome.json",
        "checksums.json",
        "member_checksums.json",
        profile.WIDTH_MARKER,
        profile.WIDTH_FRONT,
    ]
    if any((worker / name).exists() for name in forbidden):
        raise ValueError("Clock-aborted worker has later or contradictory output.")
    sources._same(
        study._json(worker / "search_invocation.json", guard),
        profile.native.invocation_record(request["budget"]["niterations"]),
        "Wrong original native invocation.",
    )
    runtime = study._json(worker / "native_runtime.json", guard)
    profile.native.validate_runtime(runtime)
    environment = profile.numerical_environment(metadata, runtime, completed=False)
    sources._same(
        study._json(worker / "backend_sources.json", guard),
        profile.native.configuration()["reviewed_backend_sources"],
        "Changed native backend sources.",
    )
    fit = metadata.get("fit_wall_seconds")
    if type(fit) is not float or not math.isfinite(fit) or fit < 0:
        raise ValueError("Missing original interrupted fit time.")
    return {
        "numerical_environment": environment,
        "costs": {"adapter_call_wall_seconds": fit},
    }


def validate_clock_abort(case_root, case_id, prepared, guard, *, gates):
    """Bind a failed whole case to the unique original clock failure before retry."""
    case_root = _identity(case_root)
    hashes = study._hold_tree(case_root, guard)
    # Keep a compact whole-tree witness in the caller's long-lived guard.
    local = publication.Consumption(guard.clock)
    case = study.inputs.read_case(prepared, case_id, local)
    signal_id = case.spec["signal_id"]
    sources._same(
        study._json(case_root / "run_state.json", local),
        {
            "status": "aborted",
            "case": case_id,
            "signal_id": signal_id,
            "error": WRAPPER_ERROR,
        },
        "Wrong or unclassified interrupted case state.",
    )
    case_call = _aborted_call(
        study._call_path(case_root), "case", signal_id, case_id, [], guard
    )
    _inventory(case_root, {"run_state.json", "symbolic"}, local)
    order = [
        arm
        for arm in study._arm_order(prepared, case_id)
        if case.record["arm_status"][arm] == "ready"
    ]
    symbolic = _identity(case_root / "symbolic")
    present = {path.name for path in symbolic.iterdir()}
    if not present or present != set(order[: len(present)]):
        raise ValueError(
            "Interrupted arm trees differ from the registered execution order."
        )
    started = []
    for arm in order[: len(present) - 1]:
        package, _, _ = study._package(case_root, prepared, case, arm, local)
        started.append(package)
    arm = order[len(present) - 1]
    package = symbolic / arm
    state = study._json(package / "run_state.json", local)
    members = state.get("members", [])
    if "running" not in members:
        raise ValueError("Missing active worker in the aborted package.")
    index = members.index("running")
    if index >= 4 or members != ["finished"] * index + ["running"] + ["planned"] * (
        3 - index
    ):
        raise ValueError(
            "Ambiguous or noncontiguous member states in clock-aborted package."
        )
    sources._same(
        state,
        {"status": "aborted", "members": members, "error": WRAPPER_ERROR},
        "Wrong aborted package state.",
    )
    release = package / "completion"
    _inventory(
        release,
        {publication.REPORT, publication.LOCK, "assessment_failure.json"},
        local,
    )
    _inventory(
        package,
        {
            "preparation.json",
            "inputs.npz",
            "prepared_bindings.json",
            "run_state.json",
            "completion",
            *(search._directory(package, i).name for i in range(4)),
        },
        local,
    )
    failure = {
        "format": "ringdown-sr-assessment-publication-1",
        "status": "failed",
        "release": "locked",
        "series": [],
        "groups": [],
        "error": WRAPPER_ERROR,
        "cleanup_errors": [],
        "deferred_signals": [],
    }
    for name in (publication.REPORT, "assessment_failure.json"):
        sources._same(
            study._json(release / name, local),
            failure,
            "Clock failure must match a cleanly revoked package publication.",
        )
    declaration = _check_package_inputs(package, case, arm, prepared, local)
    for i, seed in enumerate(declaration["seeds"]):
        worker = search._directory(package, i)
        request, _, manifest = profile.verify_prepared(worker)
        if (
            request["technical"]
            or request["format"] != profile.MAIN_WIDTH_FORMAT
            or request["seed"] != seed
            or manifest["provenance"] != declaration["provenance"]
            or manifest["input_fingerprints"] != declaration["input_fingerprints"]
        ):
            raise ValueError("Original member differs from its registered v2 slot.")
        if i < index:
            started.append(profile.verify_member(worker))
        elif i == index:
            failed = _check_worker(worker, request, manifest, local)
            started.append(failed)
        else:
            _inventory(
                worker,
                {*profile.PREPARED_FILES, "prepared.json", "metadata.json"},
                local,
            )
            if study._read(worker / "metadata.json", local) != study._read(
                worker / "metadata_initial.json", local
            ):
                raise ValueError("A planned worker was already started.")
    for record in started:
        if record["numerical_environment"] is not None:
            sources._same(
                record["numerical_environment"],
                gates["numerical_environment"],
                "Clock-aborted case differs from its verified technical environment.",
            )
    study._included_costs(case_call, started, package=True)
    local.check()
    return {
        "case_id": case_id,
        "arm": arm,
        "member": index + 1,
        "case_tree_sha256": sources.sha256(sources.json_bytes(hashes)),
        "case_call": case_call,
        "fit_wall_seconds": failed["costs"]["adapter_call_wall_seconds"],
    }


def load_source(root, guard):
    """Verify all 24 original cases and bind the nonselective 002 retry at AR1-15."""
    root = _identity(root)
    prepared = study.inputs.verify_inputs(root / "inputs", guard)
    study._scientific(prepared)
    if prepared.manifest["software"]["software_commit"] != SOURCE_COMMIT:
        raise ValueError(
            "Continuation requires the original pinned study execution commit."
        )
    gates = study._gates(prepared, root / "technical", guard)
    signal_id, second = study.SIGNALS
    section = _identity(root / signal_id)
    ids = study._section_ids(prepared, signal_id)
    prefix = ids[:24]
    if len(ids) != 40 or ids[24] != FAILED_CASE:
        raise ValueError("Changed registered 002 case sequence.")
    workflow = study._json(root / "workflow_state.json", guard)
    if (
        workflow.get("software_commit") != SOURCE_COMMIT
        or workflow.get("status") != "aborted"
    ):
        raise ValueError("Expected the aborted original v2 workflow.")

    def second_not_started():
        for path in (root / second, study._call_path(root / second)):
            if path.exists() or path.is_symlink():
                raise ValueError(
                    "The second original signal section has already been started."
                )

    second_not_started()
    guard.callbacks.append(second_not_started)
    _inventory(section, {"run_state.json", "registration.json", "cases"}, guard)
    _inventory(
        section / "cases",
        {name for cid in [*prefix, FAILED_CASE] for name in (cid, cid + "-call.json")},
        guard,
    )
    tree = study._hold_tree(section, guard)
    registration = study._registration(prepared, signal_id, gates, None)
    sources._same(
        study._json(section / "registration.json", guard),
        registration,
        "Changed section registration.",
    )
    original = study._state(signal_id, ids, "planned")
    for entry in original["cases"][:24]:
        entry["status"] = "completed"
    original["cases"][24]["status"] = "running"
    original.update(status="aborted", current_case=FAILED_CASE, error=WRAPPER_ERROR)
    sources._same(
        study._json(section / "run_state.json", guard),
        original,
        "Changed aborted section state or prefix.",
    )
    section_call = _aborted_call(
        study._call_path(section), "section", signal_id, None, prefix, guard
    )
    failed = validate_clock_abort(
        section / "cases" / FAILED_CASE, FAILED_CASE, prepared, guard, gates=gates
    )
    if (failed["arm"], failed["member"], failed["fit_wall_seconds"]) != (
        "estimated_64s",
        2,
        ORIGINAL_FIT_SECONDS,
    ):
        raise ValueError("Clock incident differs from the observed 002 worker.")
    hashes = {}
    calls = {}
    for i, cid in enumerate(prefix, 1):
        print(f"[{i:02d}/24] Ursprünglichen Fall {cid} lesend prüfen", flush=True)
        local = publication.Consumption(guard.clock)
        _, timing = study._verify_case(
            section / "cases" / cid, prepared, cid, gates, local
        )
        local.check()
        hashes[cid] = timing["source_report_sha256"]
        calls[cid] = timing
    digest = sources.sha256(sources.json_bytes(list(hashes.items())))
    if digest != PREFIX_SHA256:
        raise ValueError(
            "The 24 source reports differ from the independent 002 prefix audit."
        )
    study._included_costs(section_call, [*calls.values(), failed["case_call"]])
    guard.check()
    return (
        prepared,
        gates,
        {
            "signal_id": signal_id,
            "completed_case_ids": prefix,
            "failed_case_id": FAILED_CASE,
            "case_report_sha256": hashes,
            "case_call_costs": calls,
            "aborted_section_call": section_call,
            "aborted_case_call": failed["case_call"],
            "failed_worker": f"symbolic/{failed['arm']}/member-{failed['member']:02d}",
            "failed_case_tree_sha256": failed["case_tree_sha256"],
            "prefix_report_set_sha256": digest,
            "preparation_sha256": study._binding(prepared),
            "registration_sha256": sources.sha256(sources.json_bytes(registration)),
            "technical_report_sha256": gates["technical_report_sha256"],
            "original_section_tree_sha256": sources.sha256(sources.json_bytes(tree)),
        },
    )
