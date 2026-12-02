"""Bind the supplemental controller to the original scientific runtime and PR 110 verification."""

import os
import subprocess
import sys
from pathlib import Path

from ringdown_sr import assessment_sources as sources
from ringdown_sr import main_study as study

SCIENCE = "b13a8eef308959bffcca4cf4ffa5cc11feebf781"
CONTINUATION = "a1c67fc2806e2401aabf0b9a39a5eeb2a120bc0a"
ROOT = Path(__file__).resolve().parents[1]
PROTOCOL = "docs/main_study_matrix_supplement.md"
RESULT_FORMAT = "ringdown-sr-main-study-continuation-results-1"
CONTROLLER_FILES = (
    "scripts/run_main_study_resume.py",
    "scripts/main_study_resume_budget.py",
    "scripts/main_study_resume_source.py",
    "scripts/main_study_resume_cases.py",
    "scripts/main_study_resume_output.py",
    "scripts/resume_main_study_manjaro.sh",
    "docs/main_study_case_continuation.md",
)


def _git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args])


def _checkout(root, expected=None):
    if Path(_git(root, "rev-parse", "--show-toplevel").decode().strip()) != root:
        raise ValueError(f"Expected a checkout root: {root}")
    head = _git(root, "rev-parse", "HEAD").decode().strip()
    if expected is not None and head != expected:
        raise ValueError(f"Expected commit {expected} in {root}.")
    if _git(root, "status", "--porcelain", "--untracked-files=normal"):
        raise ValueError(f"Uncommitted changes in checkout {root}.")
    return head


def _file_digests(root, head, names):
    hashes = {}
    for name in names:
        path = root / name
        raw = _git(root, "show", f"{head}:{name}")
        if path.resolve() != path or path.read_bytes() != raw:
            raise ValueError(f"Program source differs from its commit: {name}")
        hashes[name] = sources.sha256(raw)
    return hashes


def validate_runtime():
    """Verify the two checkouts used in-process and freeze the supplement implementation."""
    scientific = sources.ROOT.resolve()
    if (
        scientific == ROOT
        or (scientific / ".venv").resolve() != Path(sys.prefix).resolve()
    ):
        raise ValueError("Use the original scientific checkout and Python environment.")
    _checkout(scientific, SCIENCE)
    head = _checkout(ROOT)
    scripts = (
        _git(ROOT, "ls-tree", "-r", "--name-only", head, "scripts")
        .decode()
        .splitlines()
    )
    names = [
        name
        for name in scripts
        if "matrix_supplement" in Path(name).name
        or (name in CONTROLLER_FILES and name.endswith(".py"))
    ]
    if "scripts/run_matrix_supplement.py" not in names:
        raise ValueError("Supplement launcher is missing from the registered revision.")
    hashes = _file_digests(ROOT, head, [*names, PROTOCOL])
    return {
        "supplement_commit": head,
        "scientific_commit": SCIENCE,
        "implementation_sha256": hashes,
        "protocol_sha256": hashes[PROTOCOL],
    }


def load_inputs(source, guard):
    """Read the frozen scientific inputs; a completed continuation is unnecessary here."""
    source = study._identity(source)
    prepared = study.inputs.verify_inputs(source / "inputs", guard)
    study._scientific(prepared)
    if prepared.manifest["software"]["software_commit"] != SCIENCE:
        raise ValueError("Supplement inputs must come from the original v2 execution.")
    return prepared


def _verify_published(source, continuation, original_controller):
    """Run the earlier controller in its own Python process and import namespace."""
    scientific = sources.ROOT.resolve()
    env = {**os.environ, "PYTHONPATH": str(scientific / "src"), "PYTHONNOUSERSITE": "1"}
    env.pop("PYTHONHOME", None)
    env.pop("VIRTUAL_ENV", None)
    subprocess.run(
        [
            sys.executable,
            "-B",
            str(original_controller / "scripts" / "run_main_study_resume.py"),
            "verify",
            "--source",
            str(source),
            "--output",
            str(continuation),
        ],
        env=env,
        cwd=scientific,
        check=True,
    )


