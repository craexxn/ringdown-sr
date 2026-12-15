"""Select, prepare and require complete CI coverage without dependencies."""

import argparse
import base64
import hashlib
import json
import os
import re
import subprocess
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
RUNTIME_DOCUMENTS = {
    "docs/main_study_case_continuation.md",
    "docs/main_study_matrix_supplement.md",
    "docs/synthetic_window_comparison.md",
    "docs/hanford_case_study_001.md",
    "docs/main_study_plan.md",
    "docs/main_study_reference_width_v2.md",
    "docs/white_loss_scaling_plan.md",
    "docs/offgrid_selection_plan.md",
    "docs/noise_followup_plan.md",
    "docs/noise_background_plan.md",
    "docs/noise_pilot_plan.md",
    "docs/restart_budget_confirmation_plan.md",
    "docs/restart_budget_plan.md",
    "docs/time_coordinate_plan.md",
    "docs/restart_confirmation_plan.md",
    "docs/iteration_time_budget_plan.md",
    "docs/global_restart_comparison_plan.md",
    "docs/supplemental_remainder.md",
    "docs/supplemental_structure.md",
    "docs/supplemental_assessment.md",
    "docs/seed_driver_crosscheck_plan.md",
    "docs/transfer_check_plan.md",
    "docs/outer_search_ladder_plan.md",
    "docs/local_optimizer_plan.md",
    "docs/constant_diagnostic_plan.md",
    "docs/free_optimizer_budget_plan.md",
    "docs/noiseless_control_plan.md",
    "docs/search_representation_plan.md",
    "docs/search_trajectory_plan.md",
    "docs/search_trajectory_replay_policy.md",
    "docs/trigonometric_grammar_plan.md",
    "docs/search_duration_plan.md",
    "docs/search_duration_verification_plan.md",
    "docs/search_duration_table_loss_note.md",
    "docs/search_duration_simplification_plan.md",
    "docs/search_duration_prediction_plan.md",
}
SHA = re.compile(r"[0-9a-f]{40}\Z")
LINK = re.compile(
    r"!?\[[^\]\n]*\]\(\s*(?:<([^>\n]+)>|([^\s)\n]+))(?:\s+[\"'][^\n]*?[\"'])?\s*\)"
)
REFERENCE = re.compile(r"^\s{0,3}\[([^\]]+)\]:\s*(?:<([^>\n]+)>|(\S+))")
NATIVE_JOBS = ("native",)
PR_ACTIONS = {
    "opened",
    "reopened",
    "synchronize",
    "ready_for_review",
    "converted_to_draft",
}


def check_completion(needs):
    """Reject every result except the two explicitly complete coverage paths."""
    if not isinstance(needs, dict) or set(needs) != {"prepare", *NATIVE_JOBS}:
        raise ValueError("Missing or unexpected CI jobs.")
    if any(not isinstance(job, dict) for job in needs.values()):
        raise ValueError("Invalid CI job result.")
    prepare = needs["prepare"]
    if prepare.get("result") != "success":
        raise ValueError("Early checks did not succeed.")
    outputs = prepare.get("outputs")
    full = outputs.get("full") if isinstance(outputs, dict) else None
    if full not in ("true", "false"):
        raise ValueError("Missing or invalid CI scope output.")
    mode = outputs.get("mode")
    known = outputs.get("comparison_known")
    if (mode, full, known) not in (
        ("docs", "false", "true"),
        ("development", "true", "true"),
        ("full", "true", "true"),
        ("full", "true", "false"),
    ):
        raise ValueError("Missing, invalid or contradictory CI mode/comparison output.")
    expected = "success" if mode == "full" else "skipped"
    for name in NATIVE_JOBS:
        if needs[name].get("result") != expected:
            raise ValueError(f"{name}: expected {expected} for mode={mode}.")
    if mode == "development":
        raise ValueError(
            "Schnelle Prüfungen bestanden; vollständige technische Prüfung bis Ready "
            "zurückgestellt. Dieser Stand besitzt noch keine vollständige CI-Freigabe."
        )
    print(
        "Complete technical CI passed."
        if full == "true"
        else "Documentation CI passed."
    )


