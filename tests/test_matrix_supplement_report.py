"""Protect supplementary block denominators, contrast signs and original plot data."""

import csv
import importlib
import json
import math
from pathlib import Path
from types import SimpleNamespace

import pytest
import test_main_study_plots as historical
from scipy.stats import t as student_t

from ringdown_sr import main_study_assessment as assessment


@pytest.fixture
def report(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    return importlib.import_module("matrix_supplement_report")


def spec(sid=assessment.SIGNALS[0], model="ar1", block=1):
    return {
        "id": f"{sid}-{model}-{block:02d}",
        "signal_id": sid,
        "noise_model": model,
        "block": block,
        "signal": {"amplitude": 1.0},
        "search_seeds": [11, 12, 13, 14],
    }


def slot(report, case, level, condition, status="success"):
    native_condition = report.SHORT if condition == report.MIDDLE else condition
    record = historical.record(case, native_condition, status=status)
    return {
        **record,
        "matrix_case_id": case["id"],
        "matrix_origin": report.slot_origin(case["signal_id"], level, condition),
        "matrix_level": level,
        "matrix_condition": condition,
        "source_identity": {**record["source_identity"], "condition": condition},
        "background_duration_seconds": {
            report.SHORT: 64,
            report.MIDDLE: 512,
            report.LONG: 4096,
        }.get(condition),
    }


@pytest.fixture
def complete(report):
    cases = {}
    records = {}
    template = slot(report, spec(), report.REFERENCE, "ordinary")
    for sid in assessment.SIGNALS:
        for model, n in assessment.PLANNED_BLOCKS.items():
            for i in range(1, n + 1):
                case = spec(sid, model, i)
                cid = case["id"]
                cases[cid] = case
                for level in report.LEVELS:
                    for arm in report.CONDITIONS:
                        value = 2.0
                        if arm == report.LONG:
                            value = 3.0 if level == report.REFERENCE else 3.0 + i / 2
                        rec = {
                            **template,
                            "matrix_case_id": cid,
                            "matrix_level": level,
                            "matrix_condition": arm,
                            "matrix_origin": report.slot_origin(sid, level, arm),
                            "source_identity": {
                                **template["source_identity"],
                                "case_id": cid,
                                "block": i,
                                "signal_id": sid,
                                "condition": arm,
                                "model": model,
                            },
                            "primary": {
                                "status": "available",
                                "reason": None,
                                "value": value,
                            },
                            "errors": {
                                "main": {
                                    "relative_l2": value,
                                    "relative_l2_reason": None,
                                }
                            },
                            "background_duration_seconds": {
                                report.SHORT: 64,
                                report.MIDDLE: 512,
                                report.LONG: 4096,
                            }.get(arm),
                        }
                        records[cid, level, arm] = rec
    return SimpleNamespace(cases=cases), records


def test_complete_interactions_are_paired_by_block_with_independent_bounds(
    report, complete
):
    prepared, records = complete
    out = report.summarize(prepared, records)
    assert (out["blocks"], out["packages"]) == (80, 800)
    assert out["cost_by_origin"]["main_002"]["planned_search_calls"] == 640
    assert out["cost_by_origin"]["fresh"]["included_search_calls"] == 2560
    accounting = out["search_call_accounting"]
    assert accounting["included_scope"] == "once_per_final_verified_package_by_origin"
    assert accounting["all_attempts_search_calls"] is None
    assert accounting["supplement_attempt_ledger_field"] == "new_attempts"
    assert accounting["attempt_partial_costs_field"] == "partial_costs"
    assert len(out["primary_contrasts"]) == 2
    for sid in assessment.SIGNALS:
        ar = out["signals"][sid]["models"]["ar1"]
        diff = ar["contrasts"][report.INTERACTION]
        assert [p["value"] for p in diff["values"]] == [i / 2 for i in range(1, 31)]
        assert diff["mean"] == (1 + 30) / 4
        expected_mcse = math.sqrt((30 * 31 / 12) / 30) / 2
        assert diff["mcse"] == pytest.approx(expected_mcse)
        interval = diff["interval"]
        assert interval["confidence"] == 0.975 and interval["degrees_of_freedom"] == 29
        assert interval["lower"] == pytest.approx(
            diff["mean"] - student_t.ppf(0.9875, 29) * expected_mcse
        )
        assert diff["availability_pattern_counts"] == {"1111": 30}
        white = out["signals"][sid]["models"]["white"]["contrasts"][report.INTERACTION]
        assert not white["is_primary"] and white["interval"]["confidence"] == 0.95
        groups = ar["conditions"][report.REFERENCE]
        assert (
            groups[report.MIDDLE]["original_structure"]["topology"]["available"] == 30
        )
        for arm in (
            "ordinary",
            "known_covariance",
            report.SHORT,
            report.MIDDLE,
            report.LONG,
        ):
            assert groups[arm]["relative_l2"]["planned"] == 30
        assert (
            ar["contrasts"]["reference/estimated_4096s_minus_estimated_64s"]["mean"]
            == 1
        )


def test_missing_endpoint_retains_pattern_identity_costs_and_all_denominators(
    report, complete
):
    prepared, records = complete
    first = spec()
    cid = first["id"]
    records[cid, report.HIGHER_NOISE, report.SHORT] = slot(
        report, first, report.HIGHER_NOISE, report.SHORT, "failed"
    )
    out = report.summarize(prepared, records)
    group = out["signals"][first["signal_id"]]["models"]["ar1"]
    diff = group["contrasts"][report.INTERACTION]
    assert diff["available"] == 29 and diff["planned"] == 30
    assert diff["mcse"] is None and diff["interval"]["status"] == "not_available"
    assert diff["availability_pattern_counts"] == {"1011": 1, "1111": 29}
    assert diff["values"][0]["case_id"] == cid and diff["values"][0]["value"] is None
    assert (
        diff["values"][0]["endpoints"][1]["reason"] == "reference_width_exceeds_bound"
    )
    assert group["conditions"][report.HIGHER_NOISE][report.SHORT][
        "package_status_counts"
    ] == {"success": 29, "failed": 1}
    assert out["cost_by_origin"]["fresh"]["included_search_calls"] == 2560


def test_skipped_package_reduces_included_searches_without_inferring_total_attempts(
    report, complete
):
    prepared, records = complete
    first = spec()
    key = (first["id"], report.HIGHER_NOISE, report.SHORT)
    records[key] = slot(report, first, key[1], key[2], "not_run")
    result = report.summarize(prepared, records)
    fresh = result["cost_by_origin"]["fresh"]
    assert (fresh["included_search_calls"], fresh["planned_search_calls"]) == (
        2556,
        2560,
    )
    assert result["search_call_accounting"]["all_attempts_search_calls"] is None


@pytest.mark.parametrize("change", ["missing", "third_level", "origin", "swapped"])
def test_summary_refuses_unbound_origins_and_slots(report, complete, change):
    prepared, records = complete
    key = next(iter(records))
    if change == "missing":
        del records[key]
    elif change == "third_level":
        records[key[0], "from_250hz_old_sigma", key[2]] = records[key]
    elif change == "origin":
        records[key] = {**records[key], "matrix_origin": "fresh"}
    else:
        records[key] = {**records[key], "matrix_level": report.HIGHER_NOISE}
    with pytest.raises(ValueError):
        report.summarize(prepared, records)


@pytest.mark.parametrize("status", ["success", "failed", "not_run"])
def test_slot_exports_original_formula_all_points_and_exact_bytes_without_rendering_on_verify(
    report, tmp_path, monkeypatch, status
):
    case = SimpleNamespace(spec=spec())
    level, arm = report.HIGHER_NOISE, report.MIDDLE
    record = slot(report, case.spec, level, arm, status)
    data = historical.arrays()
    args = (tmp_path, case, level, arm, data, record)
    hashes = report.export_case_plots(*args)
    assert len(hashes) == 5
    [meta] = tmp_path.glob("*.json")
    bound = json.loads(meta.read_bytes())
    [formula] = tmp_path.glob("*.formula.txt")
    if status == "success":
        assert (
            formula.read_bytes()
            == record["original_candidate"]["display_equation"].encode()
        )
        assert bound["candidate"]["tree"] == record["original_candidate"]["tree"]
    else:
        assert bound["candidate"] is None and bound["reason"] in formula.read_text()
    assert (
        bound["duration_seconds"] == 512
        and bound["origin"] == "fresh"
        and bound["level"] == level
    )
    [table] = tmp_path.glob("*.csv")
    with table.open() as stream:
        points = list(csv.DictReader(stream))
    assert len(points) == 103 + 1024 + 1024 + 2
    assert points[0]["prediction_origin"] == "stored_native"
    assert points[-1]["grid"] == "endpoints"
    monkeypatch.setattr(
        report, "_figure", lambda *_: pytest.fail("Rendering during replay")
    )
    before = {p.name: p.stat().st_mtime_ns for p in tmp_path.iterdir()}
    assert report.export_case_plots(*args, verify_only=True) == hashes
    assert before == {p.name: p.stat().st_mtime_ns for p in tmp_path.iterdir()}
    [image] = tmp_path.glob("*.png")
    image.write_bytes(b"edited image")
    with pytest.raises(ValueError, match="differ"):
        report.export_case_plots(*args, verify_only=True)


def test_matrix_index_lists_all_cases_and_binds_overview_images(
    report, complete, tmp_path, monkeypatch
):
    prepared, records = complete
    monkeypatch.setattr(
        report.graphics, "_images", lambda fig: {"png": b"PNG", "svg": b"SVG"}
    )
    result = report.export_index(tmp_path, prepared, records)
    page = (tmp_path / "index.html").read_text()
    assert page.count(".formula.txt") == 800
    assert "640 Suchaufrufe aus Lauf 002 und 2560 aus der Ergänzungsserie" in page
    assert 'href="../results.json"' in page and "new_attempts" in page
    assert "Gesamtzahl kann unbekannt bleiben" in page
    assert (
        "signal_250_6ms" in page
        and "E / 512 s" in page
        and "Höherer Rauschpegel" in page
    )
    assert report.export_index(tmp_path, prepared, records, verify_only=True) == result
    [first, *_] = tmp_path.glob("*interaction.png")
    first.write_bytes(b"edited")
    with pytest.raises(ValueError, match="differ"):
        report.export_index(tmp_path, prepared, records, verify_only=True)


@pytest.mark.parametrize("magnitude", [1e308, math.nextafter(0, 1)])
def test_extreme_linear_scales_render_all_finite_values_in_both_figures(
    report, magnitude
):
    values = [-magnitude, magnitude]
    rows = [
        {
            "grid": "training",
            "time_s": index / 4096,
            "truth": value,
            "observed": value,
            "prediction": value,
            "residual_over_amplitude": value,
        }
        for index, value in enumerate(values)
    ]
    blocks = [
        {"block": index + 1, "value": value} for index, value in enumerate(values)
    ]
    exponent = math.frexp(magnitude)[1] - 1
    divisor = math.ldexp(1.0, exponent)
    for fig in (report._figure(rows, "Test"), report._overview(blocks, "Test")):
        for axis in fig.axes:
            assert axis.get_yscale() == "linear"
            assert axis.get_ylabel().endswith(f" / 2^{exponent}")
            lower, upper = axis.get_ylim()
            assert lower <= -magnitude / divisor <= magnitude / divisor <= upper
        images = report.graphics._images(fig)
        assert images["png"].startswith(b"\x89PNG") and b"<svg" in images["svg"]
    assert (
        [row["prediction"] for row in rows]
        == [row["value"] for row in blocks]
        == values
    )


def test_near_and_extreme_scales_are_selected_per_axis(report):
    rows = [
        {
            "grid": "training",
            "time_s": 0.0,
            "observed": 1.0,
            "prediction": 0.25,
            "truth": 1.0,
            "residual_over_amplitude": 1e308,
        }
    ]
    figure = report._figure(rows, "Test")
    try:
        top, bottom = figure.axes
        assert top.get_ylabel() == "Signalwert (dimensionslos)"
        assert bottom.get_ylabel().endswith(" / 2^1023")
    finally:
        figure.clear()
