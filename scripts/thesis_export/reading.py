"""Connect the independent manuscript inventory with immutable export evidence."""

import json
from collections import defaultdict
from pathlib import Path

from . import ledger, verify, word
from .book import datafiles, digest, dump

PROOF_DIR = "pruefung"
BUNDLE = "pruefung/grundlagen.json"
RECIPES = "pruefung/rechenwege.json"


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def begin(root, docx, pdf, bindings, reviews):
    inv = word.inventory(docx, pdf, root)
    mapping = load(bindings) if bindings else {}
    records = load(reviews) if reviews else []
    if not isinstance(records, list) or not isinstance(mapping, dict):
        raise TypeError("Prüfvermerke als Liste, Zuordnungen als Objekt erwartet")
    # New statements or findings not located by the reader may be added locally.
    for entry in mapping.get("additions", []):
        if not all(
            entry.get(k)
            for k in (
                "text",
                "printed",
                "section",
                "id",
                "reason",
                "person",
                "date",
                "evidence",
            )
        ):
            raise ValueError("Unvollständige Ergänzung")
        if entry["section"] not in inv["sections"] or entry.get("source") not in {
            x["sha256"] for x in inv["sources"].values()
        }:
            raise ValueError("Manuelle Fundstelle gehört nicht zu dieser Fassung")
        inv["items"].append({**entry, "kind": "supplement"})
    for name, p in (("docx", docx), ("pdf", pdf)):
        if p and digest(p) != inv["sources"][name]["sha256"]:
            raise ValueError("Fassung beim Einlesen geändert")
    return {"inventory": inv, "mapping": mapping, "reviews": records}


def inventory_only(root, docx, pdf, previous=None):
    if previous and root.resolve().is_relative_to(previous.resolve()):
        raise ValueError("Frühere Ausgabe unverändert lassen")
    root.mkdir(parents=True, exist_ok=False)
    bundle = begin(root, docx, pdf, None, None)
    inv = bundle["inventory"]
    dump(root / "inventar.json", inv)
    datafiles(
        root, "fundstellen", [dict(**r, anchor=ledger.anchor(r)) for r in inv["items"]]
    )
    dump(
        root / "zuordnung.json",
        {
            **{k: v["sha256"] for k, v in inv["sources"].items()},
            "bindings": [],
            "additions": [],
        },
    )
    if previous:
        verify.check(previous)
        if (previous / BUNDLE).exists():
            before = load(previous / BUNDLE)
            bound, _ = ledger.read_bindings(
                before["inventory"],
                before["mapping"],
                ledger.index(load(previous / "digital/metrics.json"), "key"),
            )
            fresh = ledger.index(inv["items"])
            # This file deliberately cannot be consumed as a map.
            proposals = [
                {
                    "id": key,
                    "entries": entries,
                    "unchanged": key in fresh
                    and ledger.anchor(fresh[key]) == entries[0]["anchor"],
                    "new_anchor": ledger.anchor(fresh[key]) if key in fresh else None,
                }
                for key, entries in bound.items()
            ]
            dump(root / "pruefvorschlaege.json", proposals)
    print(
        "Inventar",
        len(inv["items"]),
        "Fundstellen ·",
        inv["match"],
        root / "fundstellen.csv",
    )
    for w in inv["warnings"]:
        print("Offen", w)


