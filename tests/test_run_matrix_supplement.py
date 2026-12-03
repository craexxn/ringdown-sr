"""Exercise registration, overlap, execution and read-only reentry at the controller boundary."""

import copy
import importlib
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
import test_matrix_supplement_plan as plan_tests

from ringdown_sr import assessment_publication as publication
from ringdown_sr import assessment_sources as sources
from ringdown_sr import main_study as study

prepared = plan_tests.prepared


def _inventory(path):
    return {
        p.relative_to(path).as_posix(): (p.stat().st_mtime_ns, p.read_bytes())
        for p in path.rglob("*")
        if p.is_file()
    }


@pytest.fixture
def mini(tmp_path, monkeypatch, prepared):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    controller = importlib.import_module("run_matrix_supplement")
    matrix = importlib.import_module("matrix_supplement_plan")
    original_plan = matrix.build_plan(prepared)
    sample_ids = [s + "-ar1-01" for s in study.SIGNALS]
    original_plan["cases"] = {cid: original_plan["cases"][cid] for cid in sample_ids}
    original_plan["case_order"] = sample_ids
    original_plan["counts"] = {
        "blocks": 2,
        "packages": 20,
        "imported_packages": 4,
        "fresh_packages": 16,
        "planned_new_searches": 64,
    }
    monkeypatch.setattr(
        controller, "build_plan", lambda _: copy.deepcopy(original_plan)
    )
    original = tmp_path / "main-002"
    previous = tmp_path / "continuation"
    output = tmp_path / "extra"
    old_controller = tmp_path / "old-controller"
    for path in (original, previous, old_controller):
        path.mkdir()
    original_proof = original / "inputs.json"
    original_proof.write_bytes(sources.json_bytes({"source": "verified 002 inputs"}))
    verified = previous / "verification.json"
    verified.write_bytes(sources.json_bytes({"status": "verified"}))

    def load_inputs(source, guard):
        assert source == original
        if study._json(original_proof, guard) != {"source": "verified 002 inputs"}:
            raise ValueError("Corrupt 002 inputs.")
        return prepared

    base_rows, case_inputs, events = {}, {}, []
    gates = {
        "numerical_environment": {"test": True},
        "technical_report_sha256": "3" * 64,
    }
    for cid in sample_ids:
        spec = prepared.cases[cid]
        common = study.inputs.common_for_case(prepared, spec)
        noise = np.full_like(common["signal"], 0.015)
        obs = common["signal"] + noise
        cov = np.eye(103) * study.inputs.SIGMA**2
        base = {
            "observed": obs,
            "noise": noise,
            "covariance_true": cov,
        }
        for seconds in (64, 4096):
            base["covariance_estimated_" + str(seconds) + "s"] = cov
            base["covariance_raw_" + str(seconds) + "s"] = cov
        case = study.inputs.PreparedCase(
            spec=spec,
            train_path=original / f"{cid}.npy",
            arrays=base,
            record={"arm_status": dict.fromkeys(study.ARMS, "ready")},
        )
        levels = {}
        for level in matrix.LEVELS:
            sigma = original_plan["signals"][spec["signal_id"]]["levels"][level][
                "sigma"
            ]
            arms = {}
            for condition in matrix.CONDITIONS:
                # The generator is a separate, independently tested expensive boundary.
                arrays = {
                    **common,
                    "noise": base["noise"] * (sigma / study.inputs.SIGMA),
                    "observed": common["signal"]
                    + base["noise"] * (sigma / study.inputs.SIGMA),
                    "covariance_true": cov * (sigma / study.inputs.SIGMA) ** 2,
                }
                arrays["covariance"] = (
                    None if condition == "ordinary" else arrays["covariance_true"]
                )
                info = {
                    "status": "ready",
                    "reason": None,
                    "target_sigma_hex": sigma.hex(),
                }
                if condition.startswith("estimated"):
                    seconds = int(condition.split("_")[1][:-1])
                    info["background_prefix"] = {
                        "sample_start": 0,
                        "sample_stop": seconds * 4096,
                    }
                    arrays["covariance_estimated"] = arrays["covariance"]
                    arrays["covariance_raw"] = arrays["covariance"]
                arms[condition] = arrays, info
            levels[level] = arms
        case_inputs[cid] = case, levels
        if spec["signal_id"] == study.SIGNALS[0]:
            for arm in study.ARMS:
                arrays = study.inputs.arm_arrays(prepared, case, arm)
                base_rows[cid, arm] = {
                    "format": study.assessment.FORMAT,
                    "status": "failed",
                    "search_calls": 4,
                    "planned_members": 4,
                    "original_candidate": None,
                    "source_identity": {
                        "signal_id": spec["signal_id"],
                        "case_id": cid,
                        "block": spec["block"],
                        "condition": arm,
                        "model": spec["noise_model"],
                        "grid": "uniform",
                        "package_sha256": "a" * 64,
                        "input_sha256": study._input_hash(arrays),
                        "selected_member_path": None,
                    },
                    "costs": dict.fromkeys(study.COST_FIELDS, 0.01),
                }

    def load_baseline(source, continuation, original_controller, guard):
        assert continuation == previous and original_controller == old_controller
        if study._json(verified, guard)["status"] != "verified":
            raise ValueError("Incomplete source continuation.")
        original_inputs = load_inputs(source, guard)
        receipt = {
            "results_sha256": "a" * 64,
            "preparation_sha256": study._binding(prepared),
            "technical_report_sha256": gates["technical_report_sha256"],
        }
        return original_inputs, gates, {"verified": True}, receipt

    monkeypatch.setattr(controller, "load_inputs", load_inputs)
    monkeypatch.setattr(controller, "load_baseline", load_baseline)
    monkeypatch.setattr(
        controller, "imported_records", lambda report: copy.deepcopy(base_rows)
    )
    monkeypatch.setattr(
        controller,
        "_inputs_for_case",
        lambda prepared, plan, cid, clock: case_inputs[cid],
    )
    runtime = {
        "scientific_commit": matrix.SCIENCE_COMMIT,
        "controller_commit": "4" * 40,
        "controller_file_sha256": {"fixture": "b" * 64},
    }
    monkeypatch.setattr(controller, "validate_runtime", lambda: dict(runtime))

    def preflight(source, path, plan, gate, *, verify_only):
        assert source == original and gate == gates
        expected = {"profile": "fixture", "original_gate": gates}
        record = path / "technical.json"
        if not path.exists() and not verify_only:
            path.mkdir()
            record.write_bytes(sources.json_bytes(expected))
        assert sources.read_json(record.read_bytes()) == expected
        return expected

    monkeypatch.setattr(study, "_gates", lambda prepared, technical, guard: dict(gates))
    monkeypatch.setattr(controller, "preflight", preflight)
    interruption = {"at": None}

    def evaluate(path, prepared, case, condition, arrays, estimator, gates, *, run):
        cid = case.spec["id"]
        level = path.parents[4].name
        assert gates["technical_report_sha256"] == "3" * 64 and level in matrix.LEVELS
        assert arrays is case_inputs[cid][1][level][condition][0]
        assert matrix.slot_origin(case.spec["signal_id"], level, condition) == "fresh"
        expected = {
            "source_identity": {"case_id": cid, "condition": condition},
            "status": "failed",
            "search_calls": 4,
            "planned_members": 4,
            "costs": dict.fromkeys(study.COST_FIELDS, 0.0),
        }
        completion = path / "completion"
        if run:
            events.append((cid, level, condition))
            if interruption["at"] == (cid, level, condition):
                raise InterruptedError("Main study interrupted by signal 15")
            completion.mkdir(parents=True)
            (completion / publication.REPORT).write_bytes(sources.json_bytes(expected))
            (completion / "raw_checksums.json").write_bytes(sources.json_bytes({}))
        assert sources.read_json((completion / "raw_checksums.json").read_bytes()) == {}
        original_record = sources.read_json(
            (completion / publication.REPORT).read_bytes()
        )
        assert original_record == expected
        return original_record

    monkeypatch.setattr(controller, "evaluate", evaluate)

    def product(path, name, value, verify):
        expected = sources.json_bytes(value)
        if not verify:
            (path / name).write_bytes(expected)
        assert (path / name).read_bytes() == expected
        return {name: sources.sha256(expected)}

    def export_plot(path, case, level, condition, arrays, record, *, verify_only):
        return product(
            path, f"{case.spec['id']}-{level}-{condition}.json", record, verify_only
        )

    def export_index(path, prepared, records, *, verify_only):
        return product(path, "index.html", list(records), verify_only)

    monkeypatch.setattr(controller, "export_case_plots", export_plot)
    monkeypatch.setattr(controller, "export_index", export_index)
    monkeypatch.setattr(
        controller, "summarize", lambda prepared, records: {"count": len(records)}
    )

    return SimpleNamespace(
        controller=controller,
        original=original,
        continuation=previous,
        output=output,
        old_controller=old_controller,
        case_inputs=case_inputs,
        plan=original_plan,
        source_proof=original_proof,
        baseline_proof=verified,
        base_rows=base_rows,
        ids=sample_ids,
        events=events,
        runtime=runtime,
        interruption=interruption,
        execute=lambda action: controller.execute(
            action,
            original,
            output,
            continuation=previous,
            original_controller=old_controller,
        ),
    )


