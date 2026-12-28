"""Small, independent controls for denominator evidence, trees and curve grids."""

import gzip
import json
from pathlib import Path
from types import SimpleNamespace

import pytest


@pytest.fixture
def checks(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    from thesis_export import structural_checks

    return structural_checks


def _bounds(lo, hi):
    return {
        k: {"numerator_hex": hex(n), "denominator_hex": "0x3e8"}
        for k, n in (("lower", lo), ("upper", hi))
    }


def _recipe(checks, rows, op):
    return {
        "operation": op,
        "rows": rows,
        "rows_sha256": checks.stamp(rows),
        "planned": len(rows),
    }


def test_gap_requires_an_open_original_and_strict_opposition(checks):
    witness = {
        "status": "proven_zero",
        "time_s": _bounds(2, 7),
        "left": _bounds(-2, -1),
        "right": _bounds(1, 2),
    }
    selected = {
        "use_id": "one",
        "witness": witness,
        "end_ms": 25,
        "reason": None,
        "domain": "unresolved",
    }
    missing = {
        "use_id": "two",
        "domain": None,
        "reason": "no selection",
        "witness": None,
    }
    proven = dict(selected, use_id="three", domain="nonremovable_singularities")
    rows = [selected, missing, proven]
    for op, n in (
        ("n", 2),
        ("open", 1),
        ("confirmed", 1),
        ("defined", 0),
        ("nonremovable", 1),
    ):
        assert checks.replay(_recipe(checks, rows, "domain." + op)) == n
    with pytest.raises(ValueError, match="Doppelte"):
        checks.replay(_recipe(checks, [selected, selected], "domain.n"))
    with pytest.raises(ValueError, match="Vorzeichenwechsel"):
        checks._witness(witness, 5)
    witness["left"] = _bounds(-2, 0)
    with pytest.raises(ValueError, match="Vorzeichenwechsel"):
        checks.replay(_recipe(checks, rows, "domain.confirmed"))


def test_mask_replaces_only_constants_and_matches_by_first_id(checks):
    t = {"kind": "variable", "index": 1}

    def tree(value, reverse):
        children = [t, {"kind": "constant", "value_hex": value.hex()}]
        return {
            "kind": "operator",
            "operator": "-",
            "children": children[::-1] if reverse else children,
        }

    formulas = []
    uses = []
    structure = {}
    for i, reverse in [(3, False), (1, False), (2, True)]:
        uid = str(i)
        expr = tree(float(i), reverse)
        formulas.append({"package_id": uid, "tree": expr})
        uses.append(
            {
                "use_id": uid,
                "package_id": uid,
                "case_id": "test",
                "source_path": "toy",
                "reason": None,
                "tree_sha256": checks.sources.sha256(checks.sources.json_bytes(expr)),
            }
        )
        structure[uid] = {"descriptor": json.dumps(checks._mask(expr))}
    book = SimpleNamespace(datasets={"formulas": formulas}, data=lambda *_: None)
    matched = checks._patterns(book, uses, structure)
    assert [(r["match"], r["use_id"]) for r in matched] == [("A.1", "1"), ("A.2", "3")]
    structure["2"]["descriptor"] = structure["3"]["descriptor"]
    with pytest.raises(ValueError, match="Originalbaum"):
        checks._patterns(book, uses, structure)


def test_relative_norm_from_points_and_replay(checks, monkeypatch, tmp_path):
    times = {"training": [0, 1], "main": [2, 3], "support": [4, 5]}
    monkeypatch.setattr(checks, "axes", lambda n: times)
    source = "toy.csv.gz"
    u = {
        "points": source,
        "package_sha256": "toy",
        "L25": 1.0,
        "L_train": 1.0,
        "L_support": 1.0,
        "use_id": "A",
    }
    with gzip.open(tmp_path / source, "wt") as f:
        f.write("package_sha256,grid,index_zero_based,time_s,prediction,truth\n")
        for grid, (a, b) in times.items():
            f.write(f"toy,{grid},0,{a},0,3\ntoy,{grid},1,{b},8,4\n")
    norms = checks._norms(tmp_path, u)
    assert (
        norms["main"]["sum_error_squared"] == norms["main"]["sum_truth_squared"] == 25
    )
    row = dict(norms["main"], use_id="A")
    rec = _recipe(checks, [row], "relative_pct")
    assert checks.replay(rec) == 100
    row["truth_norm"] = 1
    with pytest.raises(ValueError, match="geänderte"):
        checks.replay(rec)
    with pytest.raises(ValueError, match="Rasterfehler"):
        checks._norms(tmp_path, dict(u, L25=1.01))
    with pytest.raises(ValueError, match="Zeitraster"):
        checks._norms(tmp_path, dict(u, package_sha256="changed"))


def test_group_counts_keep_all_scheduled_slots(checks):
    common = [{"group": "Erg.a", "pattern": v} for v in ("p", "p", None, None)]
    separate = [{"group": "002.b", "pattern": v} for v in ("p", "q", None)]
    assert checks._aggregate(common, "pct") == 50
    assert checks._aggregate(common, "twice") == 1
    assert checks._aggregate(common + separate, "additional") == 1
    assert checks._aggregate(common + separate, "unique") == 1
    assert checks._aggregate(common + separate, "groups_2") == 1
