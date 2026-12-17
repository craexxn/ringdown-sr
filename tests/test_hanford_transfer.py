"""Integrity checks for the two H1 transfer receipts and selection evidence."""

import json
from pathlib import Path

import numpy as np
import pytest


@pytest.fixture
def audit(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    import check_hanford_transfer

    return check_hanford_transfer


def test_gate_receipts_and_unavailable_zip_sidecars(audit, monkeypatch, tmp_path):
    (tmp_path / "hanford.commit").write_text(audit.COMMIT + "\n")

    def receipt(name):
        archives = {}
        for kind, suffix in (("transfer", "-auswertung.tar.gz"), ("full", ".zip")):
            item = name + suffix
            sha = audit.sources.sha256(item.encode())
            archives[kind] = {"name": item, "sha256": sha}
            (tmp_path / (item + ".sha256")).write_text(f"{sha}  {item}\n")
        return {"archives": archives}

    tech, run = receipt(audit.TECH), receipt(audit.RUN)

    def bind(last_gate):
        logs = {}
        for name, entries in [
            ("tech", [tech, tech]),
            ("main", [tech, run, last_gate, run]),
        ]:
            raw = b"".join((json.dumps(item) + "\n").encode() for item in entries)
            (tmp_path / name).write_bytes(raw)
            logs[name] = audit.sources.sha256(raw)
        monkeypatch.setattr(audit, "LOGS", logs)

    bind(run)
    with pytest.raises(ValueError, match="technical verification"):
        audit.receipts(tmp_path)
    bind(tech)
    assert audit.receipts(tmp_path) == (tech, run)
    (tmp_path / (audit.RUN + ".zip.sha256")).write_text("wrong")
    with pytest.raises(ValueError, match="archive receipt"):
        audit.receipts(tmp_path)
    (tmp_path / "main").write_text("changed")
    with pytest.raises(ValueError, match="Changed H1 log"):
        audit.receipts(tmp_path)


def test_no_selection_or_additional_attempt_for_width_failure(audit):
    pkg = {
        "search_calls": 4,
        "member_statuses": [
            "completed",
            "reference_width_indeterminate",
            "completed",
            "completed",
        ],
        "reference_width_members": [1],
        "status": "failed",
        "reason": "reference_width_exceeds_bound",
        "selected_member": None,
        "selected_candidate_path": None,
    }
    row = {"case_id": "test", "package": pkg, "candidate": None}
    attempts = [
        {
            "outcome": "completed",
            "assessment_sha256": audit._digest({**pkg, "candidate": None}),
        }
    ]
    audit.check_selection(row, attempts)
    for altered, log in [
        ({**row, "candidate": {}}, attempts),
        (row, attempts * 2),
        (row, [{**attempts[0], "assessment_sha256": "wrong"}]),
    ]:
        with pytest.raises(ValueError, match="original H1 attempt"):
            audit.check_selection(altered, log)


@pytest.mark.parametrize("arm", ["O", "E64"])
def test_upper_factor_and_native_residual_for_selected_curve(audit, monkeypatch, arm):
    # LL^T = [[4, 2], [2, 10]] with L = [[2, 0], [1, 3]].
    arrays = {
        "observed": np.array([3.0, 1.0]),
        "time_s": np.arange(2) / 4096,
        "covariance": np.array([[4.0, 2.0], [2.0, 10.0]]),
    }
    proof = {"prediction_replay": {}, "table_loss": 1.0}

    def evidence(c, t, y, cov, *, native_factor):
        if arm == "O":
            assert cov is native_factor is None
        else:
            assert np.array_equal(native_factor, [[2, 0], [1, 3]])
        return proof

    monkeypatch.setattr(audit, "candidate_evidence", evidence)
    case = {"arm": arm, "arrays": arrays}
    selected = {
        **proof,
        "loss_replay": proof,
        "prediction": [1.0, 2.0],
        "residual": [2.0, -1.0],
    }
    audit.check_loss(case, selected)
    with pytest.raises(ValueError, match="native residual"):
        audit.check_loss(case, {**selected, "residual": [2.0, 1.0]})


def test_plot_keeps_long_reference_when_search_fails(monkeypatch, audit):
    import plot_hanford_results as plots

    with pytest.raises(ValueError, match="original H1"):
        list(plots._rows(b"{}"))
    records = [
        {
            "frequency_hz": f,
            "decay_time_s": tau,
            "block": b["block"],
            "gps_second": b["gps_second"],
            "sample_in_second": b["sample_in_second"],
            "case_id": p["id"],
            "n": p["n"],
            "arm": p["arm"],
            "errors": {"main": {"relative_l2": 1.0 if p["n"] == 103 else 0.75}},
            "reason": None,
            "reference_method": "OLS" if p["arm"] == "O" else "GLS",
            "reference_relative_l2": 0.1,
        }
        for b in audit.assessment.plan.checked_schedule()["blocks"]
        for c in b["cases"]
        for f, tau in [(c["frequency_hz"], c["decay_time_s"])]
        for p in c["packages"]
    ]
    failed = next(r for r in records if r["case_id"] == "h1-06-f250-n205-E64")
    failed["errors"]["main"]["relative_l2"] = None
    failed["reason"] = "reference_width_exceeds_bound"
    raw = audit.sources.json_bytes(
        {"records": records, "summary": {"null_relative_l2": 1.0}}
    )
    monkeypatch.setattr(plots, "SHA256", audit.sources.sha256(raw))
    rows = list(plots._rows(raw))
    assert len(rows) == 14
    assert rows[-2]["E64_delta_L25"] is None
    assert rows[-2]["GLS_50ms_L25"] == 0.1
    assert rows[-2]["E64_25ms_L25"] == 1.0
    assert rows[-2]["O_delta_L25"] == -0.25
