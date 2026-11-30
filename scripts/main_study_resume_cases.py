"""Run pinned v2 cases in append-only attempt directories and verify their evidence."""

import math
import os
import re
import stat
import tempfile
from pathlib import Path
from uuid import UUID

from main_study_resume_budget import Measurement, check_reservation, check_timing

from ringdown_sr import assessment_publication as publication
from ringdown_sr import assessment_sources as sources
from ringdown_sr import main_study as study

FORMAT = "ringdown-sr-main-study-case-attempt-1"
CLOCK = "ValueError: Unclassified worker failure or integrity violation."
SIGNALS = {
    f"InterruptedError: {operation} interrupted by signal {sig}"
    for operation in ("Main study", "Confirmed package", "Assessment")
    for sig in (2, 15)
} | {"KeyboardInterrupt: "}


def _boot_id():
    return str(UUID(Path("/proc/sys/kernel/random/boot_id").read_text().strip()))


def _digest(value):
    return sources.sha256(sources.json_bytes(value))


def _fsync(path):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def sync_tree(root):
    """Persist each regular file, then each containing directory, through root."""
    if root.absolute() != root.resolve() or not root.is_dir():
        raise ValueError("Expected a regular directory to persist.")
    for path in root.iterdir():
        mode = path.lstat().st_mode
        if stat.S_ISDIR(mode):
            sync_tree(path)
        elif stat.S_ISREG(mode):
            _fsync(path)
        else:
            raise ValueError(f"Cannot persist non-regular evidence: {path}")
    _fsync(root)


def sync_unsealed(directory):
    """Write-side barrier when a later receipt depends on a recovered attempt."""
    if (directory / "end.json").is_file():
        # An interruption may have occurred just after linking the durable seal.
        _fsync(directory)
    else:
        sync_tree(directory)
    _fsync(directory.parent)


def _names(directory):
    if directory.absolute() != directory.resolve() or not directory.is_dir():
        raise ValueError("Expected a regular continuation attempt directory.")
    return {entry.name for entry in directory.iterdir()}


def _attempt_dirs(attempts):
    names = _names(attempts)
    # Atomic rename installs the intent before a scientific operation may start.
    # A power loss can leave only an uninstalled intent or terminal receipt there.
    for name in names.copy():
        if name.startswith(".stage-"):
            stage = attempts / name
            if not _names(stage) <= {"intent.json", "end.json"} or any(
                p.is_symlink() or not p.is_file() for p in stage.iterdir()
            ):
                raise ValueError(
                    "Unexpected scientific files in an unpublished attempt."
                )
            names.remove(name)
    expected = [f"attempt-{i:06d}" for i in range(1, len(names) + 1)]
    if set(expected) != names:
        raise ValueError("Continuation attempt numbers have a gap or unknown entry.")
    return [attempts / name for name in expected]


def _intent(directory, case_id, number, registration, previous, guard):
    raw = study._json(directory / "intent.json", guard)
    boot = raw.get("boot_id")
    if not isinstance(boot, str) or str(UUID(boot)) != boot:
        raise ValueError("Invalid attempt boot identity.")
    reservation = raw.get("reserved_wall_seconds")
    check_reservation(reservation)
    expected = {
        "format": FORMAT,
        "number": number,
        "case_id": case_id,
        "boot_id": boot,
        "registration_sha256": registration,
        "previous_inventory_sha256": previous,
        "reserved_wall_seconds": reservation,
    }
    sources._same(raw, expected, "Continuation attempt order or registration differs.")
    return raw


def _validate_controller_cost(end, reservation, call):
    timing = end["controller_timing"]
    check_timing(timing)
    complete = end["error"] is None
    if timing["status"] != ("completed" if complete else "aborted"):
        raise ValueError("Attempt timing contradicts its terminal state.")
    if timing["wall_seconds"] > reservation:
        raise ValueError("Attempt exceeded its reserved wall time.")
    if call is not None:
        study._included_costs(timing, [call])
    if timing["cpu_measurement_complete"] != bool(
        complete and call and call["cpu_measurement_complete"]
    ):
        raise ValueError(
            "Attempt CPU completeness differs from the inclusive scientific call."
        )


