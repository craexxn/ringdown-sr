"""Crash, retry, provenance and cost boundaries for append-only case attempts."""

import importlib
from pathlib import Path
from types import SimpleNamespace

import pytest

from ringdown_sr import assessment_publication as pub
from ringdown_sr import assessment_sources as sources


def guard():
    return pub.Consumption(pub.Deadline(60))


@pytest.fixture
def cases(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    helper = importlib.import_module("main_study_resume_cases")
    path = tmp_path / "attempts"
    path.mkdir()
    fixture = SimpleNamespace(
        attempts=path,
        helper=helper,
        prepared=SimpleNamespace(
            cases={"c1": {"signal_id": "S"}, "c2": {"signal_id": "S"}}
        ),
        launch=[],
        replays=[],
        failure=None,
    )

    def science(prepared, cid, gates, path):
        fixture.launch.append(cid)
        path.mkdir()
        call = helper.study._timing(
            0,
            helper.study._usage(),
            kind="case",
            signal_id="S",
            case_id=cid,
            status="aborted",
            error=fixture.failure,
        )
        call.update(wall_seconds=5.0, cpu_user_seconds=3.0, cpu_system_seconds=0.25)
        if fixture.failure:
            helper.study._write_exclusive(
                path / "run_state.json",
                {
                    "case": cid,
                    "signal_id": "S",
                    "status": "aborted",
                    "error": call["error"],
                },
            )
            helper.study._write_exclusive(helper.study._call_path(path), call)
            raise fixture.failure
        call.update(
            status="completed",
            source_report_sha256="bound",
            cpu_measurement_complete=True,
            error=None,
        )
        helper.study._write_exclusive(helper.study._call_path(path), call)
        helper.study._write_exclusive(
            path / "run_state.json",
            {"case": cid, "signal_id": "S", "status": "completed"},
        )

    def replay(path, prepared, cid, gates, consumption):
        fixture.replays.append(cid)
        return {
            "case": {"id": cid},
            "assessments": [],
            "search_calls": 16,
            "packages": "unused",
        }, helper.study._json(helper.study._call_path(path), consumption)

    monkeypatch.setattr(helper.study, "_run_case", science)
    monkeypatch.setattr(helper.study, "_verify_case", replay)
    fixture.science = lambda cid, number, prev=None: helper.run_next(
        path,
        cid,
        "sha",
        fixture.prepared,
        {},
        guard(),
        number=number,
        previous_inventory_sha256=prev,
    )
    fixture.inspect = lambda order=("c1", "c2"): helper.inspect_cases(
        path, order, "sha", fixture.prepared, {}, guard()
    )
    return fixture


def test_repeated_attempts_are_whole_cases_and_keep_all_costs(cases):
    cases.failure = InterruptedError("Main study interrupted by signal 15")
    with pytest.raises(InterruptedError):
        cases.science("c1", 1)
    completed, entries = cases.inspect()
    assert not completed
    assert entries[0]["outcome"] == "interrupted"
    assert entries[0]["case_call"]["cpu_measurement_complete"] is False
    assert entries[0]["case_call"]["wall_seconds"] == 5.0
    cases.failure = None
    second_root, _, _, entry = cases.science("c1", 2, entries[0]["inventory_sha256"])
    cases.science("c2", 3, entry["inventory_sha256"])
    completed, entire = cases.inspect()
    assert list(completed) == ["c1", "c2"]
    assert completed["c1"][0] == second_root
    assert set(completed["c1"][1]) == {"assessments", "case", "search_calls"}
    assert entire[:1] == entries
    assert [e["outcome"] for e in entire] == ["interrupted", "completed", "completed"]
    assert cases.launch == ["c1", "c1", "c2"]
    assert cases.replays == ["c1", "c2", "c1", "c2"]
    with pytest.raises(ValueError, match="order or registration"):
        cases.inspect(("c2", "c1"))


@pytest.mark.parametrize(
    "failure",
    [
        ValueError("Contradictory predictions"),
        ValueError("Incomplete worker replay after a reference width finding."),
        TimeoutError("Assessment deadline exceeded."),
    ],
)
def test_unexpected_failures_stop_all_further_attempts(cases, failure):
    cases.failure = failure
    with pytest.raises(type(failure)):
        cases.science("c1", 1)
    with pytest.raises(ValueError):
        cases.inspect()
    assert cases.launch == ["c1"]
    assert (cases.attempts / "attempt-000001" / "c1-call.json").is_file()


@pytest.mark.parametrize(
    ("evidence", "message"),
    [
        (
            {"metadata.json": {"error": "ValueError: wrong native options"}},
            "partial worker error",
        ),
        ({"metadata.json": {"phase": "failed"}}, "worker failure diagnosis"),
        ({"metadata.json": {}, "outcome.json": {"status": "other"}}, "worker outcome"),
    ],
)
def test_ordinary_interrupt_cannot_hide_prior_worker_contradiction(
    cases, monkeypatch, evidence, message
):
    original = cases.helper.study._run_case

    def mixed(prepared, cid, gates, path):
        try:
            original(prepared, cid, gates, path)
        finally:
            w = path / "symbolic" / "ordinary" / "member-01"
            w.mkdir(parents=True)
            for name, value in evidence.items():
                (w / name).write_bytes(sources.json_bytes(value))

    monkeypatch.setattr(cases.helper.study, "_run_case", mixed)
    cases.failure = KeyboardInterrupt()
    with pytest.raises(KeyboardInterrupt):
        cases.science("c1", 1)
    with pytest.raises(ValueError, match=message):
        cases.inspect()


def test_locked_publication_retains_independent_failure_after_interrupt(
    cases, monkeypatch
):
    original = cases.helper.study._run_case

    def interrupted_revoke(prepared, cid, gates, path):
        try:
            original(prepared, cid, gates, path)
        finally:
            completion = path / "completion"
            completion.mkdir()
            (completion / pub.LOCK).touch()
            (completion / pub.REPORT).write_bytes(
                sources.json_bytes(
                    {"status": "failed", "error": "ValueError: invalid replay"}
                )
            )

    monkeypatch.setattr(cases.helper.study, "_run_case", interrupted_revoke)
    cases.failure = InterruptedError("Main study interrupted by signal 15")
    with pytest.raises(InterruptedError):
        cases.science("c1", 1)
    with pytest.raises(ValueError, match="Conflicting failure"):
        cases.inspect()


def test_closed_width_member_allows_subsequent_operational_interruption(
    cases, monkeypatch
):
    profile = cases.helper.study.search.profile
    original = cases.helper.study._run_case
    replayed = []

    def interrupted(prepared, cid, gates, path):
        try:
            original(prepared, cid, gates, path)
        finally:
            member = path / "symbolic" / "ordinary" / "member-01"
            member.mkdir(parents=True)
            (member / profile.WIDTH_MARKER).touch()
            (member / profile.WIDTH_FRONT).write_text("[]")
            (member / "metadata.json").write_bytes(
                sources.json_bytes(
                    {"phase": profile.WIDTH_STATUS, "fit_wall_seconds": 8.25}
                )
            )
            (member / "outcome.json").write_bytes(
                sources.json_bytes({"status": profile.WIDTH_STATUS})
            )

    def verified(member):
        replayed.append(member.name)
        return {"status": profile.WIDTH_STATUS}

    monkeypatch.setattr(cases.helper.study, "_run_case", interrupted)
    monkeypatch.setattr(profile, "verify_member", verified)
    cases.failure = InterruptedError("Main study interrupted by signal 15")
    with pytest.raises(InterruptedError):
        cases.science("c1", 1)
    complete, entries = cases.inspect()
    assert not complete
    assert replayed == ["member-01"]
    assert entries[0]["outcome"] == "interrupted"
    assert entries[0]["partial_costs"][0]["fit_wall_seconds"] == 8.25


def test_second_signal_reuse_must_be_bound_to_the_verified_first_section(cases):
    sid = cases.helper.study.SIGNALS[1]
    cases.prepared.cases["c1"]["signal_id"] = sid
    cases.science("c1", 1)
    params = (cases.attempts, ["c1"], "global", cases.prepared, {}, guard())
    bound, _ = cases.helper.inspect_cases(
        *params, second_signal_binding=lambda cid: "sha"
    )
    assert list(bound) == ["c1"]
    with pytest.raises(ValueError, match="order or registration"):
        cases.helper.inspect_cases(
            *params, second_signal_binding=lambda cid: "different"
        )


def test_restart_after_power_loss_preserves_unknown_inclusive_cost_and_measured_parts(
    cases, monkeypatch
):
    # Simulate power loss before the process could store either terminal receipt.
    cases.failure = KeyboardInterrupt()
    with pytest.raises(KeyboardInterrupt):
        cases.science("c1", 1)
    d = cases.attempts / "attempt-000001"
    (d / "end.json").unlink()
    (d / "c1-call.json").unlink()
    (d / "c1" / "run_state.json").write_bytes(
        sources.json_bytes({"status": "running", "case": "c1", "signal_id": "S"})
    )
    w = d / "c1" / "symbolic" / "ordinary" / "member-01"
    w.mkdir(parents=True)
    (w / "metadata.json").write_bytes(
        sources.json_bytes({"phase": "replay", "fit_wall_seconds": 3.25})
    )
    with pytest.raises(ValueError, match="operational interruption"):
        cases.inspect()
    monkeypatch.setattr(cases.helper, "_boot_id", lambda: "new boot")
    closed, entries = cases.inspect()
    assert not closed
    assert entries[0]["outcome"] == "unclean_shutdown"
    assert entries[0]["case_call"] is None
    assert entries[0]["partial_costs"][0]["fit_wall_seconds"] == 3.25
    assert entries[0]["partial_costs"][0]["cpu_user_seconds"] is None
    (w / "width_observed").touch()
    with pytest.raises(ValueError, match="width diagnosis"):
        cases.inspect()


def test_tamper_and_missing_middle_attempt_halt_replay(cases):
    _, _, _, first = cases.science("c1", 1)
    cases.science("c2", 2, first["inventory_sha256"])
    d = cases.attempts / "attempt-000001"
    (d / "c1" / "run_state.json").write_text("{}")
    with pytest.raises(ValueError, match="originals changed"):
        cases.inspect()
    d.rename(cases.attempts / "attempt-000003")
    with pytest.raises(ValueError, match="gap"):
        cases.inspect()


def test_staged_intent_does_not_count_as_a_case(cases):
    stage = cases.attempts / ".stage-interrupted"
    stage.mkdir()
    (stage / "intent.json").write_text("{")
    assert cases.inspect() == ({}, [])
    (stage / "c1").mkdir()
    with pytest.raises(ValueError, match="unpublished"):
        cases.inspect()
