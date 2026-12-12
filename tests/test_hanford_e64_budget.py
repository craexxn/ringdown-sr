"""Fit-free controls for the registered Hanford E64 budget comparison."""

import csv
import hashlib
import importlib.util
import json
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np
import pytest
from mpmath import iv

from ringdown_sr.confirmed_profile import equation_tree

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts" / "hanford_e64_001"


def load_script(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def audit(monkeypatch):
    # The standalone audit configures BLAS and interval precision at import time.
    for key in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS"):
        monkeypatch.setenv(key, "1")
    monkeypatch.setattr(iv, "prec", iv.prec)
    return load_script("audit")


def test_preparation_binds_only_observed_channels_and_registered_seeds(
    tmp_path, monkeypatch
):
    budget = load_script("budget")
    time = np.arange(205) / 4096
    data = {"time_s": time, "noise": 2 * time}
    for f in (200, 250):
        data[f"truth_{f}"] = np.cos(2 * np.pi * f * time)
        data[f"observed_{f}"] = data[f"truth_{f}"] + data["noise"]
    for n in (103, 205):
        data[f"covariance_{n}"] = np.eye(n)
    folder = tmp_path / "inputs"
    folder.mkdir()
    source = folder / "hanford-pysr-eingaben-001.npz"
    np.savez(source, **data)
    protocol = tmp_path / "protokoll.md"
    protocol.write_bytes(b"test protocol")
    previous = folder / "tasks.json"
    previous.write_bytes(b"[]")
    for name, path in (("NPZ", source), ("PLAN", protocol), ("PREVIOUS", previous)):
        monkeypatch.setattr(budget, name, hashlib.sha256(path.read_bytes()).hexdigest())
    monkeypatch.setattr(budget, "BASE", tmp_path)
    monkeypatch.setattr(
        budget,
        "_provenance",
        lambda: {"git": {"commit": budget.COMMIT, "dirty": False}},
    )

    packages, binding = budget.prepare(budget.inputs())
    assert set(packages) == {f"f{f}-n{n}-E64" for f in (200, 250) for n in (103, 205)}
    for name, arrays in packages.items():
        f, n = budget.CASES[name]
        assert set(arrays) == {"time_s", "observed", "covariance"}
        np.testing.assert_array_equal(arrays["observed"], data[f"observed_{f}"][:n])
        seeds = binding["packages"][name]["seeds"]
        assert seeds[0] == {200: 159810800, 250: 1270129815}[f]
        assert len(set(seeds)) == 4
        assert binding["packages"][name]["inputs"]["covariance"]["shape"] == [n, n]
    budget.write(tmp_path / "binding.json", binding)
    assert budget.checked().keys() == packages.keys()

    data["observed_250"][204] += 1
    with pytest.raises(ValueError, match="Unexpected observation"):
        budget.prepare(data)
    previous.write_bytes(b"[1]")
    with pytest.raises(ValueError, match="Unbound"):
        budget.checked()


def test_pair_budgets_by_signal_window_and_arm():
    plot = load_script("plot")
    old = [
        {"id": f"ten-{i}", "frequency_hz": f, "n": n, "arm": "E64", "iterations": 10}
        for i, (f, n) in enumerate(((200, 103), (200, 205), (250, 103), (250, 205)))
    ]
    new = [dict(row, id=f"full-{i}", iterations=1000) for i, row in enumerate(old)]
    pairs = plot.pair_tasks(new[::-1], [dict(old[0], arm="O"), *old])
    assert pairs == list(zip(old, new, strict=True))
    with pytest.raises(ValueError, match="Duplicate E64 case"):
        plot.pair_tasks(new, [*old, old[0]])
    with pytest.raises(ValueError, match="each signal and window"):
        plot.pair_tasks(new, old[:-1])
    with pytest.raises(ValueError, match="Wrong number of iterations"):
        plot.pair_tasks(new, new)


def test_reference_must_be_completed_ten_iteration_run_with_first_seed(audit):
    times = np.arange(103) / 4096
    truth = np.exp(-250 * times) * np.cos(400 * np.pi * times)
    data = {"truth_200": truth, "noise": np.zeros_like(truth)}
    original = [
        {
            "seed": s,
            "status": "timeout",
            "costs": {},
            "candidates": [],
            "selected_index": None,
        }
        for s in audit.SEEDS[200]
    ]
    task = {
        "members": [
            dict(row, member=i, selected_for_package=False, front_size=0)
            for i, row in enumerate(original, start=1)
        ],
        "previous_nrmse25": 1.0,
        "previous_irregular_nrmse": 1.0,
        "previous_loss": 2.0,
    }
    prior = {
        "seed": 159810800,
        "iterations": 10,
        "status": "completed",
        "nrmse25": 1.0,
        "loss": 2.0,
        "tree": equation_tree("0.0"),
    }
    audit.check_members(task, original, None, 200, 103, data, None, prior)
    for changed in (
        dict(prior, iterations=1000),
        dict(prior, seed=audit.SEEDS[200][1]),
    ):
        with pytest.raises(ValueError, match="Prior comparison metadata"):
            audit.check_members(task, original, None, 200, 103, data, None, changed)


def test_structure_on_closed_window_and_independent_pole_witness(monkeypatch, audit):
    monkeypatch.setitem(sys.modules, "budget", load_script("budget"))
    evaluate = load_script("evaluate")
    mode = equation_tree("exp(-250.0 * t) * cos(1256.6370614359173 * t)")
    assert evaluate.structural(mode, 103)["family_status"] == "proven_member"
    # The pole lies between the nominal ends of the paired windows.
    tree = equation_tree("1.0 / (t - 0.03125)")
    assert evaluate.structural(tree, 103)["domain_status"] == "defined_everywhere"
    result = evaluate.structural(tree, 205)
    assert result["family_status"] == "proven_nonmember"
    assert result["poles_ms"] == [31.25]
    witness = audit.domain_proof(audit.tree_from_json(tree), 205, [])
    assert witness["status"] == "nonremovable_singularities"
    bounds = witness["pole_witnesses"][0]["enclosure_ms_exact"]
    lo, hi = map(Fraction, bounds)
    assert lo <= Fraction(125, 4) <= hi
    assert hi - lo < Fraction(1, 50)


def test_audit_replays_weighted_candidate_and_rejects_spurious_loss(audit):
    time = np.array([0.0, 0.25, 0.5])
    residual = np.array([2.0, 3.0, 4.0])
    metric = audit.covariance_metric(np.diag(residual**2))
    item = {
        "display_equation": "t",
        "tree": equation_tree("t"),
        "complexity": 1,
        "prediction": time.tolist(),
        "residual": residual.tolist(),
        "native_whitened_residual": [1.0] * 3,
        "loss": 1.0,
        "python_loss": 1.0,
        "table_loss": 1.0,
        "julia_reimport_loss": 1.0,
    }
    native = {"Equation": "t", "Complexity": "1", "Loss": "1"}
    audit.check_candidate(item, native, time, time + residual, metric)
    with pytest.raises(AssertionError, match="Independent training loss"):
        audit.check_candidate(
            dict(item, loss=2.0), dict(native, Loss="2"), time, time + residual, metric
        )


def test_comparison_checks_values_columns_and_failed_rows(tmp_path, audit):
    columns = [
        "id",
        "status",
        "completed_members",
        "selected_member",
        "previous_nrmse25",
        "first_nrmse25",
        "nrmse25",
        "previous_irregular_nrmse",
        "irregular_nrmse",
        "nrmse_full",
        "weighted_relative_error",
        "corr_noise",
        "previous_loss",
        "loss",
        "loss_injected",
        "loss_zero",
        "domain_status",
        "family_status",
        "display_equation",
    ]
    tasks = [
        {
            "id": "one",
            "status": "completed",
            "nrmse25": 1.5,
            "display_equation": "cos(t)",
        },
        {"id": "two", "status": "failed", "first_nrmse25": None},
    ]
    path = tmp_path / "comparison.csv"
    with path.open("x", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=columns)
        writer.writeheader()
        writer.writerows(tasks)
    audit.check_comparison(path, tasks)
    correct = path.read_text()
    for changed in (
        correct.replace("1.5", "1.6"),
        correct.replace("nrmse25,", "bogus,", 1),
        correct.split("two,")[0],
    ):
        path.write_text(changed)
        with pytest.raises(ValueError, match="Comparison table"):
            audit.check_comparison(path, tasks)


def test_offset_geometry_uses_common_prefix_and_full_window_for_weighting(audit):
    truth = np.r_[np.ones(103), np.zeros(102)]
    metric = audit.covariance_metric(None)
    result = audit.offset_diagnostic(truth + 2, truth, metric)
    assert result["constant_weighted_relative_error_full"] == pytest.approx(
        (205 / 103) ** 0.5
    )
    assert result["constant_share_squared_error_first_103"] == pytest.approx(1)
    balanced = audit.offset_diagnostic(truth + np.arange(205) - 51, truth, metric)
    assert balanced["constant_share_squared_error_first_103"] == 0
    identical = audit.offset_diagnostic(truth, truth, metric)
    assert identical["constant_share_squared_error_first_103"] is None


def test_witnessed_pole_incompatible_with_only_removable_holes(audit):
    pole = "nonremovable_singularities"
    for project in ("removable_holes", "defined_everywhere"):
        with pytest.raises(ValueError, match="Contradictory domain"):
            audit.check_domain(project, pole, [])
    for project in ("mixed", "unresolved", pole):
        audit.check_domain(project, pole, [1.0])


def test_plot_decomposes_only_first_103_and_checks_share():
    plot = load_script("plot")
    sample = {
        "truth": np.ones(205),
        "prediction": np.r_[np.full(103, 3.0), np.zeros(102)],
    }
    field = "constant_share_squared_error_first_103"
    assert plot.error_components(sample, {field: 1.0}) == pytest.approx((2, 1, 0))
    with pytest.raises(ValueError, match="Offset share"):
        plot.error_components(sample, {field: 0.1})


def test_early_timeouts_do_not_discard_other_runtime_evidence(
    tmp_path, monkeypatch, audit
):
    monkeypatch.setitem(sys.modules, "budget", load_script("budget"))
    evaluate = load_script("evaluate")
    monkeypatch.setattr(evaluate, "BASE", tmp_path)
    reports = {}
    for name, status, selected, environment in (
        ("early", "failed", None, None),
        ("valid", "success", 0, {"runtime": {"affinity": [0]}}),
    ):
        costs = dict.fromkeys(audit.COST_FIELDS)
        reports[name] = {
            "package_status": status,
            "selected_member": selected,
            "costs": costs,
            "numerical_environment": environment,
        }
        start = {"case": name, "at": "2026-12-12T00:00:00+00:00", "cpus": [0]}
        end = dict(
            start, costs=costs, selected_member_zero_based=selected, status=status
        )
        for kind, row in (("start", start), ("end", end)):
            (tmp_path / f"{name}-{kind}.json").write_text(json.dumps(row))
    assert evaluate.validate_runtime(reports)["affinity"] == {
        "early": None,
        "valid": [0],
    }
    reports["valid"]["numerical_environment"] = None
    with pytest.raises(ValueError, match="missing numerical environment"):
        evaluate.validate_runtime(reports)