def supplement(book, issues):
    from .pilot import PREFLIGHT, SHARED

    optional = {
        i["filename"]: i for i in book.datasets["inputs"] if i["series"] == "optional"
    }
    claims = {
        "continuation.zip": "Originalgalerie der synthetischen Hauptserie",
        "matrix-supplement.zip": "Originalgalerie der Ergänzung",
        SHARED: "Vollständige Eingabedaten 002. Für die Vorlaufzahlen genügt der Einzelbericht.",
        PREFLIGHT: "Vorlauf 002 · acht Worker",
    }
    for name, r in optional.items():
        if r["bytes"] or (name == PREFLIGHT and optional[SHARED]["bytes"]):
            continue
        yield {
            "filename": name,
            "sha256": r["sha256"],
            "affected": claims.get(
                name, "Originalarchiv / zusätzlicher Nachweis · " + name.split(".")[0]
            ),
            "status": "fehlt für Zusatznachweis",
            "location": "Lokale Forschungsablage gemäß docs/results_index.md",
            "command": f'cd "$eingaben" && echo "{r["sha256"]}  {name}" | sha256sum --check -',
        }
    if any(i["key"] == "aborted_001" for i in issues):
        yield {
            "filename": "main-study-manjaro-001-partial.tar.gz",
            "sha256": "nicht registriert",
            "affected": "Abgebrochener Lauf 001 · Dauer und CPU, Aufrufprotokoll erforderlich",
            "status": "Originalzeitbeleg offen",
            "location": "Manjaro · ursprünglicher Laufordner 001",
            "command": 'sha256sum "$eingaben/main-study-manjaro-001-partial.tar.gz"  # Identität gesondert klären',
        }


def history(book, previous, lines):
    if not previous:
        return
    verify.check(previous)
    old = load(previous / "pruefung/status.json")
    if old["format"] == ledger.FORMAT:
        diffs = ledger.changes(load(previous / "digital/fundstellen.json"), lines)
    else:
        # Legacy comparisons lack Word identities. Only compare stable keys.
        earlier = load(previous / "digital/comparisons.json")
        by_key = defaultdict(list)
        for row in lines:
            for c in row["checks"]:
                by_key[c["key"]].append((c, row["id"]))
        diffs = []
        for r in earlier:
            group = by_key[r["key"]]
            changes = [c for c, _ in group if c["comparison"] not in ledger.PASS]
            diffs.append(
                {
                    "key": r["key"],
                    "before": r["printed"],
                    "old": r["comparison"],
                    "change": "nur Kennungsvergleich · ältere PDF ohne Word-Anker",
                    "result": "kein neuer Bezug"
                    if not group
                    else "offen"
                    if changes
                    else "jetzt passend",
                    "uses": [uid for _, uid in group],
                    "after": [c["printed"] for c, _ in group],
                }
            )
    book.data(
        "revision",
        diffs,
        "Fassungsvergleich ohne Übernahme von Prüfvermerken. Vorherige Prüfsummenliste "
        + digest(previous / "SHA256SUMS"),
    )


def comparisons(rows):
    return [
        {
            **c,
            "id": r["id"],
            "page": r["page"],
            "location": r["section"],
            "row": r["row"],
            "col": r["col"],
            "table": r["table"],
            "pdf_state": r["pdf_state"],
        }
        for r in rows
        for c in r["checks"]
    ]


def recalc(recipe):
    if recipe.get("engine") == "proof":
        from .proof_ledger import replay
    elif recipe.get("engine") == "structural":
        from .structural_checks import replay
    elif recipe.get("engine") == "figure":
        from .figure_checks import replay
    elif recipe.get("engine") == "pilot":
        from .pilot_checks import replay
    elif recipe.get("engine") == "plan":
        from .plan_checks import replay
    elif recipe.get("engine") == "example":
        from .example_checks import replay
    elif recipe.get("engine") == "cost":
        from .cost_checks import replay
    elif recipe.get("engine") == "contrast":
        from .contrast_checks import replay
    else:
        from .operands import replay
    return replay(recipe)


def validate_recipes(metrics, recipes):
    for k, r in recipes.items():
        if r.get("engine") == "example":
            from verify_window_metrics import Comparisons

            Comparisons()(k, r["direct"], r["result"])
        if (
            k not in metrics
            or recalc(r)
            != (r["direct"] if r.get("engine") == "example" else r["result"])
            or r["result"] != metrics[k]["value"]
        ):
            raise ValueError("Rechenweg inkonsistent · " + k)