def prepare_history(root, server, repository, token):
    """Fetch durable PR refs with process-local credentials, without changing HEAD."""
    parts = urlsplit(server)
    if (
        parts.scheme != "https"
        or not parts.hostname
        or parts.netloc != parts.hostname
        or parts.path
        or parts.query
        or parts.fragment
        or not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repository)
        or not token
    ):
        raise ValueError("Missing or invalid authenticated repository coordinates.")
    bindings = json.loads((root / "scripts/ci_historical_refs.json").read_text())

    def git(*args, env=None):
        # Never echo subprocess stderr: remote errors can contain credentials.
        result = subprocess.run(
            ["git", *args],
            cwd=root,
            env=env,
            capture_output=True,
            timeout=180,
            check=False,
        )
        if result.returncode:
            raise ValueError(
                f"Historical Git {args[0]} failed (exit {result.returncode})."
            )
        return result.stdout

    before = git("rev-parse", "HEAD")
    refs = sorted(
        {item["durable_remote_ref"] for item in bindings} - {"refs/heads/main"}
    )
    targets = {ref: ref.replace("refs/pull/", "refs/ci-history/") for ref in refs}
    auth = base64.b64encode(f"x-access-token:{token}".encode()).decode()
    env = dict(os.environ)
    env.pop("CI_GITHUB_TOKEN", None)
    env.update(
        GIT_CONFIG_COUNT="1",
        GIT_CONFIG_KEY_0=f"http.{server}/.extraheader",
        GIT_CONFIG_VALUE_0=f"AUTHORIZATION: basic {auth}",
        GIT_TERMINAL_PROMPT="0",
    )
    git(
        "fetch",
        "--no-tags",
        "--no-recurse-submodules",
        f"{server}/{repository}.git",
        *(f"{ref}:{targets[ref]}" for ref in refs),
        env=env,
    )
    for item in bindings:
        commit = item["required_commit"]
        git("cat-file", "-e", f"{commit}^{{commit}}")
        ancestor_of = targets.get(item["durable_remote_ref"], before.decode().strip())
        git("merge-base", "--is-ancestor", commit, ancestor_of)
        for path, expected in item["files_sha256"].items():
            if hashlib.sha256(git("show", f"{commit}:{path}")).hexdigest() != expected:
                raise ValueError(f"Historical file mismatch: {commit}:{path}.")
    if git("rev-parse", "HEAD") != before:
        raise ValueError("Historical preparation changed the tested checkout.")
    print(f"Historical references verified: {len(bindings)} commits; HEAD unchanged.")


def documentation_only(paths):
    """Require a nonempty diff containing only explicitly allowed prose files."""
    return bool(paths) and all(
        path not in RUNTIME_DOCUMENTS
        and (
            path in {"README.md", "AGENTS.md"}
            or (path.startswith("docs/") and path.endswith(".md"))
        )
        for path in paths
    )


def changed_paths(event_name, event, root):
    """Use all Git paths, with both sides of renames and no API page limits."""
    if event_name == "pull_request":
        base = event["pull_request"]["base"]["sha"]
        head = event["pull_request"]["head"]["sha"]
        separator = "..."
    elif event_name == "push" and not event.get("forced", False):
        base, head, separator = event["before"], event["after"], ".."
    else:
        raise ValueError("Manual, forced or unknown event requires full CI.")
    if any(
        not isinstance(sha, str) or not SHA.fullmatch(sha) or set(sha) == {"0"}
        for sha in (base, head)
    ):
        raise ValueError("Missing or invalid comparison commits.")
    result = subprocess.run(
        [
            "git",
            "diff",
            "--no-renames",
            "--name-only",
            "-z",
            f"{base}{separator}{head}",
            "--",
        ],
        cwd=root,
        check=True,
        capture_output=True,
    )
    return [os.fsdecode(path) for path in result.stdout.split(b"\0") if path]


def full_check_required(event_name, event, root):
    """Uncertainty always selects the full existing technical suite."""
    try:
        paths = changed_paths(event_name, event, root)
    except (
        KeyError,
        TypeError,
        ValueError,
        OSError,
        subprocess.CalledProcessError,
    ) as error:
        return True, False, f"Comparison unavailable ({type(error).__name__})."
    full = not documentation_only(paths)
    reason = (
        "Code, runtime input, other path or empty diff."
        if full
        else "Documentation-only diff."
    )
    return full, bool(paths), reason


