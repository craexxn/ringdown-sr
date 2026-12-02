"""Reproduce the original-verifier boundary and source overlap for the supplement."""

import importlib
import json
import os
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from ringdown_sr import assessment_publication as publication
from ringdown_sr import assessment_sources as sources

ROOT = Path(__file__).resolve().parents[1]


def git(path, *args):
    return subprocess.check_output(["git", "-C", str(path), *args], text=True).strip()


def repository(path, files):
    path.mkdir()
    git(path, "init", "-q")
    for name, content in files.items():
        dest = path / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(content)
    git(path, "add", ".")
    git(
        path,
        "-c",
        "user.name=Test",
        "-c",
        "user.email=test@example.org",
        "commit",
        "-qm",
        "Fixture",
    )
    return git(path, "rev-parse", "HEAD")


def guard():
    return publication.Consumption(publication.Deadline(120))


@pytest.fixture
def module(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "scripts"))
    return importlib.import_module("matrix_supplement_source")


@pytest.fixture
def published(tmp_path, monkeypatch, module):
    science = tmp_path / "science"
    old = tmp_path / "old controller"
    sci_head = repository(science, {"src/from_science.py": 'NAME="pinned"\n'})
    programs = {p: "\n" for p in module.CONTROLLER_FILES}
    programs["scripts/main_study_resume_cases.py"] = 'ORIGIN = "original controller"\n'
    programs["scripts/run_main_study_resume.py"] = (
        "import os, sys\n"
        "from pathlib import Path\n"
        "import from_science\n"
        "import main_study_resume_cases as cases\n"
        "assert cases.ORIGIN=='original controller' and from_science.NAME=='pinned'\n"
        "assert sys.argv[1:3] == ['verify','--source'] and sys.argv[4] == '--output'\n"
        "assert Path.cwd() == Path(from_science.__file__).parents[1]\n"
        "assert 'VIRTUAL_ENV' not in os.environ and sys.dont_write_bytecode\n"
        "assert (Path(sys.argv[5])/'final/results.json').is_file()\n"
        "print('pinned read-only verifier executed')\n"
    )
    old_head = repository(old, programs)
    monkeypatch.setattr(module, "SCIENCE", sci_head)
    monkeypatch.setattr(module, "CONTINUATION", old_head)
    monkeypatch.setattr(sources, "ROOT", science)
    monkeypatch.setenv("PYTHONPATH", str(ROOT / "scripts"))
    monkeypatch.setenv("VIRTUAL_ENV", "editor")
    source = tmp_path / "original"
    continuation = tmp_path / "completed"
    source.mkdir()
    (continuation / "final").mkdir(parents=True)
    sections = {}
    cases = {}
    for sig in module.study.SIGNALS:
        section = {"cases": {}, "assessments": []}
        for n in range(module.study.CASE_COUNT):
            cid = f"{sig}-case-{n:02}"
            section["cases"][cid] = {}
            cases[cid] = {"signal_id": sig}
            for c in module.study.ARMS:
                section["assessments"].append(
                    {
                        "source_identity": {
                            "case_id": cid,
                            "signal_id": sig,
                            "condition": c,
                        }
                    }
                )
        sections[sig] = section
    prepared = SimpleNamespace(
        manifest={"software": {"software_commit": sci_head}}, cases=cases
    )
    source_info = {
        "preparation_sha256": module.study._binding(prepared),
        "technical_report_sha256": "a" * 64,
    }
    registry = {
        "controller": {
            "controller_commit": old_head,
            "scientific_commit": sci_head,
            "controller_file_sha256": module._file_digests(
                old, old_head, module.CONTROLLER_FILES
            ),
        },
        "source": source_info,
    }
    reg_bytes = sources.json_bytes(registry)
    (continuation / "registration.json").write_bytes(reg_bytes)
    result = {
        "format": module.RESULT_FORMAT,
        "status": "completed",
        "source_receipt": source_info,
        "sections": sections,
        "continuation_registration_sha256": sources.sha256(reg_bytes),
        "required_shared_archive": {"name": "example.tar.gz", "sha256": "b" * 64},
    }
    result_path = continuation / "final/results.json"
    result_path.write_bytes(sources.json_bytes(result))
    monkeypatch.setattr(module.study.inputs, "verify_inputs", lambda p, g: prepared)
    monkeypatch.setattr(module.study, "_scientific", lambda p: None)
    monkeypatch.setattr(
        module.study, "_gates", lambda p, t, g: {"technical_report_sha256": "a" * 64}
    )
    return SimpleNamespace(
        source=source,
        continued=continuation,
        old=old,
        science=science,
        result=result,
        result_path=result_path,
        prepared=prepared,
        input=(source, continuation, old),
    )


