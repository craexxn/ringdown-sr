"""Small adversarial controls for the read-only paired result export."""

import math
from pathlib import Path

import pytest


@pytest.fixture
def modules(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    from thesis_export import paired, paired_examples, paired_pdf

    return paired, paired_examples, paired_pdf


def _entry(value):
    return {
        "primary": {
            "value": value,
            "reason": "reference_width_exceeds_bound" if value is None else None,
        }
    }


def test_paired_contrast_intersection_preserves_failed_reference(modules):
    paired, _, _ = modules
    terms = next(terms for _, contrast, terms, _ in paired._specs() if contrast == "I")
    # D(H) = 0.75 - 0.25, D(R) = 0.25 - 0.50. Reduce within each level first.
    assert terms == [
        ("higher_noise", "E4096"),
        ("higher_noise", "E64"),
        ("reference", "E4096"),
        ("reference", "E64"),
    ]
    row = paired._pair(list(map(_entry, [0.75, 0.25, 0.25, 0.5])), terms)
    assert (row["left"], row["right"], row["value"]) == (0.5, -0.25, 0.75)
    lost = paired._pair(list(map(_entry, [0.75, 0.25, 0.25, None])), terms)
    assert lost["value"] is lost["right"] is None
    assert (lost["left"], lost["term3"]) == (0.5, 0.25)
    assert lost["reason"] == "reference.E64 reference_width_exceeds_bound"


def test_original_vs_additional_contrast_and_missing_partner(modules):
    paired, _, _ = modules
    rows = [
        {"block": i, "value": v}
        for i, v in enumerate((-0.25, 0.25, None, 0.0), start=1)
    ]
    archived = paired.assessment._paired_stats(rows, 4, primary=True)
    archived["is_primary"] = True
    s = paired._summarize(rows, archived)
    assert (s["available"], s["planned"], s["negative"], s["equal"], s["positive"]) == (
        3,
        4,
        1,
        1,
        1,
    )
    assert s["role"] == "primär" and s["scope"] == "bedingt"
    assert s["mean"] == s["median"] == 0 and s["sample_sd"] == 0.25
    assert s["mcse"] is s["lower"] is s["upper"] is None
    complete = rows[:2] + rows[3:]
    assert paired._summarize(complete, None)["lower"] is None
    with pytest.raises(ValueError, match="block differences"):
        paired._summarize(rows[::-1], archived)
    with pytest.raises(ValueError, match="paired mean"):
        paired._summarize(rows, {**archived, "mean": math.ulp(0.0)})


def test_match_case_ids_before_filter(modules):
    paired, _, _ = modules
    a, b = {"case_id": "a", "value": -1}, {"case_id": "b", "value": None}
    assert paired._complete([a, b], [a, b]) == [(-1, -1)]
    with pytest.raises(ValueError, match="Mismatched blocks"):
        paired._complete([a, b], [b, a])


def test_synthetic_index_rejects_missing_repeated_wrong_level(modules):
    paired, _, _ = modules
    orig = "signal_200_4ms-ar1-01"
    row = {
        "source_identity": {
            "signal_id": "signal_200_4ms",
            "model": "ar1",
            "block": 1,
            "condition": "ordinary",
            "case_id": orig,
        },
        "matrix_case_id": orig,
        "matrix_origin": "main_002",
        "matrix_level": "reference",
        "matrix_condition": "ordinary",
        "errors": {"main": {"relative_l2": 0.0}},
        **_entry(0.0),
    }
    for records, why in (
        ([row], "Incomplete"),
        ([row, row], "Duplicate"),
        ([{**row, "matrix_level": "higher_noise"}], "origin"),
    ):
        with pytest.raises(ValueError, match=why):
            paired._index({"main": {"sections": {}}, "matrix": {"records": records}})


def test_pdf_mapping_by_labels_and_duplicate_detection(modules):
    _, _, pdf = modules
    text = "250Hz 26,089¹ E64 +1,1300 * 10195 2/8\n200Hz Rref/4 K −0,25422 4/6"
    keys = {"200.Ref/4.K", "250.σ0,05.E64"}
    fields = ("mean", "available")
    rows = pdf._rows(text, keys, fields)
    assert rows["250.σ0,05.E64"]["mean"] == "+1,1300 × 10¹⁹⁵"
    assert rows["200.Ref/4.K"]["available"] == "4/6"
    with pytest.raises(ValueError, match="repeated"):
        pdf._rows(text + "\n" + text, keys, fields)
    with pytest.raises(ValueError, match="Incomplete"):
        pdf._rows("", keys, fields)


def test_shifted_white_columns_require_actual_match(modules):
    _, _, pdf = modules
    row = {"id": "200.Ref", "median_e64": 0.35}
    summaries = {(200, "white", "reference", "K-O"): {"median": 0.12000003}}
    entry = pdf._white_row(row, "median_e64", "+0,12000", "metric", summaries)
    assert not entry["match"] and entry["actual_contrast"] == "K-O"
    assert entry["computed"] == 0.35
    assert (
        pdf._white_row(row, "median_e64", "+0,12001", "metric", summaries)[
            "actual_contrast"
        ]
        is None
    )


def test_recover_cosine_slope_not_phase(modules):
    _, examples, _ = modules
    t = {"kind": "variable"}
    scale = {"kind": "constant", "value_hex": (-5 * math.tau).hex()}
    product = {"operator": "*", "children": [t, scale]}
    phase = {
        "operator": "-",
        "children": [product, {"kind": "constant", "value_hex": (2.0).hex()}],
    }
    tree = {"operator": "cos", "children": [phase]}
    assert examples._cosine_frequency(tree) == 5
    with pytest.raises(ValueError, match="No matching"):
        examples._cosine_frequency(phase)


def test_reconstruct_both_duration_differences_by_source_ids(modules):
    from thesis_export.paired_check import _reference

    case = "example"
    row = {"series": "matrix", "case_id": case, "contrast": "I"}
    outcomes = {}
    for i, (level, seconds, value) in enumerate(
        [
            ("higher_noise", 4096, 0.5),
            ("higher_noise", 64, 0.25),
            ("reference", 4096, 1.0),
            ("reference", 64, 0.25),
        ],
        1,
    ):
        uid = f"matrix.{case}.{level}.estimated_{seconds}s"
        outcomes[uid] = value
        row[f"use_id_{i}"] = uid
        row[f"term{i}"] = value
    assert _reference(outcomes, row) == -0.5
    row["use_id_2"] = row["use_id_4"]
    with pytest.raises(ValueError, match="Unmatched"):
        _reference(outcomes, row)
