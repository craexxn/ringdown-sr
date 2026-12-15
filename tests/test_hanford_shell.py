"""Check the H1 operator handoff with synthetic receipts and a dummy driver only."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
HEAD = "a" * 40
CASE = "h1-02-f200-n205-E64"


def _write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data))


def _monitor(root, *options):
    return subprocess.check_output(
        [
            sys.executable,
            "-B",
            str(SCRIPTS / "watch_hanford_case.py"),
            "--once",
            *options,
        ],
        cwd=root,
        text=True,
    )


def test_monitor_uses_saved_receipts_and_separates_interrupted_work(tmp_path):
    result = json.loads(_monitor(tmp_path, "--json"))
    assert not list(tmp_path.iterdir())
    assert result["science"]["planned"] == 224
    assert result["technical"]["planned"] == 8
    root = tmp_path / "results"
    tech = root / "hanford-case-technical-manjaro-001"
    science = root / "hanford-case-manjaro-001"
    complete = {"status": "completed", "worker_wall_seconds": 39.5}
    _write(tech / "slots/h1-00-f250-n103-O/outcome.json", complete)
    _write(tech / "slots/h1-00-f200-n103-E64/metadata.json", {"phase": "fit"})
    _write(
        science / "status.json",
        {
            "technical": False,
            "planned": 56,
            "slots_checked": 8,
            "completed": 7,
            "failed": 1,
            "current": CASE,
            "elapsed_seconds": 360.0,
        },
    )
    attempts = science / "slots" / CASE / "attempts"
    old = attempts / "attempt-000001"
    _write(old / "end.json", {"outcome": "interrupted"})
    _write(old / "symbolic/e64/member-01/outcome.json", complete)
    live = attempts / "attempt-000002/symbolic/e64"
    _write(
        live / "member-01/outcome.json",
        {
            "status": "reference_width_indeterminate",
            "worker_wall_seconds": 4.25,
        },
    )
    _write(live / "member-02/metadata.json", {"phase": "fit"})
    _write(
        live / "run_state.json",
        {"members": ["finished", "running", "planned", "planned"]},
    )
    _write(
        science
        / "slots/h1-01-f200-n103-O/attempts/attempt-000001/symbolic/o/member-01/outcome.json",
        complete,
    )
    before = {p: p.stat().st_mtime_ns for p in tmp_path.rglob("*")}
    result = json.loads(_monitor(tmp_path, "--json"))
    assert result["technical"]["workers"]["finished"] == 1
    actual = result["science"]
    assert actual["checked"] == 8 and actual["failed"] == 1
    assert actual["current"] == CASE and actual["elapsed"] == 360
    assert actual["workers"] == {
        "finished": 2,
        "errors": 1,
        "measured": 2,
        "worker_seconds": 43.75,
    }
    assert actual["discarded"]["finished"] == 1
    screen = _monitor(tmp_path)
    assert "gestartet (fit)" in screen
    assert "Zeitpunkte vollständig geprüft 1/7" in screen
    assert "Worker beendet 2/224" in screen and "running (fit)" in screen
    assert "Referenzintervall zu breit" in screen
    assert {p: p.stat().st_mtime_ns for p in tmp_path.rglob("*")} == before


def test_monitor_rejects_mismatched_redirected_or_malformed_progress(tmp_path):
    output = tmp_path / "science"
    _write(output / "status.json", {"technical": True, "slots_checked": 56})
    attempts = output / "slots" / CASE / "attempts"
    attempts.parent.mkdir(parents=True)
    attempts.symlink_to(tmp_path, target_is_directory=True)
    tech = tmp_path / "tech/slots/h1-00-f200-n205-O"
    _write(tech / "outcome.json", {"status": ["completed"]})
    data = json.loads(
        _monitor(
            tmp_path, "--json", "--output", "science", "--technical-output", "tech"
        )
    )
    assert data["science"]["checked"] is None
    assert len(data["science"]["warnings"]) == 2
    assert data["technical"]["warnings"]
    assert data["technical"]["workers"]["finished"] == 0


def _tool(path, script):
    path.write_text("#!/usr/bin/env bash\nset -eu\n" + script)
    path.chmod(0o755)


@pytest.fixture
def operator(tmp_path):
    checkout = tmp_path / "H1 checkout"
    python = checkout / ".venv/bin/python"
    python.parent.mkdir(parents=True)
    python.symlink_to(sys.executable)
    launcher = checkout / "scripts/run_hanford_case_manjaro.sh"
    launcher.parent.mkdir()
    launcher.write_bytes((SCRIPTS / launcher.name).read_bytes())
    inputs = tmp_path / "input files"
    inputs.mkdir()
    for name in ("hanford-messdaten-20261212-075225Z.zip", "hanford-e64-001.zip"):
        (inputs / name).touch()
    tools = tmp_path / "bin"
    tools.mkdir()
    trace = tmp_path / "trace"
    trace.touch()
    _tool(
        tools / "git",
        """