def test_completed_source_is_verified_out_of_process_and_inputs_stay_bound(
    module, published, capfd
):
    original = published.result_path.read_bytes()
    check = guard()
    prepared, gates, report, receipt = module.load_baseline(*published.input, check)
    assert prepared is published.prepared
    assert receipt["results_sha256"] == sources.sha256(original)
    assert (
        receipt["preparation_sha256"]
        == published.result["source_receipt"]["preparation_sha256"]
    )
    assert gates["technical_report_sha256"] == receipt["technical_report_sha256"]
    assert "pinned read-only verifier executed" in capfd.readouterr().out
    imported = module.imported_records(report)
    assert len(imported) == 160
    assert all(cid.startswith("signal_200_4ms") for cid, _ in imported)
    assert {c for _, c in imported} == set(module.study.ARMS)
    assert published.result_path.read_bytes() == original
    published.result_path.write_text("{}")
    with pytest.raises(ValueError, match="Consumed file changed"):
        check.check()


@pytest.mark.parametrize(
    "change",
    ["dirty", "redirected", "unregistered", "incomplete", "old-head", "skip-worktree"],
)
def test_suspect_source_stops_before_external_replay(
    module, published, monkeypatch, change
):
    if change == "dirty":
        (published.old / "extra").write_text("extra")
    elif change == "redirected":
        new = published.continued / "other.json"
        published.result_path.rename(new)
        published.result_path.symlink_to(new)
    elif change in ("unregistered", "incomplete"):
        if change == "unregistered":
            published.result["continuation_registration_sha256"] = "0" * 64
        else:
            published.result["status"] = "partial"
        published.result_path.write_bytes(sources.json_bytes(published.result))
    elif change == "old-head":
        monkeypatch.setattr(module, "CONTINUATION", "1" * 40)
    else:
        script = "scripts/run_main_study_resume.py"
        git(published.old, "update-index", "--skip-worktree", script)
        (published.old / script).write_text("raise SystemExit(0)")
    monkeypatch.setattr(
        module, "_verify_published", lambda *a: pytest.fail("unbound source")
    )
    with pytest.raises(ValueError):
        module.load_baseline(*published.input, guard())


def test_failed_external_replay_and_substitution_cannot_authorize_import(
    module, published, monkeypatch
):
    def fail(*args):
        raise subprocess.CalledProcessError(1, ["verify"])

    monkeypatch.setattr(module, "_verify_published", fail)
    with pytest.raises(subprocess.CalledProcessError):
        module.load_baseline(*published.input, guard())
    monkeypatch.setattr(
        module,
        "_verify_published",
        lambda *args: published.result_path.write_text("{}"),
    )
    with pytest.raises(ValueError, match="Consumed file changed"):
        module.load_baseline(*published.input, guard())


def test_planning_uses_scientific_inputs_without_completed_result(module, published):
    published.result_path.unlink()
    assert module.load_inputs(published.source, guard()) is published.prepared
    published.prepared.manifest["software"]["software_commit"] = "0" * 40
    with pytest.raises(ValueError, match="execution"):
        module.load_inputs(published.source, guard())


def test_duplicate_overlapping_slot_or_missing_250_case_is_rejected(module, published):
    report = published.result
    records = report["sections"][module.study.SIGNALS[0]]["assessments"]
    records[-1] = records[0]
    with pytest.raises(ValueError, match="baseline slot"):
        module.imported_records(report)
    section = report["sections"][module.study.SIGNALS[-1]]
    section["cases"].pop(next(iter(section["cases"])))
    published.result_path.write_bytes(sources.json_bytes(report))
    with pytest.raises(ValueError, match="signal cases"):
        module.load_baseline(*published.input, guard())


