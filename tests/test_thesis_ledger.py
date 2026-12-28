"""Artificial manuscript checks and fail-closed verification of the ledger."""

from pathlib import Path

import pytest


@pytest.fixture
def modules(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    from thesis_export import ledger, reading

    return ledger, reading


def example(l):
    item = {
        "kind": "text",
        "id": "a",
        "section": "Test",
        "text": "Es gab neun.",
        "printed": "neun",
        "page": 1,
        "pdf_state": "anchor",
    }
    inv = {
        "items": [item],
        "match": "paired",
        "sources": {"docx": {"sha256": "doc"}, "pdf": {"sha256": "pdf"}},
        "warnings": [],
        "sections": ["Test"],
    }
    link = {"id": "a", "key": "toy", "anchor": l.anchor(item)}
    bundle = {
        "inventory": inv,
        "mapping": {"docx": "doc", "bindings": [link]},
        "reviews": [],
        "assets": {},
        "evidence": {},
    }
    metric = {
        "value": 9,
        "key": "toy",
        "unit": "",
        "display": "9",
        "kind": "Anzahl",
        "source": "Test",
        "rule": "Summe",
        "target": "",
        "evidence": "",
    }
    rows = [{"value": n} for n in (3, 6)]
    recipe = {
        "rows": rows,
        "planned": len(rows),
        "rows_sha256": l.stamp(rows),
        "operation": "sum",
        "engine": "proof",
        "result": 9,
        "level": "Summe",
    }
    args = [
        bundle,
        {"toy": metric},
        {},
        {"toy": recipe},
        [{"bytes": 3}],
        {"files": {"a": "x"}},
        [],
    ]
    scope = l.compile_ledger(*args)[2]["scope"]
    for uid, decision in [("section:Test", "checked"), ("final", "final")]:
        bundle["reviews"].append(
            {
                "id": uid,
                "decision": decision,
                "scope": scope,
                "person": "Test",
                "date": "2000-01-01",
                "reason": "Synthetische Prüfung",
                "evidence": "Testbeleg",
            }
        )
    return args


def test_complete_toy_and_unassigned_insertion(modules):
    l, reader = modules
    args = example(l)
    reader.validate_recipes(args[1], args[3])
    rows, sections, status = l.compile_ledger(*args)
    assert status["complete"] and rows[0]["closed"] and sections[0]["reviewed"]
    assert status["archive_copies"] == "nicht bestätigt"
    args[0]["inventory"]["items"].append(
        dict(rows[0], id="b", text="Andere Studie", printed="vier")
    )
    next_rows, _, status = l.compile_ledger(*args)
    assert status["total"]["open"] == 1 and not status["complete"]
    assert l.changes(rows, next_rows)[-1]["change"] == "neu"
    assert l.changes(next_rows, rows)[-1]["change"] == "entfallen"
    assert l.changes(rows, [dict(rows[0], page=2)])[0]["change"] == "verschoben"


@pytest.mark.parametrize(
    "change",
    [
        "version",
        "missing",
        "code",
        "operand",
        "source",
        "issue",
        "conflict",
        "paper",
        "warning",
        "report",
    ],
)
def test_reviews_expire_and_reports_do_not_count(modules, change):
    l, _ = modules
    args = example(l)
    inv = args[0]["inventory"]
    if change == "version":
        inv["sources"]["docx"]["sha256"] = "changed"
    if change == "missing":
        inv["sources"].clear()
    if change == "code":
        args[5]["files"]["a"] = "changed"
    if change == "operand":
        args[3]["toy"]["rows"][0]["value"] = 8
    if change == "source":
        args[4][0]["bytes"] = None
    if change == "issue":
        args[-1].append({"key": "lost", "blocking": True})
    if change == "conflict":
        inv["items"][0]["pdf_state"] = "conflict"
    if change == "paper":
        inv["items"][0].update(text="Zehn", printed="10")
    if change == "warning":
        inv["warnings"].append("Formel nicht lesbar")
    if change == "report":
        args[3].clear()
    rows, _, status = l.compile_ledger(*args)
    assert not status["complete"] and len(status["stale_reviews"]) == 2
    if change in ("report", "paper", "version", "missing", "conflict"):
        assert not rows[0]["closed"]


def test_mismatched_images_and_equal_printed_values(modules):
    l, _ = modules
    item = {
        "kind": "cell",
        "printed": "4",
        "headers": "K − O | Median",
        "row_values": ["200 Hz", "Rref"],
    }
    assert l.consistent(item, {"key": "white_ordinary.200.Ref.median_k"})
    for key in [
        "white_ordinary.200.Ref.median_e64",
        "white_ordinary.200.Ref/4.median_k",
        "white_ordinary.250.Ref.median_k",
    ]:
        assert not l.consistent(item, {"key": key})
    assert not l.consistent(
        item, {"key": "white_ordinary.200.Ref.median_k", "na": True}
    )
    image = {
        "kind": "figure",
        "text": "Bild",
        "printed": "Bild",
        "section": "Test",
        "image_sha256": "one",
        "id": "a",
    }
    row = l.line(
        image,
        [{"plot": "a", "image_sha256": "two"}],
        {},
        {"a": {}},
        {},
        {"decision": "visual"},
    )
    assert not row["closed"] and row["status"] == "Bildzuordnung offen"


def test_display_precision_and_fractions(modules):
    l, _ = modules
    for v, s in [
        (1e-9, "10⁻⁹"),
        (3.1e-7, "3,1 ⋅ 10⁻⁷"),
        ("2/11", "zwei von elf"),
        (2, "beiden"),
    ]:
        assert l.compare(v, s)[0] == "gleich"
    for v, s in [
        ("2/3", "2/4"),
        ("2/3", "4/6"),
        (19, "18"),
        (1e9, "109"),
        (-1.35, "+1,4"),
        (1.25, "1,3"),
    ]:
        assert l.compare(v, s)[0] == "abweichend"
    assert l.compare(1.25, "1,2")[0] == "Rundung"
    assert l.compare(3, "3 %", "pp")[0] == "Einheit prüfen"
    assert l.compare(3, "3 Prozentpunkte", "%")[0] == "Einheit prüfen"
    assert l.compare(None, "–")[0] == "Beleg fehlt"


def test_resealed_status_is_not_a_certificate(modules, tmp_path):
    l, reader = modules
    from thesis_export import verify
    from thesis_export.book import dump

    args = example(l)
    args[0]["reviews"].clear()
    rows, sections, status = l.compile_ledger(*args)
    status = reader.derived_status(status, args[1], {}, {}, [])
    digital = tmp_path / "digital"
    private = tmp_path / "pruefung"
    digital.mkdir()
    private.mkdir()
    for name in ("start.html", "checkliste.csv", "abweichungen.html"):
        (private / name).write_text("demo")
    dump(tmp_path / reader.BUNDLE, args[0])
    dump(tmp_path / reader.RECIPES, args[3])
    for key, obj in {
        "metrics": list(args[1].values()),
        "manifest": {"figures": {}, "tables": {}},
        "inputs": args[4],
        "issues": [],
        "fundstellen": rows,
        "abschnitte": sections,
        "comparisons": reader.comparisons(rows),
        "differences": [],
        "locations": args[0]["inventory"]["items"],
        "uses": [],
    }.items():
        dump(digital / (key + ".json"), obj)
    dump(private / "pruefdateien.json", verify.manifest(tmp_path))
    dump(private / "status.json", status)
    verify.seal(tmp_path)
    reader.validate(tmp_path, status, verify.manifest(tmp_path))
    dump(private / "status.json", dict(status, complete=True, state="complete"))
    verify.seal(tmp_path)
    with pytest.raises(ValueError, match="Abdeckungsregel"):
        verify.check(tmp_path)


def test_combined_preflight(modules, monkeypatch, tmp_path, capsys):
    from thesis_export import inputs

    monkeypatch.setattr(
        inputs, "INPUTS", {"a": ("absent", "wrong"), "b": ("changed", "wrong")}
    )
    (tmp_path / "changed").write_text("a")
    assert not inputs.preflight(tmp_path, {})
    text = capsys.readouterr().out
    assert "Pflichtdatei fehlt" in text and "falsch zugeordnet" in text


def test_intervals_and_gaps(modules):
    l, _ = modules
    from thesis_export import figure_checks, proof_ledger

    rows = [{"block": 6, "constants": [0.0, 0.0, 0.0, 8.0, 5.0, 1.0]}]
    data = {"planned": 1, "rows": rows, "rows_sha256": l.stamp(rows)}
    import math

    assert (
        figure_checks.replay(dict(data, operation="distance_s")) == 0.2 - math.pi / 16
    )
    with pytest.raises(ValueError):
        proof_ledger.replay(dict(data, operation="rank.total", planned=2))