def _partial_evidence(root, guard, *, clock=False):
    """Inspect all recorded errors before permitting a new operational attempt."""
    revoked_reports = [
        p.with_name(publication.REPORT)
        for p in root.rglob(publication.LOCK)
        if p.with_name(publication.REPORT).is_file()
    ]
    for path in (
        *root.rglob("run_state.json"),
        *root.rglob("assessment_failure.json"),
        *revoked_reports,
    ):
        state = study._json(path, guard)
        error = state.get("error")
        abnormal = state.get("status") in ("aborted", "failed") or error is not None
        if abnormal and error not in SIGNALS and not (clock and error == CLOCK):
            raise ValueError("Conflicting failure in a partial case: " + str(path))
    marked = {
        p.parent
        for name in (
            study.search.profile.WIDTH_MARKER,
            study.search.profile.WIDTH_FRONT,
        )
        for p in root.rglob(name)
    }
    for member in marked:
        # A preceding, fully released width member is permissible. A marker
        # alone can never be retried as though it were an ordinary interrupt.
        if (
            not (member / "outcome.json").is_file()
            or study.search.profile.verify_member(member)["status"]
            != study.search.profile.WIDTH_STATUS
        ):
            raise ValueError("Unfinished prediction-width diagnosis.")
    partial = []
    for path in sorted(root.glob("symbolic/*/member-*/metadata.json")):
        meta = study._json(path, guard)
        opath = path.with_name("outcome.json")
        outcome = study._json(opath, guard) if opath.is_file() else {}
        status = outcome.get("status")
        if opath.is_file() and status not in {
            "completed",
            "timeout",
            "fit_error",
            study.search.profile.WIDTH_STATUS,
        }:
            raise ValueError("Unclassified partial worker outcome.")
        if meta.get("phase") == "failed" and not isinstance(meta.get("error"), str):
            raise ValueError("Missing partial worker failure diagnosis.")
        if (
            not clock
            and path.parent not in marked
            and not meta.get("error")
            and path.with_name("member_checksums.json").is_file()
        ):
            # Already closed members can be replayed even though the case as a
            # whole is unusable. A stored integrity error must still block retry.
            study.search.profile.verify_member(path.parent)
        if err := meta.get("error"):
            if outcome:
                checked = study.search.profile.verify_member(path.parent)
                if checked["status"] not in {"fit_error", "timeout"}:
                    raise ValueError("Contradictory partial worker outcome.")
            elif err not in SIGNALS and not (
                clock
                and err.startswith(
                    "JuliaError: Native wall clock changed relative to the monotonic clock."
                )
            ):
                raise ValueError("Unclassified partial worker error: " + str(path))
        measures = {
            key: outcome.get(key)
            for key in ("worker_wall_seconds", "cpu_user_seconds", "cpu_system_seconds")
        }
        measures["fit_wall_seconds"] = meta.get("fit_wall_seconds")
        for value in measures.values():
            if value is not None and (
                type(value) not in (int, float) or not math.isfinite(value) or value < 0
            ):
                raise ValueError("Invalid observed partial worker cost.")
        if any(value is not None for value in measures.values()):
            partial.append(
                {"worker": path.parent.relative_to(root).as_posix(), **measures}
            )
    return partial


