"""Check the read-only monitor and the protected Manjaro handoff without any fit."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
HEAD = "a" * 40
CASE = "signal_200_4ms-ar1-01"


def _write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data))


def _monitor(root):
    return subprocess.check_output(
        [
            sys.executable,
            "-B",
            str(SCRIPTS / "watch_window_comparison.py"),
            "--once",
            "--json",
            "--output",
            "science",
            "--technical-output",
            "tech",
        ],
        cwd=root,
        text=True,
    )


def test_monitor_keeps_technical_interrupted_and_live_work_separate(tmp_path):
    assert json.loads(_monitor(tmp_path))["science"]["workers"]["finished"] == 0
    assert not list(tmp_path.iterdir())
    completed = {"status": "completed", "worker_wall_seconds": 33.25}
    tech = tmp_path / "tech/slots/signal_200_4ms-technical-ar1"
    _write(tech / "outcome.json", completed)
    science = tmp_path / "science"
    _write(
        science / "status.json",
        {
            "technical": False,
            "current": CASE,
            "slots_checked": 0,
            "elapsed_seconds": 123.25,
        },
    )
    attempts = science / "slots" / CASE / "attempts"
    package = Path("symbolic/known_covariance")
    old = attempts / "attempt-000001"
    _write(old / "end.json", {"outcome": "interrupted"})
    _write(old / package / "member-01/outcome.json", completed)
    new = attempts / "attempt-000002" / package
    _write(new / "member-01/outcome.json", completed)
    _write(
        new / "member-02/outcome.json",
        {"status": "reference_width_indeterminate", "worker_wall_seconds": 6.75},
    )
    _write(new / "member-03/metadata.json", {"phase": "fit"})
    _write(
        new / "run_state.json",
        {"members": ["finished", "finished", "running", "planned"]},
    )
    before = {p: p.stat().st_mtime_ns for p in tmp_path.rglob("*")}
    result = json.loads(_monitor(tmp_path))
    assert {p: p.stat().st_mtime_ns for p in tmp_path.rglob("*")} == before
    assert result["technical"]["workers"]["finished"] == 1
    actual = result["science"]
    assert actual["elapsed"] == 123.25 and actual["current"] == CASE
    assert actual["planned"] == 320 and actual["checked"] == 0
    assert actual["workers"] == {
        "finished": 2,
        "errors": 1,
        "measured": 2,
        "worker_seconds": 40,
    }
    assert actual["discarded"]["finished"] == 1
    assert actual["details"][0][1][2]["phase"] == "fit"


def test_monitor_never_uses_corrupt_or_redirected_progress_as_success(tmp_path):
    output = tmp_path / "science"
    output.mkdir()
    (output / "status.json").write_text('{"phase":')
    attempts = output / "slots" / CASE / "attempts"
    attempts.parent.mkdir(parents=True)
    attempts.symlink_to(tmp_path, target_is_directory=True)
    actual = json.loads(_monitor(tmp_path))["science"]
    assert actual["workers"]["finished"] == 0
    assert actual["checked"] is None and len(actual["warnings"]) == 2


def _tool(path, script):
    path.write_text("#!/usr/bin/env bash\nset -eu\n" + script)
    path.chmod(0o755)


@pytest.fixture
def operator(tmp_path):
    projects = tmp_path / "local projects"
    checkout = projects / "ringdown-window-comparison"
    original = projects / "ringdown-main-study-run-002"
    for root in (checkout, original):
        python = root / ".venv/bin/python"
        python.parent.mkdir(parents=True)
        python.symlink_to(sys.executable)
    launcher = checkout / "scripts/run_window_comparison_manjaro.sh"
    launcher.parent.mkdir()
    launcher.write_bytes((SCRIPTS / launcher.name).read_bytes())
    tools = tmp_path / "bin"
    tools.mkdir()
    trace = tmp_path / "trace"
    trace.touch()
    _tool(
        tools / "git",
        """
dir=$PWD
if [[ $1 == -C ]]; then dir=$2; shift 2; fi
if [[ $1 == status ]]; then
    if [[ -n ${DIRTY:-} ]]; then echo " M script"; fi
    exit 0
fi
[[ "$*" == "rev-parse HEAD" ]]
case "$dir" in
    *-002) echo b13a8eef308959bffcca4cf4ffa5cc11feebf781 ;;
    *-fortsetzung) echo a1c67fc2806e2401aabf0b9a39a5eeb2a120bc0a ;;
    *-matrix) echo 1ef9622f0ba245ec1618233785b2c0d3929365ea ;;
    *) echo "$HEAD" ;;
