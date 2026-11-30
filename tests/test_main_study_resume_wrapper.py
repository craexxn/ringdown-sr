"""Verify the Manjaro launcher chooses the pinned checkout and original interpreter."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

WRAPPER = Path(__file__).resolve().parents[1] / "scripts/resume_main_study_manjaro.sh"
SCIENCE_COMMIT = "b13a8eef308959bffcca4cf4ffa5cc11feebf781"


def write_tool(path, body):
    path.write_text("#!/usr/bin/env bash\nset -eu\n" + body + "\n")
    path.chmod(0o755)


@pytest.fixture
def launcher(tmp_path):
    science = tmp_path / "scientific tree"
    source = science / "results" / "original"
    source.mkdir(parents=True)
    python = science / ".venv/bin/python"
    python.parent.mkdir(parents=True)
    python.symlink_to(sys.executable)
    controller = tmp_path / "controller/scripts"
    controller.mkdir(parents=True)
    wrapper = controller / WRAPPER.name
    wrapper.write_bytes(WRAPPER.read_bytes())
    cli = controller / "run_main_study_resume.py"
    cli.write_text(
        "import json, os, sys\n"
        "print(json.dumps([os.getcwd(), sys.executable, sys.argv[1:], "
        "os.environ['PYTHONPATH'], os.environ.get('VIRTUAL_ENV'), sys.dont_write_bytecode]))\n"
    )

    tools = tmp_path / "bin"
    tools.mkdir()
    write_tool(
        tools / "git",
        'case "$3 $4" in\n'
        '  "rev-parse --show-toplevel") echo "$STUDY_CHECKOUT";;\n'
        '  "rev-parse HEAD") echo "$STUDY_COMMIT";;\n'
        '  "status --porcelain") if [[ $2 == "${DIRTY_CHECKOUT:-}" ]]; then echo " M worker.py"; fi;;\n'
        "  *) exit 1;;\nesac",
    )
    write_tool(
        tools / "uv",
        "[[ $1 == run && $2 == --locked && $3 == --no-sync ]]\n"
        '[[ $4 == "$UV_PROJECT_ENVIRONMENT/bin/python" ]]\n'
        'shift 3\nexec "$@"',
    )
    write_tool(
        tools / "systemd-inhibit",
        "[[ $1 == --what=sleep:idle:handle-lid-switch && $2 == --mode=block ]]\n"
        'echo inhibit >> "$TRACE"\nwhile [[ $1 != taskset ]]; do shift; done\nexec "$@"',
    )
    write_tool(
        tools / "taskset",
        '[[ $1 == -c && $2 =~ ^[0-9]+$ ]]\necho taskset >> "$TRACE"\nshift 2\nexec "$@"',
    )
    trace = tmp_path / "trace"
    trace.touch()
    environment = {
        **os.environ,
        "PATH": str(tools) + os.pathsep + os.environ["PATH"],
        "STUDY_CHECKOUT": str(science),
        "STUDY_COMMIT": SCIENCE_COMMIT,
        "TRACE": str(trace),
        "VIRTUAL_ENV": str(controller / "wrong-venv"),
        "UV_PROJECT_ENVIRONMENT": str(controller / "wrong-uv-env"),
        "PYTHONPATH": str(controller / "wrong-src"),
    }

    def run(action, **overrides):
        return subprocess.run(
            [
                "bash",
                str(wrapper),
                action,
                "--source",
                str(source.relative_to(tmp_path)),
                "--output",
                "new run",
            ],
            cwd=tmp_path,
            env={**environment, **overrides},
            check=False,
            text=True,
            capture_output=True,
        )

    return run, science, source, tmp_path, trace


@pytest.mark.parametrize(
    "action,expected_trace",
    [("run", ["inhibit", "taskset"]), ("verify", ["taskset"]), ("status", [])],
)
def test_wrapper_preserves_paths_and_worker_environment(
    launcher, action, expected_trace
):
    run, science, source, root, trace = launcher
    process = run(action)
    assert process.returncode == 0, process.stderr
    assert json.loads(process.stdout) == [
        str(science),
        str(science / ".venv/bin/python"),
        [action, "--source", str(source), "--output", str(root / "new run")],
        str(science / "src"),
        None,
        True,
    ]
    assert trace.read_text().splitlines() == expected_trace
    assert list(source.iterdir()) == [] and not (root / "new run").exists()


@pytest.mark.parametrize("issue", ["wrong_pin", "dirty_science", "dirty_controller"])
def test_wrong_or_changed_checkout_prevents_launch(launcher, issue):
    run, science, _, root, trace = launcher
    override = {
        "wrong_pin": {"STUDY_COMMIT": "deadbeef"},
        "dirty_science": {"DIRTY_CHECKOUT": str(science)},
        "dirty_controller": {"DIRTY_CHECKOUT": str(root / "controller")},
    }[issue]
    assert run("run", **override).returncode != 0
    assert not trace.read_bytes()