def _inspect(directory, prepared, gates, intent, guard):
    cid = intent["case_id"]
    root = directory / cid
    call_path = study._call_path(root)
    if not _names(directory) <= {"intent.json", cid, call_path.name, "end.json"}:
        raise ValueError("Unexpected continuation attempt inventory.")
    # Keep compact hashes across cases. Raw verification buffers need live only
    # until this case has been recomputed and matched to its original evidence.
    hashes = study._hold_tree(directory, guard)
    checked = publication.Consumption(guard.clock)
    end = study._json(directory / "end.json", checked) if "end.json" in hashes else None
    if end is not None:
        if set(end) != {"raw_files_sha256", "error", "controller_timing"} or end[
            "raw_files_sha256"
        ] != _digest({key: val for key, val in hashes.items() if key != "end.json"}):
            raise ValueError("Sealed attempt originals changed.")
        if end["error"] is not None and not isinstance(end["error"], str):
            raise ValueError("Invalid attempt terminal error.")
    call = study._json(call_path, checked) if call_path.name in hashes else None
    saved_error = end["error"] if end is not None else None
    if end is not None:
        _validate_controller_cost(end, intent["reserved_wall_seconds"], call)
    completed = None
    partial = []
    if call is not None and call.get("status") == "completed":
        if saved_error is not None:
            raise ValueError(
                "Attempt has contradictory completion and failure evidence."
            )
        report, call = study._verify_case(root, prepared, cid, gates, checked)
        completed = (
            root,
            {k: report[k] for k in ("case", "assessments", "search_calls")},
            call,
        )
        outcome = "completed"
        reason = None
    else:
        if end is not None and saved_error is None:
            raise ValueError("Completed attempt lost its case timing.")
        if call is not None:
            from main_study_resume_source import _aborted_call

            if not isinstance(call.get("error"), str):
                raise ValueError("Missing case-level abort reason.")
            _aborted_call(
                call_path,
                "case",
                prepared.cases[cid]["signal_id"],
                cid,
                [],
                checked,
                error=call["error"],
            )
            if saved_error is not None and saved_error != call["error"]:
                raise ValueError("Controller and scientific case errors differ.")
        reason = saved_error if call is None else call["error"]
        partial = _partial_evidence(root, checked, clock=reason == CLOCK)
        if reason == CLOCK:
            if call is None:
                raise ValueError("Clock abort lacks original case accounting.")
            from main_study_resume_source import validate_clock_abort

            validate_clock_abort(root, cid, prepared, checked, gates=gates)
            outcome = "clock_abort"
        elif reason in SIGNALS:
            outcome = "interrupted"
        elif reason is None and intent["boot_id"] != _boot_id():
            outcome = "unclean_shutdown"
            reason = "previous_boot_without_terminal_case_call"
        else:
            raise ValueError(
                f"Attempt cannot be retried without verified operational interruption: {directory.name}: {reason!r}"
            )
    checked.check()
    return completed, {
        "number": intent["number"],
        "case_id": cid,
        "case_path": root.relative_to(directory.parent.parent).as_posix(),
        "outcome": outcome,
        "reason": reason,
        "case_call": call,
        "partial_costs": partial,
        "reserved_wall_seconds": intent["reserved_wall_seconds"],
        "controller_timing": end["controller_timing"] if end is not None else None,
        "inventory_sha256": _digest(hashes),
    }


def inspect_cases(
    attempts,
    planned_ids,
    registration_sha256,
    prepared,
    gates,
    guard,
    *,
    second_signal_binding=None,
    budgets=None,
):
    """Read all existing attempts in fixed case order; do not create or repair files."""
    completed, entries = {}, []
    previous = None
    for number, directory in enumerate(_attempt_dirs(attempts), 1):
        if len(completed) >= len(planned_ids):
            raise ValueError("Continuation has attempts after its final case.")
        cid = planned_ids[len(completed)]
        bound = registration_sha256
        if (
            second_signal_binding is not None
            and prepared.cases[cid]["signal_id"] == study.SIGNALS[1]
        ):
            bound = second_signal_binding(cid)
        intent = _intent(directory, cid, number, bound, previous, guard)
        result, entry = _inspect(directory, prepared, gates, intent, guard)
        if budgets is not None:
            budgets.debit(prepared.cases[cid]["signal_id"], entry)
        if result is not None:
            completed[cid] = result
        entries.append(entry)
        previous = entry["inventory_sha256"]
    return completed, entries