def test_plan_then_interrupted_run_and_complete_readonly_replay(mini, capsys):
    source_before = _inventory(mini.original), _inventory(mini.continuation)
    mini.execute("status")
    assert "kein gespeicherter Fortschritt" in capsys.readouterr().out
    assert not mini.output.exists()
    mini.execute("plan")
    mini.execute("preflight")
    assert not mini.events and not (mini.output / "slots").exists()
    expected = [
        (cid, row["level"], row["condition"])
        for cid in mini.ids
        for row in mini.plan["cases"][cid]["slots"]
        if row["origin"] == "fresh"
    ]
    assert (len(expected), len([x for x in expected if x[0] == mini.ids[0]])) == (16, 6)
    first_second_signal = next(row for row in expected if row[0] == mini.ids[1])
    mini.interruption["at"] = first_second_signal
    with pytest.raises(InterruptedError):
        mini.execute("run")
    assert mini.events == expected[:7]
    assert not (mini.output / "final").exists()
    partial = _inventory(mini.output)
    with pytest.raises((ValueError, FileNotFoundError)):
        mini.execute("verify")
    assert _inventory(mini.output) == partial and mini.events == expected[:7]

    mini.interruption["at"] = None
    report = mini.execute("run")
    assert mini.events == expected[:7] + expected[6:]
    assert report["counts"] == mini.plan["counts"]
    assert report["scientific_summary"] == {"count": 20}
    assert len(report["records"]) == 20
    assert sum(r["matrix_origin"] == "main_002" for r in report["records"]) == 4
    assert len(report["new_attempts"]) == 16
    assert sum(len(v) for v in report["new_attempts"].values()) == 17
    assert (mini.output / "final/matrix-supplement.zip").is_file()
    status_path = mini.output / "status.json"
    stale = {
        "phase": "Galerie und Archiv werden geprüft",
        "slots_checked": 20,
        "planned": 20,
    }
    status_path.write_bytes(sources.json_bytes(stale))
    assert mini.execute("verify") == report
    assert sources.read_json(status_path.read_bytes()) == stale
    assert mini.execute("run") == report
    assert sources.read_json(status_path.read_bytes())["phase"] == "abgeschlossen"
    complete = _inventory(mini.output)
    assert mini.execute("verify") == report
    mini.execute("status")
    assert "20/20 Pakete" in capsys.readouterr().out
    assert _inventory(mini.output) == complete
    assert mini.events == expected[:7] + expected[6:]
    assert source_before == (_inventory(mini.original), _inventory(mini.continuation))

    # A hidden extra search in an imported slot must not be accepted.
    forbidden = mini.output / "slots" / mini.ids[0] / "reference/known_covariance"
    forbidden.mkdir()
    with pytest.raises(ValueError, match="imported supplementary slot"):
        mini.execute("verify")
    forbidden.rmdir()
    with (mini.output / "final/matrix-supplement.zip").open("ab") as archive:
        archive.write(b"altered post-publication")
    with pytest.raises(ValueError, match="checksum|archive"):
        mini.execute("verify")
    assert len(mini.events) == 17