def execution_mode(full, comparison_known, event_name, event):
    """Only a known comparison and consistent event metadata allow cheap execution."""
    if not comparison_known or not isinstance(event, dict):
        return "full"
    if event_name == "pull_request":
        pr = event.get("pull_request")
        action = event.get("action")
        if (
            not isinstance(pr, dict)
            or not isinstance(action, str)
            or action not in PR_ACTIONS
            or type(pr.get("draft")) is not bool
            or pr.get("state") != "open"
            or pr.get("merged") is not False
            or (action == "ready_for_review" and pr["draft"])
            or (action == "converted_to_draft" and not pr["draft"])
        ):
            return "full"
        if not full:
            return "docs"
        return "development" if pr["draft"] else "full"
    if event_name == "push" and event.get("forced") is False and not full:
        return "docs"
    return "full"


def check_document(path, root):
    """Check UTF-8, basic whitespace and local file targets, without HTTP requests."""
    errors = []
    if path.is_symlink():
        return [f"{path.relative_to(root)}: Markdown must be a regular file."]
    try:
        text = path.read_bytes().decode("utf-8")
    except (OSError, UnicodeError) as error:
        return [f"{path.relative_to(root)}: {type(error).__name__}."]
    label = path.relative_to(root)
    if text and not text.endswith("\n"):
        errors.append(f"{label}: Missing final newline.")
    if "\0" in text:
        errors.append(f"{label}: Unexpected NUL character.")
    fence = None
    for number, line in enumerate(text.splitlines(), 1):
        whitespace = line[len(line.rstrip(" \t")) :]
        if whitespace and whitespace != "  ":
            errors.append(
                f"{label}:{number}: Trailing whitespace (two-space Markdown breaks are allowed)."
            )
        match = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
        if match:
            marker = match.group(1)
            if fence is None:
                fence = marker
            elif marker[0] == fence[0] and len(marker) >= len(fence):
                fence = None
            continue
        if fence is not None or line.startswith(("    ", "\t")):
            continue
        visible = re.sub(r"(`+).*?\1", "", line)
        targets = [first or second for first, second in LINK.findall(visible)]
        reference = REFERENCE.match(visible)
        if reference and not reference.group(1).startswith("^"):
            targets.append(reference.group(2) or reference.group(3))
        for target in targets:
            parts = urlsplit(target)
            if parts.scheme or parts.netloc or not parts.path:
                continue
            name = unquote(parts.path)
            destination = (
                root / name.lstrip("/") if name.startswith("/") else path.parent / name
            ).resolve()
            if (
                not destination.is_relative_to(root.resolve())
                or not destination.exists()
            ):
                errors.append(
                    f"{label}:{number}: Missing or external local target {target!r}."
                )
    if fence is not None:
        errors.append(f"{label}: Unclosed fenced code block.")
    return errors


def check_documentation(root):
    tracked = subprocess.run(
        ["git", "ls-files", "-z"], cwd=root, check=True, capture_output=True
    ).stdout
    paths = [
        os.fsdecode(path) for path in tracked.split(b"\0") if path.endswith(b".md")
    ]
    errors = [error for name in paths for error in check_document(root / name, root)]
    if errors:
        raise ValueError("\n".join(errors))
    print(
        f"Documentation checks passed: {len(paths)} Markdown files; local file targets only."
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("scope", "docs", "history", "gate"))
    args = parser.parse_args()
    if args.mode == "gate":
        check_completion(json.loads(os.environ["CI_NEEDS"]))
        return
    if args.mode == "history":
        prepare_history(
            ROOT,
            os.environ["GITHUB_SERVER_URL"],
            os.environ["GITHUB_REPOSITORY"],
            os.environ["CI_GITHUB_TOKEN"],
        )
        return
    if args.mode == "docs":
        check_documentation(ROOT)
        return
    event = None
    event_name = os.environ.get("GITHUB_EVENT_NAME")
    try:
        event = json.loads(
            Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8")
        )
    except (KeyError, OSError, ValueError) as error:
        full, known, reason = (
            True,
            False,
            f"Event unavailable ({type(error).__name__}).",
        )
    else:
        full, known, reason = full_check_required(event_name, event, ROOT)
    mode = execution_mode(full, known, event_name, event)
    # Invalid event metadata cannot use prose scope to skip the Python checks.
    full = full or mode == "full"
    print(f"Full technical scope: {str(full).lower()}; mode={mode}. {reason}")
    with Path(os.environ["GITHUB_OUTPUT"]).open("a", encoding="utf-8") as output:
        output.write(
            f"full={str(full).lower()}\ncomparison_known={str(known).lower()}\nmode={mode}\n"
        )


if __name__ == "__main__":
    main()