def _seal(directory, error, started, *, expected=None, cpu_complete=False):
    # The pinned runner closes its files without fsync. Their data and directory
    # entries must reach disk before the receipt that authenticates them.
    if expected is None:
        sync_tree(directory)
    hashes = study._tree_hashes(directory)
    raw_digest = _digest(hashes)
    if expected is not None and raw_digest != expected:
        raise ValueError("Raw case evidence changed after replay.")
    with tempfile.TemporaryDirectory(prefix=".stage-", dir=directory.parent) as staging:
        terminal = Path(staging) / "end.json"
        end = {
            "raw_files_sha256": raw_digest,
            "error": error,
            "controller_timing": started.record(
                complete=error is None, cpu_complete=cpu_complete
            ),
        }
        study._write_exclusive(terminal, end)
        _fsync(terminal)
        os.link(terminal, directory / "end.json")
        _fsync(directory)
    return end, {**hashes, "end.json": _digest(end)}


def run_next(
    attempts,
    case_id,
    registration_sha256,
    prepared,
    gates,
    guard,
    *,
    number,
    previous_inventory_sha256=None,
    budgets=None,
    started=None,
):
    """Reserve and run exactly one new attempt; any exception stops this invocation."""
    if started is None:
        started = Measurement("case_attempt")
    directories = _attempt_dirs(attempts)
    if len(directories) + 1 != number or (previous_inventory_sha256 is None) != (
        number == 1
    ):
        raise ValueError("Fresh attempt slot disagrees with the verified sequence.")
    if directories:
        previous = directories[-1]
        sync_unsealed(previous)
        if _digest(study._tree_hashes(previous)) != previous_inventory_sha256:
            raise ValueError("Attempt predecessor changed before execution.")
    if case_id not in prepared.cases or not re.fullmatch(r"[a-zA-Z0-9_-]+", case_id):
        raise ValueError("Invalid continuation case.")
    sid = prepared.cases[case_id]["signal_id"]
    reservation = (
        budgets.reserve(sid)
        if budgets is not None
        else study.CASE_SECONDS + study.VERIFY_SECONDS
    )
    check_reservation(reservation)
    if started.elapsed + study.CASE_SECONDS > reservation:
        raise TimeoutError("Insufficient registered section time for a full case.")
    directory = attempts / f"attempt-{number:06d}"
    intent = {
        "format": FORMAT,
        "number": number,
        "case_id": case_id,
        "boot_id": _boot_id(),
        "registration_sha256": registration_sha256,
        "previous_inventory_sha256": previous_inventory_sha256,
        "reserved_wall_seconds": reservation,
    }
    with tempfile.TemporaryDirectory(prefix=".stage-", dir=attempts) as staging:
        stage = Path(staging)
        study._write_exclusive(stage / "intent.json", intent)
        _fsync(stage / "intent.json")
        _fsync(stage)
        stage.rename(directory)
        # Persist the attempt identity before entering the original scientific code.
        _fsync(attempts)
    science_returned = False
    try:
        if started.elapsed + study.CASE_SECONDS > reservation:
            raise TimeoutError("Insufficient registered section time for a full case.")
        study._run_case(prepared, case_id, gates, directory / case_id)
        science_returned = True
        sync_tree(directory)
        completed, entry = _inspect(
            directory, prepared, gates, intent, publication.Consumption(guard.clock)
        )
        if completed is None:
            raise ValueError("Fresh case returned without a verified completion.")
        end, sealed = _seal(
            directory,
            None,
            started,
            expected=entry["inventory_sha256"],
            cpu_complete=completed[2]["cpu_measurement_complete"],
        )
    except BaseException as exc:
        reason = f"{type(exc).__name__}: {exc}"
        if science_returned and reason in SIGNALS:
            # Native completion is still available for an independent replay.
            # An interrupted closeout cannot certify an ending time.
            raise
        if not (directory / "end.json").exists():
            study._retain_failure(
                exc,
                lambda: _seal(directory, reason, started),
                "continuation attempt seal",
            )
        raise
    _validate_controller_cost(end, reservation, completed[2])
    if sealed != study._hold_tree(directory, guard):
        raise ValueError("Sealed continuation evidence changed.")
    entry.update(
        controller_timing=end["controller_timing"], inventory_sha256=_digest(sealed)
    )
    if budgets is not None:
        budgets.debit(sid, entry)
    return *completed, entry
