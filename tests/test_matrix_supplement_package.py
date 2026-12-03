"""Verify that new matrix slots retain native selection and the pinned scientific metrics."""

import importlib
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
import test_main_study_assessment as reference

from ringdown_sr import assessment_publication as publication
from ringdown_sr import assessment_sources as sources
from ringdown_sr import main_study_assessment as assessment


@pytest.fixture
def slot(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    module = importlib.import_module("matrix_supplement_package")
    data = reference.arrays()
    data.update(covariance_estimated=np.eye(103), covariance=np.eye(103))
    spec = {
        "id": "signal_200_4ms-ar1-01",
        "signal_id": assessment.SIGNALS[0],
        "noise_model": "ar1",
        "block": 1,
        "signal": {"amplitude": 2.0},
        "search_seeds": [11, 12, 13, 14],
    }
    software = {"software_commit": "1" * 40, "source_sha256": {"fixture": "2" * 64}}
    gates = {"numerical_environment": {"threads": 1, "cpu": "test"}}
    fit_args = []
    checked = []
    prepared = SimpleNamespace(
        manifest={"software": software}, cases={spec["id"]: spec}
    )
    estimator = {
        "status": "ready",
        "reason": None,
        "background_prefix": {"sample_start": 0, "sample_stop": 512 * 4096},
    }
    path = tmp_path / "estimated_512s"
    report = {
        **reference.package(data),
        "selected_member": 3,
        "selected_candidate_path": "member-04/result.json",
        "profile": module.search.PROFILE,
        "reference_width_members": [],
        "prediction_failure_policy": module.search.WIDTH_POLICY,
        "seeds": spec["search_seeds"],
        "software": software,
        **gates,
        "technical": False,
        "input_fingerprints": module.search._fingerprints(
            {k: data[k] for k in ("time_s", "observed", "covariance")}
        ),
    }

    def run(
        time_s, observed, *, covariance, output, seeds, withhold_on_reference_width
    ):
        fit_args.append(
            (
                sources.fingerprint(time_s),
                sources.fingerprint(observed),
                sources.fingerprint(covariance),
                seeds,
                withhold_on_reference_width,
            )
        )
        assert output == path
        completion = path / "completion"
        completion.mkdir(parents=True)
        (completion / publication.REPORT).write_bytes(sources.json_bytes(report))
        (completion / "raw_checksums.json").write_bytes(
            sources.json_bytes({"source": "a" * 64})
        )

    def verify(output):
        checked.append(output)
        return sources.read_json(
            (output / "completion" / publication.REPORT).read_bytes()
        )

    monkeypatch.setattr(module.search, "run_confirmed_package", run)
    monkeypatch.setattr(module.search, "verify_confirmed_package", verify)
    return SimpleNamespace(
        evaluate=lambda run=False: module.evaluate(
            path,
            prepared,
            SimpleNamespace(spec=spec),
            "estimated_512s",
            data,
            estimator,
            gates,
            run=run,
        ),
        spec=spec,
        path=path,
        report=report,
        data=data,
        estimator=estimator,
        fit_args=fit_args,
        checked=checked,
        gates=gates,
    )


def test_new_duration_replays_original_metrics_and_selection(slot):
    record = slot.evaluate(run=True)
    assert slot.fit_args == [
        (
            *(
                sources.fingerprint(slot.data[k])
                for k in ("time_s", "observed", "covariance")
            ),
            slot.spec["search_seeds"],
            True,
        )
    ]
    assert slot.checked == [slot.path]
    assert record["background_duration_seconds"] == 512
    identity = record["source_identity"]
    assert identity["condition"] == "estimated_512s"
    assert identity["selected_member_path"] == "member-04/result.json"
    assert identity["package_sha256"] == sources.sha256(sources.json_bytes(slot.report))
    assert record["raw_checksums_sha256"] == sources.sha256(
        (slot.path / "completion/raw_checksums.json").read_bytes()
    )
    assert record["estimator"] == slot.estimator
    # The pinned 64-s evaluator on the same numeric inputs independently checks
    # every signal metric without relabeling the supplementary package itself.
    expected = assessment.assess_package(
        slot.report,
        slot.data,
        amplitude=2.0,
        source_identity=reference.identity("estimated_64s"),
    )
    for key in (
        "status",
        "primary",
        "errors",
        "diagnostics",
        "supplemental",
        "reference_binding",
        "topology_descriptor",
        "original_candidate",
        "costs",
        "prediction_evaluation",
    ):
        assert record[key] == expected[key], key
    assert record["primary"]["value"] == pytest.approx(0.125)
    before = {p: p.stat().st_mtime_ns for p in slot.path.rglob("*")}
    assert slot.evaluate() == record
    assert len(slot.fit_args) == 1 and slot.checked == [slot.path] * 2
    assert {p: p.stat().st_mtime_ns for p in slot.path.rglob("*")} == before
    with pytest.raises(ValueError, match="fresh"):
        slot.evaluate(run=True)


@pytest.mark.parametrize(
    ("field", "replacement", "message"),
    [
        ("input_fingerprints", {}, "inputs differ"),
        ("seeds", [14, 13, 12, 11], "scientific v2 search slot"),
        ("prediction_failure_policy", "other", "scientific v2 search slot"),
        ("numerical_environment", {"cpu": "different"}, "numerical environment"),
        ("software", {"software_commit": "f" * 40}, "software differs"),
        ("technical", True, "scientific v2 search slot"),
        ("selected_candidate_path", "member-01/result.json", "candidate path"),
    ],
)
def test_verified_adversarial_package_must_match_registered_slot(
    slot, field, replacement, message
):
    slot.report[field] = replacement
    with pytest.raises(ValueError, match=message):
        slot.evaluate(run=True)


def test_no_search_on_unavailable_estimator_and_no_stale_evidence(slot):
    slot.estimator.update(status="not_run", reason="covariance_estimation_failed")
    slot.data["covariance"] = slot.data["covariance_estimated"] = None
    result = slot.evaluate(run=True)
    assert result["status"] == "not_run"
    assert result["search_calls"] == 0 and result["planned_members"] == 4
    assert result["primary"]["reason"] == "covariance_estimation_failed"
    assert result["original_candidate"] is None
    assert result["supplemental"]["original_family"]["status"] == "not_assessed"
    assert not slot.path.exists() and not slot.fit_args and not slot.checked
    assert slot.evaluate() == result
    slot.path.mkdir()
    with pytest.raises(ValueError, match="Unavailable supplementary arm"):
        slot.evaluate()


def test_withheld_width_preserves_four_calls_cost_and_evidence(slot):
    slot.report.update(
        reference.width_failure_fields(),
        package_status="failed",
        selected_member=None,
        selected_candidate=None,
        selected_candidate_path=None,
    )
    record = slot.evaluate(run=True)
    assert record["primary"]["reason"] == "reference_width_exceeds_bound"
    assert record["costs"] == slot.report["costs"]
    assert record["reference_width_members"] == [3]
    assert record["planned_members"] == record["search_calls"] == 4
    assert (
        record["original_candidate"] is None
        and record["source_identity"]["package_sha256"]
    )
    assert slot.evaluate() == record


def test_invalid_prefix_does_not_run(slot):
    slot.estimator["background_prefix"]["sample_stop"] = 64 * 4096
    with pytest.raises(ValueError, match="prefix"):
        slot.evaluate(run=True)
    assert not slot.fit_args and not slot.path.exists()
