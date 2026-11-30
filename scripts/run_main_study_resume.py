"""Continue the verified case prefix of Manjaro run 002 using its original runtime."""

import argparse
import fcntl
import json
import os
import subprocess
import tempfile
from contextlib import ExitStack, contextmanager
from datetime import UTC, datetime
from pathlib import Path

import main_study_resume_budget as budget
from main_study_resume_cases import (
    _attempt_dirs,
    _fsync,
    inspect_cases,
    run_next,
    sync_unsealed,
)
from main_study_resume_output import finalize, section_summary
from main_study_resume_source import load_source

from ringdown_sr import assessment_publication as publication
from ringdown_sr import assessment_sources as sources
from ringdown_sr import main_study as study

SCIENCE = "b13a8eef308959bffcca4cf4ffa5cc11feebf781"
CONTROLLER = Path(__file__).resolve().parents[1]
FORMAT = "ringdown-sr-case-continuation-1"
CONTROL_FILES = (
    "scripts/run_main_study_resume.py",
    "scripts/main_study_resume_budget.py",
    "scripts/main_study_resume_source.py",
    "scripts/main_study_resume_cases.py",
    "scripts/main_study_resume_output.py",
    "scripts/resume_main_study_manjaro.sh",
    "docs/main_study_case_continuation.md",
)


class _PhaseDeadline(publication.Deadline):
    def begin(self, seconds):
        # Nested evidence guards must retain the same clock across phase changes.
        self.check()
        super().__init__(seconds)


def _git(root, *command):
    return subprocess.check_output(["git", "-C", str(root), *command])


def validate_runtime():
    scientific = sources.ROOT.resolve()
    if (
        scientific == CONTROLLER
        or _git(scientific, "rev-parse", "HEAD").decode().strip() != SCIENCE
    ):
        raise ValueError(
            "Use the original b13a8eef scientific checkout and its environment."
        )
    for repo in (scientific, CONTROLLER):
        if _git(repo, "status", "--porcelain"):
            raise ValueError(f"Uncommitted changes in {repo}.")
    head = _git(CONTROLLER, "rev-parse", "HEAD").decode().strip()
    digests = {}
    for name in CONTROL_FILES:
        path = CONTROLLER / name
        raw = _git(CONTROLLER, "show", f"{head}:{name}")
        if path.resolve() != path or path.read_bytes() != raw:
            raise ValueError("Unbound continuation source: " + name)
        digests[name] = sources.sha256(raw)
    return {
        "controller_commit": head,
        "controller_file_sha256": digests,
        "scientific_commit": SCIENCE,
    }


def _digest(document):
    return sources.sha256(sources.json_bytes(document))


def _atomic(root, name, document):
    """Called only with the exclusive output-directory lock."""
    path = root / name
    if path.is_symlink():
        raise ValueError("Redirected continuation file: " + name)
    with tempfile.NamedTemporaryFile(
        dir=root, prefix=".writing-", delete=False
    ) as stream:
        temp = Path(stream.name)
        try:
            stream.write(sources.json_bytes(document))
            stream.flush()
            os.fsync(stream.fileno())
            stream.close()
            temp.replace(path)
            _fsync(root)
        finally:
            temp.unlink(missing_ok=True)


def _bind(root, name, document, guard, *, create):
    path = root / name
    if create and not path.exists():
        _atomic(root, name, document)
    sources._same(
        study._json(path, guard), document, "Continuation binding differs: " + name
    )


@contextmanager
def _locked(directory, *, exclusive):
    fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        try:
            fcntl.flock(
                fd, (fcntl.LOCK_EX if exclusive else fcntl.LOCK_SH) | fcntl.LOCK_NB
            )
        except BlockingIOError as error:
            raise ValueError("Another invocation is using " + str(directory)) from error
        yield
    finally:
        os.close(fd)


def _paths(source, output):
    source, output = Path(source).absolute(), Path(output).absolute()
    if source.resolve() != source or output.resolve() != output or not source.is_dir():
        raise ValueError(
            "Expected original source and separate output without symbolic links."
        )
    if output.is_relative_to(source) or source.is_relative_to(output):
        raise ValueError("The continuation and original directories must be separate.")
    for repo in (CONTROLLER, sources.ROOT):
        if repo.is_relative_to(output) or (
            output.is_relative_to(repo) and not output.is_relative_to(repo / "results")
        ):
            raise ValueError(
                "Use a separate results directory for continuation evidence."
            )
    return source, output


def _mkdir_durable(path):
    """Persist each new directory entry before a worker can reserve its slot."""
    if path.is_dir():
        return
    _mkdir_durable(path.parent)
    path.mkdir(exist_ok=True)
    _fsync(path.parent)