def assets(root):
    return {
        p.relative_to(root).as_posix(): digest(p)
        for d in ("pruefung/bilder", "abbildungen")
        for p in sorted((root / d).rglob("*"))
        if p.is_file()
    }


def build(book, reports, bundle, code, previous):
    from . import (
        contrast_checks,
        cost_checks,
        example_checks,
        extra_cells,
        figure_checks,
        hanford_figures,
        operands,
        pilot_checks,
        plan_checks,
        proof_ledger,
        structural_checks,
    )

    inv = bundle["inventory"]
    extra_cells.build(book, reports)
    hanford_figures.build(book, reports)
    recipes = operands.build(book, reports)
    proof_ledger.build(book, reports, recipes)
    figure_checks.add(book, reports, recipes)
    pilot_checks.add(book, recipes)
    plan_checks.add(book, reports, recipes)
    contrast_checks.add(book, recipes)
    structural_checks.add(book, recipes)
    example_checks.add(book, recipes)
    cost_checks.add(book, recipes)
    for m in book.metrics.values():
        m.update(page=[], expected="")
    for m in [*book.figures.values(), *book.metadata.values()]:
        m.update(page=[], number=None)
    for issue in book.issues:
        issue["page"] = []
    bundle["assets"] = assets(book.root)
    # Later verification reconstructs this link to the original, versioned data files.
    bundle["evidence"] = {
        k: digest(book.root / "digital" / (k + ".json")) for k in book.datasets
    }
    bound, _ = ledger.read_bindings(inv, bundle["mapping"], book.metrics)
    for item in inv["items"]:
        for entry in bound.get(item["id"], []):
            m = book.metrics.get(entry.get("key"))
            if m and item.get("page") and item["page"] not in m["page"]:
                m["page"].append(item["page"])
    rows, checklist, status = ledger.compile_ledger(
        bundle,
        book.metrics,
        book.figures,
        recipes,
        book.datasets["inputs"],
        code,
        book.issues,
    )
    data = comparisons(rows)
    book.data(
        "comparisons",
        data,
        "Einzelbezüge zum aktuellen Manuskript. Differenz = gedruckt minus gerechnet, ohne Zwischenrundung.",
    )
    book.data(
        "differences",
        [x for x in data if x["comparison"] not in ledger.PASS],
        "Abweichungen und unklare Lesarten der verknüpften Angaben.",
    )
    book.data(
        "fundstellen",
        rows,
        "Belegte, offene und ausgenommene Stellen. Identität und Kontext getrennt.",
    )
    book.data(
        "abschnitte",
        checklist,
        "Vollständigkeit und Sichtprüfung je Abschnitt, einschließlich leerer Abschnitte.",
    )
    book.data(
        "locations",
        inv["items"],
        "Inventar vor dem Abgleich, einschließlich Formeln und Verweisen. Keine Bestätigung allein durch Seitenanker.",
    )
    book.data(
        "captions",
        [i for i in inv["items"] if i["kind"] in ("figure", "illustration")],
        "Bildbezüge der Fassung, ohne automatische Freigabe.",
    )
    book.data(
        "fehlende_belege",
        supplement(book, book.issues),
        "Fehlende Zusatzbelege und Wege zur lokalen Identitätskontrolle.",
    )
    work = bundle["mapping"].get("worklist", [])
    if work and bundle["mapping"].get("docx") == inv["sources"].get("docx", {}).get(
        "sha256"
    ):
        book.data(
            "arbeitsliste",
            work,
            "Optionale historische Zellhinweise. Keine Berechnungsquelle.",
        )
    history(book, previous, rows)
    dump(book.root / BUNDLE, bundle)
    dump(book.root / RECIPES, recipes)
    return status, recipes


def derived_status(status, metrics, figures, tables, uses):
    return dict(
        status,
        tables=len(tables),
        figures=len(figures),
        metrics=len(metrics),
        uses=len(uses),
        packages=len({x["package_id"] for x in uses}),
    )