def imported_records(baseline_report):
    """Index the four verified legacy conditions for the overlapping 200-Hz level."""
    signal = study.SIGNALS[0]
    section = baseline_report["sections"][signal]
    expected = {
        (cid, condition) for cid in section["cases"] for condition in study.ARMS
    }
    by_slot = {}
    for record in section["assessments"]:
        identity = record["source_identity"]
        slot = identity["case_id"], identity["condition"]
        if identity["signal_id"] != signal or slot not in expected or slot in by_slot:
            raise ValueError("Inconsistent overlapping baseline slot.")
        by_slot[slot] = record
    if by_slot.keys() != expected or len(section["cases"]) != study.CASE_COUNT:
        raise ValueError("Incomplete overlapping baseline inventory.")
    return by_slot


def _bound_json(path, guard):
    def check_path():
        if path.absolute() != path.resolve():
            raise ValueError(f"Redirected baseline artifact: {path}")

    check_path()
    guard.callbacks.append(check_path)
    raw = study._read(path, guard)
    return sources.read_json(raw), sources.sha256(raw)


def load_baseline(source, continuation, original_controller, guard):
    """Verify completed PR 110 artifacts before reusing data from any of its 80 cases."""
    source, continuation, original_controller = (
        study._identity(path) for path in (source, continuation, original_controller)
    )
    if (
        original_controller in (ROOT, sources.ROOT)
        or source.is_relative_to(continuation)
        or continuation.is_relative_to(source)
    ):
        raise ValueError(
            "Expected distinct original, continuation and controller locations."
        )
    _checkout(original_controller, CONTINUATION)
    registration, registration_sha = _bound_json(
        continuation / "registration.json", guard
    )
    runtime = registration["controller"]
    if (
        runtime["controller_commit"] != CONTINUATION
        or runtime["scientific_commit"] != SCIENCE
    ):
        raise ValueError(
            "The continuation registration has different execution commits."
        )
    if runtime["controller_file_sha256"] != _file_digests(
        original_controller, CONTINUATION, CONTROLLER_FILES
    ):
        raise ValueError("Original verifier differs from the registered program.")
    report, result_sha = _bound_json(continuation / "final" / "results.json", guard)
    if (
        report.get("format") != RESULT_FORMAT
        or report.get("status") != "completed"
        or report.get("continuation_registration_sha256") != registration_sha
    ):
        raise ValueError("Expected the completed and registered PR 110 result.")
    _verify_published(source, continuation, original_controller)
    # Bind both sides of the external verifier call before handing out any records.
    guard.check()
    prepared = load_inputs(source, guard)
    gates = study._gates(prepared, source / "technical", guard)
    preparation_sha = study._binding(prepared)
    receipt = report["source_receipt"]
    if (
        registration["source"] != receipt
        or receipt["preparation_sha256"] != preparation_sha
        or receipt["technical_report_sha256"] != gates["technical_report_sha256"]
        or set(report["sections"]) != set(study.SIGNALS)
    ):
        raise ValueError(
            "Continuation evidence differs from the original scientific inputs."
        )
    for signal in study.SIGNALS:
        section = report["sections"][signal]
        if set(section["cases"]) != set(study._section_ids(prepared, signal)):
            raise ValueError(
                "Published signal cases differ from the original study plan."
            )
    imported_records(report)
    _checkout(original_controller, CONTINUATION)
    guard.check()
    return (
        prepared,
        gates,
        report,
        {
            "controller_commit": CONTINUATION,
            "scientific_commit": SCIENCE,
            "results_sha256": result_sha,
            "registration_sha256": registration_sha,
            "preparation_sha256": preparation_sha,
            "technical_report_sha256": gates["technical_report_sha256"],
            "required_shared_archive": report["required_shared_archive"],
        },
    )