def _load_imported(source, receipt):
    cases = {}
    for cid in receipt["completed_case_ids"]:
        path = (
            source
            / receipt["signal_id"]
            / "cases"
            / cid
            / "completion"
            / publication.REPORT
        )
        raw = path.read_bytes()
        if sources.sha256(raw) != receipt["case_report_sha256"][cid]:
            raise ValueError("Imported case changed after its replay: " + cid)
        report = sources.read_json(raw)
        cases[cid] = (
            {key: report[key] for key in ("case", "assessments", "search_calls")},
            receipt["case_call_costs"][cid],
        )
    return cases


def _first_section(output, prepared, cases, registration_sha, guard, *, create):
    signal = study.SIGNALS[0]
    ids = study._section_ids(prepared, signal)
    gate = {
        "format": FORMAT + "-section",
        "signal_id": signal,
        "registration_sha256": registration_sha,
        "case_report_sha256": {
            cid: cases[cid][1]["source_report_sha256"] for cid in ids
        },
        "case_call_sha256": {cid: _digest(cases[cid][1]) for cid in ids},
        "summary": section_summary(
            [row for cid in ids for row in cases[cid][0]["assessments"]],
            signal,
        ),
    }
    _bind(output, "section-200.json", gate, guard, create=create)


def _progress(output, phase, cases, total, current=None, attempt=None):
    _atomic(
        output,
        "run_state.json",
        {
            "phase": phase,
            "cases": len(cases),
            "total": total,
            "case": current,
            "attempt": attempt,
            "updated_at": datetime.now(UTC).isoformat(),
        },
    )


def _status(output):
    saved = output / "run_state.json"
    if not saved.exists():
        print("Fortsetzung: noch kein gespeicherter Stand.")
        return
    if saved.resolve() != saved:
        raise ValueError("Redirected continuation status.")
    state = json.loads(saved.read_bytes())
    print(
        f"{state['updated_at']}  {state['phase']}  |  Fälle {state['cases']}/{state['total']}"
    )
    if state["case"] is not None and type(state["attempt"]) is int:
        cid = state["case"]
        print(f"Fall {cid}  |  Versuch {state['attempt']}")
        path = output / "attempts" / f"attempt-{state['attempt']:06d}" / cid
        for arm in study.ARMS:
            status = path / "symbolic" / arm / "run_state.json"
            if status.is_file() and status.resolve() == status:
                members = json.loads(status.read_bytes()).get("members", [])
                print(
                    f"  {arm:20} "
                    + ", ".join(f"{n}={v}" for n, v in enumerate(members, 1))
                )
    print(
        "Lesender Stand. Nach einem Abbruch kann die zuletzt gespeicherte Phase stehen bleiben."
    )