def validate(root, status, sums):
    bundle = load(root / BUNDLE)
    recipes = load(root / RECIPES)
    if assets(root) != bundle["assets"]:
        raise ValueError("Bildbestand geändert")
    for key, sha in bundle["evidence"].items():
        verify.require(sums.get(f"digital/{key}.json") == sha, "Datenbindung " + key)

    def read(name):
        return load(root / "digital" / f"{name}.json")

    metrics = ledger.index(read("metrics"), "key")
    manifest = read("manifest")
    validate_recipes(metrics, recipes)
    rows, sections, recomputed = ledger.compile_ledger(
        bundle,
        metrics,
        manifest["figures"],
        recipes,
        read("inputs"),
        status["code"],
        read("issues"),
    )
    verify.require(
        rows == read("fundstellen") and sections == read("abschnitte"),
        "Fundstellen und Abschnitte",
    )
    checks = comparisons(rows)
    verify.require(
        checks == read("comparisons")
        and [x for x in checks if x["comparison"] not in ledger.PASS]
        == read("differences"),
        "Druckvergleich",
    )
    verify.require(
        read("locations") == bundle["inventory"]["items"], "Manuskriptinventar"
    )
    verify.require(
        status
        == derived_status(
            recomputed, metrics, manifest["figures"], manifest["tables"], read("uses")
        ),
        "Abdeckungsregel",
    )
    for name in (
        "pruefung/start.html",
        "pruefung/checkliste.csv",
        "pruefung/abweichungen.html",
        "pruefung/pruefdateien.json",
    ):
        verify.require(name in sums, name)
    expected = load(root / "pruefung/pruefdateien.json")
    verify.require(
        expected
        == {
            k: v
            for k, v in sums.items()
            if k not in ("pruefung/pruefdateien.json", "pruefung/status.json")
        },
        "Prüfdateien",
    )


def inspect(root, key):
    verify.check(root)
    recipes = load(root / RECIPES)
    sites = load(root / "digital/fundstellen.json")
    selected = {
        c["key"] for row in sites if row["id"] == key for c in row["checks"]
    } or {key}
    metrics = ledger.index(load(root / "digital/metrics.json"), "key")
    requested = next((r for r in sites if r["id"] == key), None)
    result = requested["closed"] if requested else True
    for name in sorted(selected):
        if name not in metrics:
            matches = [r for r in sites if r["id"] == name]
            if not matches:
                raise ValueError("Unbekannte Kennung " + name)
            print(json.dumps(matches[0], ensure_ascii=False))
            result = False
            continue
        metric = metrics[name]
        print(name, metric["label"], "·", metric["source"], metric["evidence"])
        if name not in recipes:
            print(
                "Kein unabhängiger Einzelweg hinterlegt · Exportwert", metric["value"]
            )
            result = False
        else:
            recipe = recipes[name]
            print(recipe["rule"], recipe["check"])
            if name.startswith("h1.rank."):
                from .proof_ledger import rank_cases

                certs = load(root / "digital/h1_certificates.json")
                trees = ledger.index(load(root / "digital/formulas.json"), "package_id")
                if (
                    list(rank_cases(certs, {k: v["tree"] for k, v in trees.items()}))
                    != recipe["rows"]
                ):
                    raise ValueError("Rangzertifikate geändert")
            for row in recipe["rows"]:
                print(json.dumps(row, ensure_ascii=False))
            label = "Nachgerechnet" if recipe.get("verified", True) else "Archivwert"
            result &= recipe.get("verified", True)
            print(label, recalc(recipe), "· Exportwert", metric["value"])
        for row in sites:
            for c in row["checks"]:
                if c["key"] == name:
                    print(row["id"], c["printed"], c["comparison"])
                    if not requested or row["id"] == key:
                        result &= row["closed"]
    return 0 if result else 2