if [[ $1 == status ]]; then
    if [[ -n ${DIRTY:-} ]]; then echo " M script"; fi
    exit 0
fi
[[ "$*" == "rev-parse HEAD" ]]
echo "$HEAD"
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
    # Exercise the actual feature selection with a stub for NumPy's host report.
    (tools / "numpy.py").write_text("""
import os
def show_config(mode):
    assert mode == 'dicts'
    return {'SIMD Extensions': {'found': os.environ['SUPPORTED'].split(',')}}
""")
    _tool(
        tools / "uv",
        """
[[ "${*:1:6}" == 'run --locked --no-sync --python 3.12.14 python' ]]
shift 6
if [[ $1 == -c ]]; then
    if [[ $2 == *show_config* ]]; then
        [[ -z ${NPY_DISABLE_CPU_FEATURES:-} && -z ${NPY_ENABLE_CPU_FEATURES:-} ]]
        PYTHONPATH=$STUBS "$PWD/.venv/bin/python" -S -c "$2"
    else
        echo 2
    fi
    exit 0
fi
[[ $1 == scripts/run_python.py && $2 == scripts/run_hanford_case.py ]]
[[ $OPENBLAS_CORETYPE == Haswell && $OPENBLAS_NUM_THREADS == 1 ]]
[[ $UV_PROJECT_ENVIRONMENT == "$PWD/.venv" && $PYTHONPATH == "$PWD/src" ]]
[[ -z ${VIRTUAL_ENV:-} && -z ${UV_PROJECT:-} && -z ${PYTHONSAFEPATH:-} ]]
[[ ${NPY_DISABLE_CPU_FEATURES:-} == "$DISABLED" ]]
[[ $4 == --output && $6 == --measurements && $8 == --development ]]
[[ $7 == "$INPUTS/hanford-messdaten-20261212-075225Z.zip" && $9 == "$INPUTS/hanford-e64-001.zip" ]]
tech="$PWD/results/hanford-case-technical-manjaro-$NUMBER"
if [[ $3 == *technical ]]; then
    [[ $# == 9 && $5 == "$tech" ]]
else
    [[ $# == 13 && $5 == "$PWD/results/hanford-case-manjaro-001" ]]
    [[ ${10} == --technical-output && ${11} == "$tech" ]]
    [[ ${12} == --execution-commit && ${13} == "$HEAD" ]]
fi
echo "$3" >> "$TRACE"
if [[ $3 == "${FAIL_PHASE:-}" ]]; then exit 17; fi
""",
    )

    def run(action="technical", *, expected=HEAD, number=None, **extra):
        trace.write_text("")
        return subprocess.run(
            [
                "bash",
                str(launcher),
                action,
                expected,
                inputs.name,
                *([number] if number else []),
            ],
            check=False,
            cwd=tmp_path,
            env={
                **os.environ,
                "TRACE": str(trace),
                "HEAD": HEAD,
                "STUBS": str(tools),
                "INPUTS": str(inputs),
                "NUMBER": number or "001",
                "PATH": str(tools) + os.pathsep + os.environ["PATH"],
                "NPY_ENABLE_CPU_FEATURES": "forced",
                "NPY_DISABLE_CPU_FEATURES": "inherited",
                "SUPPORTED": "X86_V3,X86_V4,AVX512_ICL",
                "DISABLED": "AVX512_ICL,X86_V4",
                "UV_PROJECT": str(inputs),
                "PYTHONSAFEPATH": "1",
                **extra,
            },
            text=True,
            capture_output=True,
        )

    return run, trace, checkout / "results/hanford-case-technical-manjaro-001"


