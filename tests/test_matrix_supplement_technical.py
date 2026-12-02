"""Verify exact power and covariance bindings across four native-worker boundaries."""

import importlib
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from ringdown_sr import assessment_publication as publication
from ringdown_sr import assessment_sources as sources
from ringdown_sr import main_study as study


@pytest.fixture
def probe(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    module = importlib.import_module("matrix_supplement_technical")
    source, output = tmp_path / "source", tmp_path / "preflight"
    original = source / "technical/completion" / publication.REPORT
    environment = {"cpu": "bound", "threads": 1}
    software = {"software_commit": module.SCIENCE_COMMIT, "source_sha256": {}}
    parent = {
        "status": "completed",
        "niterations": 10,
        "n_samples": 103,
        "search_calls": 8,
        "prediction_failure_policy": module.search.WIDTH_POLICY,
        "numerical_environment": environment,
        "software": software,
    }
    original.parent.mkdir(parents=True)
    original.write_bytes(sources.json_bytes(parent))
    gates = {
        "technical_report_sha256": sources.sha256(original.read_bytes()),
        "numerical_environment": environment,
    }
    specs = study.inputs.case_specs(purpose="technical")
    prepared = SimpleNamespace(
        manifest={"technical": True, "purpose": "technical", "software": software},
        cases={s["id"]: s for s in specs},
    )
    monkeypatch.setattr(study.inputs, "verify_inputs", lambda path, guard: prepared)
    monkeypatch.setattr(study.technical, "verify", lambda path, consumed: parent)
    monkeypatch.setattr(
        study.inputs,
        "read_case",
        lambda p, cid, guard: SimpleNamespace(
            spec=p.cases[cid],
            record={"arm_status": {arm: "ready" for arm in study.ARMS}},
        ),
    )
    plan = {
        "signals": {
            sid: {
                "levels": {
                    "reference": {"sigma": 0.05 + i * 0.01},
                    "higher_noise": {"sigma": 2 * (0.05 + i * 0.01)},
                }
            }
            for i, sid in enumerate(study.SIGNALS)
        }
    }

    def derive(p, case, sigma, durations, *, clock):
        assert p is prepared and durations == (512,)
        index = study.SIGNALS.index(case.spec["signal_id"])
        times = np.arange(103, dtype=float) / 4096
        arrays = {
            "time_s": times,
            "observed": index + sigma + times,
            "covariance": np.eye(103) * sigma**2,
        }
        return {
            "estimated_512s": (
                arrays,
                {
                    "status": "ready",
                    "reason": None,
                    "target_sigma_hex": sigma.hex(),
                    "background_prefix": {"sample_start": 0, "sample_stop": 512 * 4096},
                },
            )
        }

    monkeypatch.setattr(module, "derive", derive)
    provenance = {
        "git": {
            "available": True,
            "commit": module.SCIENCE_COMMIT,
            "dirty": False,
            "changes": [],
        },
        "python_source_sha256": {},
        "python_source_set_sha256": module._digest({}),
        "project_file_sha256": {},
    }
    monkeypatch.setattr(module.profile.symbolic, "_provenance", lambda: provenance)
    calls, change = [], {}

    def worker(member, *, deadline):
        assert 0 < deadline - module.time.monotonic() <= study.technical.WORKER_SECONDS
        # All four distinct sets of input bytes must be prepared before the first search.
        assert len(list(member.parents[2].glob("workers/*/*/request.json"))) == 4
        request, _, manifest = module.profile.verify_prepared(member)
        calls.append((member.parent.name, member.name, request["seed"]))
        record = {
            "format": request["format"],
            "profile": request["profile"],
            "technical": request["technical"],
            "requested_iterations": request["budget"]["niterations"],
            "status": "completed",
            "seed": request["seed"],
            "input_fingerprints": manifest["input_fingerprints"],
            "provenance": manifest["provenance"],
            "numerical_environment": environment,
            "costs": {k: 1 for k in module.costs.COST_FIELDS},
        }
        record.update(change)
        (member / "test-outcome.json").write_bytes(sources.json_bytes(record))

    monkeypatch.setattr(module.profile, "run_member", worker)
    monkeypatch.setattr(
        module.profile,
        "verify_member",
        lambda d: module.profile.read(d, "test-outcome.json"),
    )
    return SimpleNamespace(
        module=module,
        args=(source, output, plan, gates),
        output=output,
        specs=specs,
        calls=calls,
        change=change,
        original=original,
    )


def test_complete_gate_replays_without_any_search_or_write(probe):
    p = probe
    receipt = p.module.preflight(*p.args)
    assert receipt["search_calls"] == 4 and receipt["niterations"] == 10
    assert receipt["scientific_success_assessed"] is False
    assert p.calls == [
        (s["signal_id"], level, s["search_seeds"][0])
        for s in p.specs
        for level in p.module.LEVELS
    ]
    assert all(
        len(
            {
                slot["input_fingerprints"][role]["sha256"]
                for slot in receipt["members"].values()
            }
        )
        == 4
        for role in ("observed", "covariance")
    )
    before = study._tree_hashes(p.output)
    mtime = (p.output / "receipt.json").stat().st_mtime_ns
    assert (
        p.module.preflight(*p.args, verify_only=True)
        == p.module.preflight(*p.args)
        == receipt
    )
    assert len(p.calls) == 4 and study._tree_hashes(p.output) == before
    assert (p.output / "receipt.json").stat().st_mtime_ns == mtime
    (p.output / "workers" / study.SIGNALS[0] / "reference/worker.log").write_text(
        "new bytes"
    )
    with pytest.raises(ValueError, match="receipt differs"):
        p.module.preflight(*p.args, verify_only=True)
    assert len(p.calls) == 4


@pytest.mark.parametrize(
    "change",
    [
        {"format": "ordinary"},
        {"requested_iterations": 1000},
        {"technical": False},
        {"seed": 1},
        {"status": "withheld"},
        {"input_fingerprints": {}},
        {"numerical_environment": {"cpu": "different", "threads": 1}},
        {"provenance": {}},
    ],
)
def test_mismatched_native_record_prevents_publication(probe, change):
    probe.change.update(change)
    with pytest.raises(ValueError):
        probe.module.preflight(*probe.args)
    assert not probe.output.exists()
    assert list(probe.output.parent.glob(".technical-attempt-*/workers"))


def test_interrupted_attempt_blocks_verification_and_new_searches(probe, monkeypatch):
    p = probe
    run_member = p.module.profile.run_member
    fsync = p.module._fsync
    synced = []

    def remember_sync(path):
        fsync(path)
        synced.append(path)

    def interrupted(member, *, deadline):
        assert p.output.parent in synced
        run_member(member, deadline=deadline)
        raise KeyboardInterrupt

    with monkeypatch.context() as m:
        m.setattr(p.module, "_fsync", remember_sync)
        m.setattr(p.module.profile, "run_member", interrupted)
        with pytest.raises(KeyboardInterrupt) as first:
            p.module.preflight(*p.args)
    (attempt,) = p.output.parent.glob(".technical-attempt-*")
    assert str(attempt) in first.value.__notes__[0]
    evidence = study._tree_hashes(attempt)
    for verify_only in (True, False):
        with pytest.raises(ValueError, match="Unresolved technical attempt") as retry:
            p.module.preflight(*p.args, verify_only=verify_only)
        assert str(attempt) in str(retry.value)
    assert len(p.calls) == 1
    assert list(p.output.parent.glob(".technical-attempt-*")) == [attempt]
    assert not p.output.exists() and study._tree_hashes(attempt) == evidence


def test_completed_gate_cannot_hide_other_retained_attempts(probe):
    probe.module.preflight(*probe.args)
    paths = [
        probe.output.parent / ".technical-attempt-earlier",
        probe.output.parent / ".technical-attempt-dangling",
    ]
    paths[0].mkdir()
    paths[1].symlink_to("missing")
    with pytest.raises(ValueError, match="Unresolved technical attempt") as error:
        probe.module.preflight(*probe.args, verify_only=True)
    assert all(str(path) in str(error.value) for path in paths)
    assert len(probe.calls) == 4


def test_missing_gate_and_changed_original_rejected_without_writing(probe):
    with pytest.raises(ValueError, match="Missing supplementary technical"):
        probe.module.preflight(*probe.args, verify_only=True)
    probe.original.write_bytes(b"{}")
    with pytest.raises(ValueError, match="original technical gate"):
        probe.module.preflight(*probe.args)
    assert not probe.calls and not probe.output.exists()


def test_excess_worker_wall_time_prevents_release(probe):
    observed = {k: 1 for k in probe.module.costs.COST_FIELDS}
    observed["worker_wall_seconds"] = study.technical.WORKER_SECONDS
    probe.change["costs"] = observed
    with pytest.raises(ValueError, match="wall limit"):
        probe.module.preflight(*probe.args)
    assert not probe.output.exists()
