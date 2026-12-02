"""Persist and replay serial, append-only supplementary package attempts on Linux."""

import os
import re
import tempfile
from pathlib import Path
from uuid import UUID

from main_study_resume_budget import Measurement, check_timing
from main_study_resume_cases import (
    SIGNALS,
    _attempt_dirs,
    _boot_id,
    _digest,
    _fsync,
    _names,
    _partial_evidence,
    sync_tree,
    sync_unsealed,
)

from ringdown_sr import assessment_publication as publication
from ringdown_sr import assessment_sources as sources
from ringdown_sr import main_study as study

FORMAT = "ringdown-sr-matrix-supplement-attempt-1"
SCOPE = "supplement_package_attempt"


def _mkdir(path):
    if not path.is_dir():
        _mkdir(path.parent)
        path.mkdir()
        _fsync(path.parent)


def _inventory(attempt):
    """Include directory names so an empty original cannot silently disappear."""
    files = study._tree_hashes(attempt)
    terminal = files.pop("end.json", None)
    directories = sorted(
        str(p.relative_to(attempt)) for p in attempt.rglob("*") if p.is_dir()
    )
    raw = _digest({"files": files, "directories": directories})
    return raw, _digest({"raw_sha256": raw, "end_sha256": terminal})


def _install(attempts, number, intent):
    with tempfile.TemporaryDirectory(dir=attempts, prefix=".stage-") as stage:
        temporary = Path(stage)
        study._write_exclusive(temporary / "intent.json", intent)
        _fsync(temporary / "intent.json")
        _fsync(temporary)
        attempt = attempts / f"attempt-{number:06d}"
        temporary.rename(attempt)
        _fsync(attempts)
    return attempt


def _seal(attempt, outcome, reason, assessment, *, measured=None):
    sync_tree(attempt)
    raw, _ = _inventory(attempt)
    complete = outcome == "completed"
    cpu_complete = complete and all(
        assessment["costs"].get(key) is not None
        for key in ("cpu_user_seconds", "cpu_system_seconds")
    )
    end = {
        "format": FORMAT,
        "outcome": outcome,
        "reason": reason,
        "closing_boot_id": _boot_id(),
        "raw_sha256": raw,
        "assessment_sha256": _digest(assessment) if complete else None,
        "controller_timing": measured.record(complete, cpu_complete=cpu_complete)
        if measured is not None
        else None,
    }
    with tempfile.TemporaryDirectory(dir=attempt.parent, prefix=".stage-") as stage:
        terminal = Path(stage) / "end.json"
        study._write_exclusive(terminal, end)
        _fsync(terminal)
        os.link(terminal, attempt / "end.json")
        _fsync(attempt)


def _boot(value):
    if not isinstance(value, str) or str(UUID(value)) != value:
        raise ValueError("Invalid recorded boot ID.")
    return value


def _released(path):
    completion = path / "completion"
    return (
        not (completion / publication.LOCK).exists()
        and (completion / publication.REPORT).is_file()
    )


def _inspect(attempt, expected, evaluate, clock):
    clock.check()
    if not _names(attempt) <= {"intent.json", "end.json", "symbolic"}:
        raise ValueError("Unexpected attempt inventory.")
    raw, inventory = _inventory(attempt)
    guard = publication.Consumption(clock)
    intent = study._json(attempt / "intent.json", guard)
    boot = _boot(intent.get("boot_id"))
    sources._same(
        intent,
        {**expected, "boot_id": boot},
        "Changed attempt identity or predecessor.",
    )
    symbolic = attempt / "symbolic"
    condition = intent["condition"]
    if symbolic.exists() and not _names(symbolic) <= {condition}:
        raise ValueError("Unexpected supplementary condition in attempt.")
    path = symbolic / condition
    end = (
        study._json(attempt / "end.json", guard)
        if (attempt / "end.json").is_file()
        else None
    )
    outcome = reason = assessment = timing = None
    closing_boot = _boot_id()
    if end is not None:
        closing_boot = _boot(end.get("closing_boot_id"))
        if (
            end.get("raw_sha256") != raw
            or end.get("format") != FORMAT
            or set(end)
            != {
                "format",
                "outcome",
                "reason",
                "closing_boot_id",
                "raw_sha256",
                "assessment_sha256",
                "controller_timing",
            }
        ):
            raise ValueError("Sealed attempt inventory or terminal record differs.")
        outcome, reason, timing = (
            end["outcome"],
            end["reason"],
            end["controller_timing"],
        )
        if outcome == "blocked":
            raise ValueError(f"Unclassified supplementary attempt failure: {reason}")
        if outcome not in ("completed", "interrupted", "unclean_shutdown"):
            raise ValueError("Unrecognized terminal outcome.")
    if outcome == "completed" or _released(path):
        if outcome not in (None, "completed"):
            raise ValueError("Released package conflicts with aborted attempt.")
        assessment = evaluate(path, run=False)
    elif outcome is None and not path.exists():
        # A registered not_run slot has no package; derive its outcome afresh.
        try:
            assessment = evaluate(path, run=False)
        except FileNotFoundError as error:
            if Path(error.filename or "") != path / "completion" / "raw_checksums.json":
                raise
    partial = []
    if assessment is not None:
        if reason is not None or (
            end and end["assessment_sha256"] != _digest(assessment)
        ):
            raise ValueError(
                "Attempt assessment differs from independently replayed result."
            )
        outcome = "completed"
    else:
        # The pinned search records its completed worker state while the
        # publication lock still protects an unpublished package. If a
        # purportedly closed package has neither lock nor report, the worker
        # state alone cannot distinguish interrupted work from lost evidence.
        state = path / "run_state.json"
        if (
            state.is_file()
            and study._json(state, guard).get("status") == "completed"
            and not (path / "completion" / publication.LOCK).exists()
        ):
            raise ValueError(
                "Completed worker state lacks native publication evidence."
            )
        partial = _partial_evidence(attempt, guard)
        if outcome == "interrupted" and reason in SIGNALS:
            pass
        elif (
            outcome in (None, "unclean_shutdown")
            and boot != closing_boot
            and reason in (None, "previous_boot_without_terminal_package")
        ):
            outcome, reason = (
                "unclean_shutdown",
                "previous_boot_without_terminal_package",
            )
        else:
            raise ValueError("No verifiable operational interruption for this attempt.")
        if end and end["assessment_sha256"] is not None:
            raise ValueError("An interrupted attempt has an assessment digest.")
    if timing is not None:
        if timing.get("scope") != SCOPE or timing.get("status") != (
            "completed" if outcome == "completed" else "aborted"
        ):
            raise ValueError("Wrong scope or status in package attempt timing.")
        check_timing({**timing, "scope": "case_attempt"})
        if assessment is not None:
            study._included_costs(timing, [assessment], package=True)
            cpu_complete = all(
                assessment["costs"].get(k) is not None
                for k in ("cpu_user_seconds", "cpu_system_seconds")
            )
            if timing["cpu_measurement_complete"] != cpu_complete:
                raise ValueError("Invalid inclusive CPU completeness.")
    guard.check()
    if (raw, inventory) != _inventory(attempt):
        raise ValueError("Supplementary attempt changed during its independent replay.")
    return assessment, {
        "number": expected["number"],
        "package_path": str(path.relative_to(attempt.parent.parent)),
        "outcome": outcome,
        "reason": reason,
        "assessment_sha256": _digest(assessment) if assessment is not None else None,
        "raw_sha256": raw,
        "inventory_sha256": inventory,
        "controller_timing": timing,
        "partial_costs": partial,
    }