def _session(action, source, output, runtime, operation):
    write = action == "run"
    deadline = _PhaseDeadline(study.VERIFY_SECONDS)
    guard = publication.Consumption(deadline)
    guard.callbacks.append(
        lambda: sources._same(
            validate_runtime(), runtime, "Continuation runtime changed."
        )
    )
    registration_path = output / "registration.json"
    if (
        write
        and not registration_path.exists()
        and any(
            not (p.name.startswith(".writing-") and p.is_file() and not p.is_symlink())
            for p in output.iterdir()
        )
    ):
        raise ValueError(
            "Cannot adopt an existing output without its original registration."
        )
    print(
        "Prüfe Originaleingaben, technischen Vorlauf und die abgeschlossenen Quellfälle ...",
        flush=True,
    )
    with budget.measured("original_source_replay"):
        prepared, gates, receipt = load_source(source, guard)
    budgets = budget.SectionBudgets(receipt["aborted_section_call"])
    ids = list(prepared.cases)
    prefix = receipt["completed_case_ids"]
    if ids[: len(prefix)] != prefix or not 0 < len(prefix) < len(ids):
        raise ValueError("Imported cases must be a proper ordered prefix of the study.")
    plan = ids[len(prefix) :]
    registration = {
        "format": FORMAT,
        "controller": runtime,
        "source": receipt,
        "case_order": ids,
        "continuation_case_order": plan,
        "prediction_failure_policy": study.search.WIDTH_POLICY,
    }
    digest = _digest(registration)
    _bind(output, "registration.json", registration, guard, create=write)
    attempts = output / "attempts"
    if attempts.resolve() != attempts:
        raise ValueError("Redirected attempt directory.")
    if write:
        _mkdir_durable(attempts)
    cases = _load_imported(source, receipt)
    first = study._section_ids(prepared, study.SIGNALS[0])
    gate_path = output / "section-200.json"

    def second_binding(cid):
        if cid in first:
            raise ValueError("The first signal must use the original registration.")
        return _digest(
            {
                "registration_sha256": digest,
                "section_200_sha256": sources.sha256(study._read(gate_path, guard)),
            }
        )

    with budget.measured("previous_attempt_replay"):
        prior, entries = inspect_cases(
            attempts,
            plan,
            digest,
            prepared,
            gates,
            guard,
            second_signal_binding=second_binding,
            budgets=budgets,
        )
    if write and entries:
        sync_unsealed(attempts / f"attempt-{entries[-1]['number']:06d}")
    cases.update({cid: (report, call) for cid, (_, report, call) in prior.items()})
    if list(cases) != ids[: len(cases)]:
        raise ValueError("Continuation contains a gap in the planned case order.")
    any_second = any(e["case_id"] not in first for e in entries)
    if len(cases) >= len(first):
        _first_section(
            output, prepared, cases, digest, guard, create=write and not any_second
        )
    elif gate_path.exists() or gate_path.is_symlink():
        raise ValueError(
            "First signal checkpoint predates a complete verified section."
        )
    if not write and len(cases) < len(ids):
        raise ValueError(f"Continuation incomplete: {len(cases)} of {len(ids)} cases.")
    if (output / "final").exists() and len(cases) < len(ids):
        raise ValueError("Final products conflict with an incomplete continuation.")
    for cid in ids[len(cases) :]:
        number = len(entries) + 1
        started = budget.Measurement("case_attempt")
        deadline.begin(budgets.reserve(prepared.cases[cid]["signal_id"]))
        guard.check()
        _progress(output, "läuft", cases, len(ids), cid, number)
        print(f"Fall {len(cases) + 1}/{len(ids)}: {cid}, Versuch {number}", flush=True)
        try:
            _, report, call, entry = run_next(
                attempts,
                cid,
                digest if cid in first else second_binding(cid),
                prepared,
                gates,
                guard,
                budgets=budgets,
                started=started,
                number=number,
                previous_inventory_sha256=entries[-1]["inventory_sha256"]
                if entries
                else None,
            )
        except BaseException:
            _progress(output, "abgebrochen", cases, len(ids), cid, number)
            raise
        cases[cid] = (report, call)
        operation.cpu_complete &= call["cpu_measurement_complete"]
        entries.append(entry)
        if len(cases) == len(first):
            deadline.begin(study.VERIFY_SECONDS)
            with budget.measured("first_section_closeout"):
                guard.check()
                _first_section(output, prepared, cases, digest, guard, create=True)
    if write:
        deadline.begin(study.VERIFY_SECONDS)
    ledger = {
        "format": FORMAT + "-costs",
        "original_section_call": receipt["aborted_section_call"],
        "original_aborted_case_call": receipt["aborted_case_call"],
        "reused_case_ids": prefix,
        "new_case_ids": plan,
        "attempts": entries,
        "section_budgets": budgets.report(),
        "aborted_attempts": [e for e in entries if e["outcome"] != "completed"],
        "scope": "Case timings and known incomplete attempts. Original section timing includes its case costs. Attempts include partial worker costs. Nested costs must not be added.",
    }

    def check_inventory():
        if len(_attempt_dirs(attempts)) != len(entries):
            raise ValueError("Continuation attempt inventory changed.")

    guard.callbacks.append(check_inventory)
    guard.check()
    if write:
        _progress(output, "Abschlussprüfung und Archivierung", cases, len(ids))
    with budget.measured(
        "publication_verification" if not write else "final_publication"
    ):
        result = finalize(
            output, prepared, receipt, cases, ledger, guard, verify_only=not write
        )
        guard.check()
    if write:
        _progress(output, "abgeschlossen", cases, len(ids))
    print(
        "Fortsetzung vollständig geprüft: 80 Fälle und getrennte Abbruchkosten.",
        flush=True,
    )
    return result


def execute(action, source, output):
    source, output = _paths(source, output)
    if action == "status":
        return _status(output)
    if action not in ("run", "verify"):
        raise ValueError("Unknown continuation action.")
    runtime = validate_runtime()
    write = action == "run"
    with ExitStack() as stack:
        stack.enter_context(_locked(source, exclusive=write))
        if write:
            _mkdir_durable(output)
        stack.enter_context(_locked(output, exclusive=write))
        study._install_handlers(stack)
        with budget.measured("continuation_" + action) as operation:
            return _session(action, source, output, runtime, operation)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["run", "verify", "status"])
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    execute(args.action, args.source, args.output)


if __name__ == "__main__":
    main()