def _publish_technical(tech):
    (tech / "final").mkdir(parents=True)
    for suffix in (
        ".zip",
        ".zip.sha256",
        "-auswertung.tar.gz",
        "-auswertung.tar.gz.sha256",
    ):
        tech.with_name(tech.name + suffix).touch()


def test_explicit_science_action_and_read_only_verification(operator):
    run, trace, tech = operator
    assert run("run").returncode != 0 and not trace.read_text()
    result = run("technical")
    assert result.returncode == 0, result.stdout + result.stderr
    assert trace.read_text().split() == [
        "inhibit",
        "taskset",
        "technical",
        "verify-technical",
    ]
    assert "NPY_DISABLE_CPU_FEATURES=AVX512_ICL,X86_V4" in result.stdout
    _publish_technical(tech)
    assert run("verify-technical").returncode == 0
    assert trace.read_text().split() == ["inhibit", "taskset", "verify-technical"]
    assert run("run").returncode == 0
    assert trace.read_text().split() == ["inhibit", "taskset", "run", "verify"]
    (tech.parent / "hanford-case-manjaro-001/final").mkdir(parents=True)
    assert run("verify").returncode == 0
    assert trace.read_text().split() == ["inhibit", "taskset", "verify"]
    assert len(list(tech.parent.glob("*.log"))) == 4


@pytest.mark.parametrize(
    "supported, disabled",
    [
        ("X86_V3", ""),
        ("X86_V3,X86_V4,AVX512_ICL,AVX512_SPR", "AVX512_SPR,AVX512_ICL,X86_V4"),
    ],
)
def test_feature_mask_and_alternate_technical_directory(operator, supported, disabled):
    run, trace, _ = operator
    result = run(number="005", SUPPORTED=supported, DISABLED=disabled)
    assert result.returncode == 0, result.stdout + result.stderr
    assert trace.read_text().split()[-1] == "verify-technical"


@pytest.mark.parametrize(
    "flags,expected",
    [
        ({"DIRTY": "1"}, []),
        ({"expected": "b" * 40}, []),
        ({"number": "../"}, []),
        ({"DENIED": "1"}, ["inhibit"]),
        ({"FAIL_PHASE": "technical"}, ["inhibit", "taskset", "technical"]),
        ({"action": "run", "FAIL_PHASE": "run"}, ["inhibit", "taskset", "run"]),
    ],
)
def test_unsafe_or_failed_launch_stops_before_next_stage(operator, flags, expected):
    run, trace, tech = operator
    if flags.get("action") == "run":
        _publish_technical(tech)
    result = run(**flags)
    assert result.returncode != 0
    assert trace.read_text().split() == expected


def test_interrupted_technical_work_is_preserved_and_exports_can_be_repaired(operator):
    run, trace, tech = operator
    tech.mkdir(parents=True)
    assert run("technical").returncode != 0 and not trace.read_text()
    (tech / "final").mkdir()
    assert run("run").returncode != 0 and not trace.read_text()
    assert run("technical").returncode == 0
    assert trace.read_text().split() == [
        "inhibit",
        "taskset",
        "technical",
        "verify-technical",
    ]