esac
""",
    )
    _tool(
        tools / "systemd-inhibit",
        """
[[ $1 == --what=sleep:idle:handle-lid-switch && $2 == --mode=block ]]
echo inhibit >> "$TRACE"
if [[ -n ${DENIED:-} ]]; then exit 7; fi
while [[ $1 != taskset ]]; do shift; done
exec "$@"
""",
    )
    _tool(
        tools / "taskset",
        """
[[ $1 == -c && $2 == 2 ]]
echo taskset >> "$TRACE"
shift 2
exec "$@"
""",
    )
    _tool(
        tools / "uv",
        """
[[ "${*:1:6}" == 'run --locked --no-sync --python 3.12.14 python' ]]
shift 6
if [[ $1 == -c ]]; then echo 2; exit 0; fi
[[ $1 == scripts/run_python.py && $2 == scripts/run_window_comparison.py ]]
[[ $OPENBLAS_CORETYPE == Haswell && $OPENBLAS_NUM_THREADS == 1 ]]
[[ $UV_PROJECT_ENVIRONMENT == "$PWD/.venv" && $PYTHONPATH == "$PWD/src" ]]
[[ -z ${VIRTUAL_ENV:-} && -z ${NPY_DISABLE_CPU_FEATURES:-} ]]
[[ -z ${UV_PROJECT:-} && -z ${PYTHONSAFEPATH:-} ]]
echo "$3" >> "$TRACE"
if [[ $3 == "${FAIL_PHASE:-}" ]]; then exit 17; fi
if [[ $3 == technical ]]; then
    [[ $4 == --output && $5 == "$PWD/results/window-technical-manjaro-001" ]]
else
    [[ $4 == --source && $5 == "$RINGDOWN_PROJECTS/ringdown-main-study-run-002/results/main-study-manjaro-002" ]]
    [[ ${12} == --matrix && ${14} == --technical-output && ${16} == --output ]]
    [[ ${17} == "$PWD/results/window-manjaro-001" ]]
fi
""",
    )

    def run(action="run", *, expected=HEAD, **extra):
        return subprocess.run(
            ["bash", str(launcher), action, expected],
            check=False,
            cwd=tmp_path,
            env={
                **os.environ,
                "TRACE": str(trace),
                "HEAD": HEAD,
                "RINGDOWN_PROJECTS": str(projects),
                "PATH": str(tools) + os.pathsep + os.environ["PATH"],
                "NPY_DISABLE_CPU_FEATURES": "AVX512F",
                "UV_PROJECT": str(original),
                "PYTHONSAFEPATH": "1",
                **extra,
            },
            text=True,
            capture_output=True,
        )

    return run, trace, checkout / "results/window-technical-manjaro-001"


def test_full_sequence_and_replay_only(operator):
    run, trace, tech = operator
    result = run()
    assert result.returncode == 0, result.stdout + result.stderr
    assert trace.read_text().split() == [
        "inhibit",
        "taskset",
        "technical",
        "run",
        "verify",
    ]
    (tech / "final").mkdir(parents=True)
    for suffix in (
        ".zip",
        ".zip.sha256",
        "-auswertung.tar.gz",
        "-auswertung.tar.gz.sha256",
    ):
        tech.with_name(tech.name + suffix).touch()
    trace.write_text("")
    assert run("verify").returncode == 0
    assert trace.read_text().split() == ["inhibit", "taskset", "verify"]
    trace.write_text("")
    assert run().returncode == 0
    assert trace.read_text().split() == ["inhibit", "taskset", "run", "verify"]
    assert len(list(tech.parent.glob("*.log"))) == 3


@pytest.mark.parametrize(
    "flags,expected",
    [
        ({"DIRTY": "1"}, []),
        ({"expected": "b" * 40}, []),
        ({"DENIED": "1"}, ["inhibit"]),
        ({"FAIL_PHASE": "technical"}, ["inhibit", "taskset", "technical"]),
        ({"FAIL_PHASE": "run"}, ["inhibit", "taskset", "technical", "run"]),
    ],
)
def test_handoff_stops_on_error(operator, flags, expected):
    run, trace, _ = operator
    result = run(**flags)
    assert result.returncode != 0
    assert trace.read_text().split() == expected


def test_partial_preflight_is_preserved_and_missing_export_can_be_replayed(operator):
    run, trace, tech = operator
    tech.mkdir(parents=True)
    assert run().returncode != 0
    assert not trace.read_text()
    (tech / "final").mkdir()
    assert run().returncode == 0
    assert trace.read_text().split()[2:] == ["technical", "run", "verify"]