def process_slot(slot_root, binding, condition, evaluate, *, write, clock):
    """Caller owns the output lock. A new search may start once per invocation."""
    root = Path(slot_root).absolute()
    if (
        root != root.resolve()
        or not re.fullmatch(r"[a-z0-9_]+", condition)
        or not re.fullmatch(r"[0-9a-f]{64}", binding)
    ):
        raise ValueError("Invalid slot path, condition or registration digest.")
    attempts = root / "attempts"
    if write:
        _mkdir(root)
    if not _names(root) <= {"attempts"} or attempts.resolve() != attempts:
        raise ValueError("Unexpected supplementary slot inventory.")
    if write:
        _mkdir(attempts)
    directories = _attempt_dirs(attempts)
    ledger = []

    def expected():
        return {
            "format": FORMAT,
            "number": len(ledger) + 1,
            "binding_sha256": binding,
            "condition": condition,
            "previous_sha256": ledger[-1]["inventory_sha256"] if ledger else None,
        }

    for index, attempt in enumerate(directories):
        assessment, entry = _inspect(attempt, expected(), evaluate, clock)
        if not (attempt / "end.json").exists() and write:
            if index != len(directories) - 1:
                raise ValueError("Historical attempt lost its terminal receipt.")
            _seal(attempt, entry["outcome"], entry["reason"], assessment)
            assessment, entry = _inspect(attempt, expected(), evaluate, clock)
        elif write:
            # A prior process may have stopped between linking end.json and
            # fsyncing the containing directory. Persist that receipt before
            # any successor intent or final publication can depend upon it.
            sync_unsealed(attempt)
        ledger.append(entry)
        if assessment is not None:
            if index != len(directories) - 1:
                raise ValueError("A completed slot has a subsequent attempt.")
            return assessment, ledger
    if not write:
        raise ValueError("Supplementary slot incomplete.")
    clock.check()
    if directories and _inventory(directories[-1])[1] != ledger[-1]["inventory_sha256"]:
        raise ValueError("Previous attempt changed before reserving its successor.")
    intent = expected()
    measured = Measurement(SCOPE)
    attempt = attempts / f"attempt-{intent['number']:06d}"
    path = attempt / "symbolic" / condition
    returned = False
    try:
        _install(attempts, intent["number"], {**intent, "boot_id": _boot_id()})
        _mkdir(path.parent)
        result = evaluate(path, run=True)
        returned = True
        replay = evaluate(path, run=False)
        sources._same(
            result, replay, "Fresh run and independent package replay differ."
        )
        _seal(attempt, "completed", None, replay, measured=measured)
    except BaseException as error:
        reason = f"{type(error).__name__}: {error}"
        if reason in SIGNALS and (returned or _released(path)):
            raise
        if attempt.exists() and not (attempt / "end.json").exists():
            outcome = "interrupted" if reason in SIGNALS else "blocked"
            study._retain_failure(
                error,
                lambda: _seal(attempt, outcome, reason, None, measured=measured),
                "supplementary attempt seal",
            )
        raise
    assessment, entry = _inspect(attempt, intent, evaluate, clock)
    ledger.append(entry)
    return assessment, ledger