def test_source_and_executable_bindings_stop_before_new_search(mini):
    mini.execute("plan")
    mini.baseline_proof.write_bytes(sources.json_bytes({"status": "partial"}))
    with pytest.raises(ValueError, match="Incomplete source continuation"):
        mini.execute("run")
    mini.baseline_proof.write_bytes(sources.json_bytes({"status": "verified"}))
    mini.runtime["controller_commit"] = "e" * 40
    with pytest.raises(ValueError, match="binding differs"):
        mini.execute("run")
    assert not mini.events and not (mini.output / "slots").exists()


def test_source_overlap_and_missing_baseline_rejected_before_registration(mini):
    with pytest.raises(ValueError, match="separate"):
        mini.controller.execute("plan", mini.original, mini.original / "supplement")
    with pytest.raises(ValueError, match="completed original continuation"):
        mini.controller.execute("run", mini.original, mini.output)
    assert not mini.output.exists() and not mini.events


def test_late_input_registration_and_wrong_import_rejected_before_first_search(mini):
    mini.execute("plan")
    manifest = mini.output / "inputs.json"
    original_bytes = manifest.read_bytes()
    changed = sources.read_json(original_bytes)
    changed["cases"][mini.ids[-1]]["higher_noise"]["estimated_4096s"][
        "input_sha256"
    ] = "0" * 64
    manifest.write_bytes(sources.json_bytes(changed))
    with pytest.raises(ValueError, match="binding differs.*inputs.json"):
        mini.execute("run")
    assert not mini.events and not (mini.output / "execution.json").exists()
    manifest.write_bytes(original_bytes)
    mini.base_rows[mini.ids[0], "ordinary"]["source_identity"]["input_sha256"] = (
        "f" * 64
    )
    with pytest.raises(ValueError, match="different original inputs"):
        mini.execute("run")
    assert not mini.events


def test_status_cli_requires_no_baseline_or_output(mini, monkeypatch, capsys):
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "run_matrix_supplement.py",
            "status",
            "--source",
            str(mini.original),
            "--output",
            str(mini.output),
        ],
    )
    mini.controller.main()
    assert "Noch kein gespeicherter Fortschritt" in capsys.readouterr().out
    assert not mini.output.exists()
