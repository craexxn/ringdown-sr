"""Small independent design checks with intentionally artificial samples."""

import hashlib
import struct
from pathlib import Path

import pytest


@pytest.fixture
def plan(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    from thesis_export import plan_checks

    return plan_checks


def _evidence(signal, amplitude):
    times = [0.0, 0.5]
    truth = [amplitude, amplitude]
    return [
        {
            "signal": signal,
            "anchor": "anchor",
            "index": i,
            "n": 2,
            "sigma": 0.5,
            "truth": truth[i],
            "time_s": times[i],
            "truth_sha256": hashlib.sha256(struct.pack("<2d", *truth)).hexdigest(),
            "time_s_sha256": hashlib.sha256(struct.pack("<2d", *times)).hexdigest(),
        }
        for i in range(2)
    ]


def _replay(plan, operation, rows):
    return plan.replay(
        {
            "operation": operation,
            "rows": rows,
            "planned": len(rows),
            "rows_sha256": plan.stamp(rows),
        }
    )


def test_ratio_and_sigma_use_different_denominators(plan):
    anchor = _evidence("anchor", 1.0)
    target = _evidence("other", 3.0)
    assert _replay(plan, "power.ratio", target) == 36
    assert _replay(plan, "power.low", anchor) == 1
    assert _replay(plan, "power.reference", target + anchor) == 1.5
    assert _replay(plan, "power.higher_noise", target + anchor) == 3


@pytest.mark.parametrize("column", ["truth", "time_s"])
def test_new_signature_does_not_override_original_002_fingerprint(plan, column):
    rows = _evidence("anchor", 1.0)
    rows[0][column] += 0.125
    with pytest.raises(ValueError, match="fingerprint"):
        _replay(plan, "power.ratio", rows)
    with pytest.raises(ValueError, match="Incomplete"):
        _replay(plan, "power.ratio", rows[:1])


def test_hanford_placement_and_inconsistent_amplitudes(plan):
    rows = [
        {"gps": 1, "sample": 2, "amplitude": 2.0},
        {"gps": 1, "sample": 2, "amplitude": 2.25},
    ]
    assert _replay(plan, "h1_times", rows) == 1
    with pytest.raises(ValueError):
        _replay(plan, "window.amplitude", rows)


def test_no_duplicate_cases_even_with_the_same_number_of_starts(plan):
    rows = [{"case_id": "a", "seeds": [2, 4]}, {"case_id": "b", "seeds": [1, 3]}]
    assert _replay(plan, "workers", rows) == 2
    with pytest.raises(ValueError, match="Duplicate"):
        _replay(plan, "workers", rows + [rows[0]])


def test_design_duration_omits_incomplete_final_vector(plan):
    rows = [{"start": 2, "stop": 5, "samples_per_second": 8, "step": 5}]
    assert _replay(plan, "duration", rows) == 4


def test_optional_pilots_absent(plan):
    from types import SimpleNamespace

    plan._pilots(SimpleNamespace(datasets={}), lambda *_: pytest.fail("No archive"))
