"""Integrity, scoped replay and independent metric controls for the window transfers."""

import io
import tarfile
from pathlib import Path

import numpy as np
import pytest
from test_structure_proof import q

from ringdown_sr import assessment_sources as sources


@pytest.fixture
def audit(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    import check_window_transfer

    return check_window_transfer


def fixture_tar(tmp_path, audit, corrupt=None):
    registration = {"inputs": {}}
    raw = sources.json_bytes(registration)
    fields = {
        "technical": True,
        "search_calls": 2,
        "successful_packages": 2,
        "new_package_costs": {},
        "numerical_environment": {},
    }
    doc = sources.json_bytes(
        {
            **fields,
            "registration_sha256": sources.sha256(raw),
            "status": "completed",
        }
    )
    members = {
        "registration.json": raw,
        "final/results.json": doc,
        "final/checksums.json": sources.json_bytes(
            {"results.json": sources.sha256(doc)}
        ),
    }
    members["SHA256SUMS"] = "".join(
        f"{sources.sha256(data)}  {key}\n" for key, data in members.items()
    ).encode()
    if corrupt:
        members[corrupt] = b"changed"
    archive = tmp_path / "test.tar.gz"
    with tarfile.open(archive, mode="w:gz") as stream:
        for name, data in members.items():
            info = tarfile.TarInfo(audit.TECH + "/" + name)
            info.size = len(data)
            stream.addfile(info, io.BytesIO(data))
    fields.update(
        results_sha256=sources.sha256(doc),
        archives={
            "transfer": {
                "name": archive.name,
                "bytes": archive.stat().st_size,
                "sha256": sources.sha256(archive.read_bytes()),
            }
        },
    )
    return fields


def test_transfer_requires_matching_inner_and_outer_bytes(audit, tmp_path):
    receipt = fixture_tar(tmp_path, audit)
    reg, report, files = audit.read_transfer(tmp_path, audit.TECH, receipt)
    assert reg == {"inputs": {}} and report["technical"] and files == {}
    receipt["search_calls"] = 3
    with pytest.raises(ValueError, match="search_calls"):
        audit.read_transfer(tmp_path, audit.TECH, receipt)
    (tmp_path / "test.tar.gz").write_bytes(b"changed")
    with pytest.raises(ValueError, match=audit.TECH):
        audit.read_transfer(tmp_path, audit.TECH, receipt)
    for name in ("registration.json", "final/results.json", "SHA256SUMS"):
        with pytest.raises(ValueError, match="SHA256SUMS"):
            audit.read_transfer(
                tmp_path, audit.TECH, fixture_tar(tmp_path, audit, name)
            )
    with pytest.raises(ValueError, match="archive path"):
        audit.read_transfer(
            tmp_path, audit.TECH, fixture_tar(tmp_path, audit, "../outside")
        )
    assert not (tmp_path / "outside").exists()


def test_log_rejects_changed_pin_and_partial_sources(audit, tmp_path):
    (tmp_path / audit.LOG).write_text("{}")
    with pytest.raises(ValueError, match="run log"):
        audit.receipts(tmp_path)
    with pytest.raises(ValueError, match="Both historical transfers"):
        audit.audit(tmp_path, main=tmp_path)


@pytest.mark.parametrize("n,rho", [(103, 0.0), (205, 0.65)])
def test_residual_replay_and_common_grid_norm(audit, monkeypatch, n, rho):
    _, cases = audit.inputs.prepare(technical=True)
    case = cases[0]
    if not rho:
        case["noise"] = "white"
    y = case["arrays"]["observed"][:n]
    cov = 0.05**2 * rho ** np.abs(np.subtract.outer(np.arange(n), np.arange(n)))
    z = np.linalg.solve(np.linalg.cholesky(cov), y)
    proof = {"prediction_replay": {}, "table_loss": float(z @ z / n)}
    candidate = {
        "prediction": [0.0] * n,
        "residual": y.tolist(),
        "tree": q(0.0),
        "native_whitened_residual": z.tolist(),
        "loss": proof["table_loss"],
        "table_loss": proof["table_loss"],
        "loss_replay": proof,
        "prediction_replay": {},
    }
    arm = {"candidate": candidate, "errors": {"main": {"relative_l2": 1.0}}}
    # Isolate the analytical cross-check from the production loss verifier.
    monkeypatch.setattr(audit, "candidate_evidence", lambda *a, **kw: proof)
    diffs = audit.differences(case, arm, n)
    assert diffs["absolute_primary_difference"] == 0
    assert diffs["absolute_loss_difference"] < 1e-13
    assert diffs["max_absolute_whitening_difference"] < 1e-13
    candidate["residual"][-1] += 1
    with pytest.raises(ValueError, match="native residual"):
        audit.differences(case, arm, n)
    assert audit.differences(case, {"candidate": None}, n) is None


def test_width_failure_cannot_keep_a_replacement_selection(audit):
    success = {
        "member_statuses": ["completed"] * 4,
        "reference_width_members": [],
        "selected_member": 3,
        "selected_candidate_path": "member-04/result.json",
        "status": "success",
        "reason": None,
    }
    audit._check_members(success)
    failure = {
        **success,
        "member_statuses": ["completed"] * 3 + ["reference_width_indeterminate"],
        "reference_width_members": [3],
        "status": "failed",
        "reason": "reference_width_exceeds_bound",
    }
    with pytest.raises(ValueError, match="withheld selection"):
        audit._check_members(failure)
    failure.update(selected_member=None, selected_candidate_path=None)
    audit._check_members(failure)
    with pytest.raises(ValueError, match="Wrong width members"):
        audit._check_members({**failure, "reference_width_members": [2]})


def test_csv_reduction_and_independent_interval(monkeypatch, tmp_path):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    import verify_window_metrics as metrics
    from scipy.stats import t

    (tmp_path / "checksums.json").write_text("{}")
    with pytest.raises(ValueError, match="checksums.json"):
        metrics.verify(tmp_path)
    actual = metrics.critical_value()
    assert abs(t.cdf(actual, df=29) - 0.9875) < 1e-14
    compare = metrics.Comparisons()
    saved = {
        "status": "available",
        "reason": None,
        "max_over_amplitude": 4,
        "relative_l2": 1,
        "rms_over_amplitude": np.sqrt(12.5),
    }
    rows = [
        {"truth": "3", "prediction": "0", "residual": "-3", "reason": ""},
        {"truth": "4", "prediction": "0", "residual": "-4", "reason": ""},
    ]
    metrics.curve(rows, saved, "control", compare)
    assert sum(compare.counts.values()) == 3
    with pytest.raises(ValueError, match="control"):
        metrics.curve(rows, {**saved, "relative_l2": 0.99}, "control", compare)
    rows[0]["residual"] = "3"
    with pytest.raises(ValueError, match="plot residual"):
        metrics.curve(rows, saved, "control", compare)