def test_runtime_freezes_the_method_files_and_original_environment(
    module, published, monkeypatch, tmp_path
):
    supplement = tmp_path / "supplement"
    files = {
        "scripts/run_matrix_supplement.py": "\n",
        "scripts/matrix_supplement_method.py": "VALUE=1\n",
        "scripts/main_study_resume_cases.py": "# Shared persistence helper\n",
        "scripts/run_matrix_supplement_manjaro.sh": "exit 0\n",
        module.PROTOCOL: "Protokoll\n",
    }
    head = repository(supplement, files)
    (published.science / ".venv").symlink_to(sys.prefix, target_is_directory=True)
    git(published.science, "config", "core.excludesFile", str(tmp_path / "excludes"))
    (tmp_path / "excludes").write_text(".venv\n")
    monkeypatch.setattr(module, "ROOT", supplement)
    runtime = module.validate_runtime()
    assert runtime["supplement_commit"] == head
    assert runtime["implementation_sha256"] == {
        p: sources.sha256(v.encode()) for p, v in files.items()
    }
    (supplement / module.PROTOCOL).write_text("changed")
    with pytest.raises(ValueError, match="Uncommitted"):
        module.validate_runtime()


@pytest.mark.parametrize(
    "action,guards",
    [
        ("plan", ["taskset"]),
        ("preflight", ["inhibit", "taskset"]),
        ("run", ["inhibit", "taskset"]),
        ("verify", ["taskset"]),
        ("status", []),
    ],
)
def test_shell_selects_original_python_and_absolute_paths(action, guards, tmp_path):
    from test_main_study_resume_wrapper import write_tool

    science = tmp_path / "old science"
    source = science / "results/original"
    source.mkdir(parents=True)
    python = science / ".venv/bin/python"
    python.parent.mkdir(parents=True)
    python.symlink_to(sys.executable)
    scripts = tmp_path / "supplement/scripts"
    scripts.mkdir(parents=True)
    wrapper = scripts / "run_matrix_supplement_manjaro.sh"
    wrapper.write_bytes((ROOT / "scripts" / wrapper.name).read_bytes())
    (scripts / "run_matrix_supplement.py").write_text(
        "import os, sys, json\n"
        "print(json.dumps([os.getcwd(), sys.executable, sys.argv[1:], "
        "os.environ['PYTHONPATH'], os.environ.get('VIRTUAL_ENV'), "
        "os.environ['OPENBLAS_NUM_THREADS'], sys.dont_write_bytecode]))\n"
    )
    tools = tmp_path / "bin"
    tools.mkdir()
    write_tool(
        tools / "git",
        'case "$4" in --show-toplevel) echo "$SCI";; HEAD) echo b13a8eef308959bffcca4cf4ffa5cc11feebf781;; *) exit 1;; esac',
    )
    write_tool(
        tools / "uv",
        '[[ $1 == run && $2 == --locked && $3 == --no-sync ]]; shift 3; exec "$@"',
    )
    write_tool(
        tools / "taskset",
        'echo taskset >> "$TRACE"; [[ $1 == -c ]]; shift 2; exec "$@"',
    )
    write_tool(
        tools / "systemd-inhibit",
        'echo inhibit >> "$TRACE"; [[ $1 == --what=sleep:idle:handle-lid-switch ]]; while [[ $1 != taskset ]]; do shift; done; exec "$@"',
    )
    trace = tmp_path / "trace"
    trace.touch()
    args = ["--source", "old science/results/original", "--output", "new run"]
    expected = ["--source", str(source), "--output", str(tmp_path / "new run")]
    if action in ("run", "verify"):
        args += ["--original-controller", "controller", "--continuation", "continued"]
        expected += [
            "--original-controller",
            str(tmp_path / "controller"),
            "--continuation",
            str(tmp_path / "continued"),
        ]
    proc = subprocess.run(
        ["bash", str(wrapper), action, *args],
        cwd=tmp_path,
        env={
            **os.environ,
            "PATH": str(tools) + os.pathsep + os.environ["PATH"],
            "SCI": str(science),
            "TRACE": str(trace),
            "VIRTUAL_ENV": "irrelevant",
            "PYTHONPATH": "irrelevant",
        },
        capture_output=True,
        text=True,
        check=True,
    )
    assert json.loads(proc.stdout) == [
        str(science),
        str(python),
        [action, *expected],
        str(science / "src"),
        None,
        "1",
        True,
    ]
    assert trace.read_text().splitlines() == guards
