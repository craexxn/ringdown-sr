"""Static, offline views. Private prose goes into escaped data, never into script code."""

import csv
import json
from collections import defaultdict
from pathlib import Path

from . import ledger
from .book import encode, native
from .views import a, e, grid, page, tr


def spreadsheet(path, rows):
    # Protect spreadsheet users from formulas contained in Word strings.
    def clean(x):
        s = encode(x)
        if isinstance(s, str) and s.lstrip().startswith(("=", "+", "-", "@")):
            return "'" + s
        return s

    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream, delimiter=";")
        keys = list(dict.fromkeys(k for row in rows for k in row))
        writer.writerow(keys)
        for row in rows:
            writer.writerow([clean(row.get(k)) for k in keys])


def differences(root, rows, status, groups, checklist):
    body = (
        "<nav>"
        + a("start.html", "Fundstellen durchsuchen")
        + a("../digital/differences.csv", "Druckabweichungen und offene Lesarten")
        + a("../digital/fehlende_belege.csv", "Fehlende Belege")
        + "</nav>"
    )
    body += "<h2>Vor der Übernahme in die Arbeit</h2>"
    body += "<p>Abweichungen zuerst am ungerundeten Einzelwert prüfen. Stimmen Verfahren, Grundgesamtheit, Nenner, Ausfallregel und Einheit, kann die korrigierte Darstellung in Word übernommen werden. Anschließend beide Dateien neu ausgeben und die Zuordnungen erneut prüfen. Eine geänderte Zuordnung kann sämtliche Folgestellen betreffen.</p>"
    body += (
        "<ul>"
        + "".join(
            "<li>" + e(x) + "</li>"
            for x in status["warnings"]
            + status["invalid_bindings"]
            + status["stale_reviews"]
        )
        + "</ul>"
    )
    body += (
        "<ul>"
        + "".join(
            "<li>" + e(x["reason"]) + " " + e(x["need"]) + "</li>"
            for x in status["issues"]
        )
        + "</ul>"
    )
    problems = []
    for r in rows:
        for c in r["checks"]:
            if c["comparison"] in ledger.PASS:
                continue
            tip = (
                c.get("note")
                or c.get("condition")
                or "Zuordnung vor Änderung prüfen. Richtung und Größenordnung können die Aussage ändern."
            )
            problems.append(
                tr(
                    [
                        a("start.html#" + r["id"], r["section"]),
                        e(c["key"]),
                        e(c["printed"]),
                        e(c["display"]),
                        e(c["comparison"]) + " · " + e(tip),
                        " ".join(
                            a("start.html#" + s, str(j + 1))
                            for j, s in enumerate(groups[c["key"]])
                        ),
                    ]
                )
            )
    body += grid(
        ["Stelle", "Kennung", "Gelesen", "Vorschlag", "Prüfbedarf", "Verwendungen"],
        problems,
    )
    body += "<h2>Abschnitt für Abschnitt</h2><p>Überschriften ohne Inhalt und ausgelassene Bildteile eigens kontrollieren. Literatur, Formelsatz, Tabellenköpfe, Aufzählungen, Fußnoten und Schlussfolgerungen in Word und PDF mit der Liste vergleichen. Ein fehlender Nachweis eines Vorteils belegt keine Gleichwertigkeit.</p>"
    body += grid(
        ["Abschnitt", "Fundstellen", "Zugeordnet", "Offen", "Sichtprüfung"],
        [
            tr(
                [
                    e(x["section"]) + (" · nur Überschrift" if x.get("empty") else ""),
                    str(x["total"]),
                    str(x["assigned"]),
                    str(x["open"]),
                    "dokumentiert" if x["reviewed"] else "offen",
                ]
            )
            for x in checklist
        ],
    )
    page(root / "abweichungen.html", "Befunde und nächste Schritte", body, wide=True)


def write(book, bundle, recipes, status):
    root = book.root / "pruefung"
    (root / "einzelwerte").mkdir()
    rows = book.datasets["fundstellen"]
    items = ledger.index(bundle["inventory"]["items"])
    groups = defaultdict(list)
    flat = []
    data = {}
    for r in rows:
        i = items[r["id"]]
        for c in r["checks"]:
            groups[c["key"]].append(r["id"])
        for c in r["checks"] or [{}]:
            flat.append(
                {
                    "Kennung": r["id"],
                    "Abschnitt": r["section"],
                    "Seite": r["page"],
                    "Art": r["kind"],
                    "Tabelle": r["table"],
                    "Zeile": r["row"],
                    "Spalte": r["col"],
                    "Kopf": i.get("headers"),
                    "Zeilenschlüssel": i.get("stub"),
                    "Abbildung": r["figure"],
                    "Wortlaut": r["text"],
                    "Druck": r["printed"],
                    "Wert": c.get("value"),
                    "Anzeige": c.get("display"),
                    "Einheit": c.get("unit"),
                    "Differenz": c.get("difference"),
                    "Schlüssel": c.get("key", r["plot"]),
                    "Anker": r["anchor"],
                    "Ergebnis": r["status"],
                    "Tiefe": c.get("level"),
                    "Beleg": c.get("evidence"),
                    "Prüfung": r["decision"],
                    "Hinweis": c.get("note"),
                    "Bedingung": c.get("condition"),
                    "PDF": r["pdf_state"],
                }
            )
        if r["plot"]:
            from .hanford_figures import compare_images

            data[r["id"]] = compare_images(book.root, i, book.figures[r["plot"]])
    spreadsheet(root / "checkliste.csv", flat)
    spreadsheet(root / "bildvergleich.csv", [dict(id=k, **v) for k, v in data.items()])
    differences(root, rows, status, groups, book.datasets["abschnitte"])
    # The same metric can appear hundreds of times. Store its operand file once.
    files = {}
    for k, rec in recipes.items():
        name = "einzelwerte/" + ledger.stamp(k)[:20] + ".csv"
        files[k] = name
        values = rec["rows"]
        with (root / name).open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(
                f,
                list(dict.fromkeys(k for row in values for k in row)),
                lineterminator="\n",
            )
            writer.writeheader()
            for row in values:
                writer.writerow({k: encode(x) for k, x in row.items()})
    spreadsheet(
        root / "rechenwege.csv",
        [
            {
                "Kennung": k,
                "Datei": files[k],
                "Tiefe": r["level"],
                "Rechnung": r["rule"],
                "Einzelwerte": len(r["rows"]),
            }
            for k, r in recipes.items()
        ],
    )
    links = [
        ("checkliste.csv", "Prüfliste"),
        ("abweichungen.html", "Abweichungen"),
        ("bildvergleich.csv", "Bildvergleich"),
        ("rechenwege.csv", "Rechenwege"),
        ("../digital/faelle.html", "Alle Fälle"),
        ("../digital/abschnitte.csv", "Abschnitte"),
        ("../digital/inputs.csv", "Belege"),
        ("../digital/fehlende_belege.csv", "Fehlende Dateien"),
        ("status.json", "Prüfprotokoll"),
    ]
    if "revision" in book.datasets:
        links.append(("../digital/revision.csv", "Fassungsvergleich"))
    if "arbeitsliste" in book.datasets:
        links.append(("../digital/arbeitsliste.csv", "Arbeitsliste"))
    script = Path(__file__).with_name("reader.js").read_text()
    css = Path(__file__).with_name("reader.css").read_text()
    counts = status["total"]
    body = f"""<!doctype html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Eine Angabe selbst prüfen</title><style>{css}</style></head>
<body><header><nav><a href="../index.html">← Gesamtausgabe</a><span>RINGDOWN-SR　/　{e(status["revision"])}</span></nav>
<h1>Eine Angabe selbst prüfen</h1>
<p>{counts["total"]} Fundstellen　·　{counts["assigned"]} zugeordnet　·　{status["results"]} verschiedene Kennzahlen　·　{counts["different"]} abweichend</p>
<nav>{"".join(a(p, label) for p, label in links)}</nav></header>
<main><aside><label for="q">Wortlaut, Kennung oder Fall</label>
<input id="q" type="search" placeholder="z. B. E64 oder 23 von 30">
<select id="chapter" aria-label="Abschnitt"><option value="">Alle Abschnitte</option></select>
<select id="filter" aria-label="Status"><option value="">Alle Fundstellen</option>
<option>Offen</option><option>Abweichend</option><option>Nachgerechnet</option><option>Mit Bezug</option><option>Ohne Bezug</option><option>Abbildungen</option><option>Tabellen</option><option>Anhang</option><option>Text</option></select>
<div class="pager"><button id="prev">Zurück</button><span id="amount"></span><button id="next">Weiter</button></div>
<div id="list"></div></aside><article id="detail"></article></main>
<noscript>Für die interaktive Ansicht JavaScript aktivieren oder die Prüfliste und den statischen Abweichungsbericht öffnen.</noscript>"""
    # Avoid network requests and browser restrictions on fetch(file://).
    obj = {
        "rows": rows,
        "items": items,
        "figures": book.figures,
        "recipes": recipes,
        "files": files,
        "groups": groups,
        "metrics": book.metrics,
        "sections": book.datasets["abschnitte"],
        "inputs": book.datasets["inputs"],
        "images": data,
        "uses": ledger.index(book.datasets["uses"], "use_id"),
        "status": status,
    }
    payload = json.dumps(
        obj, ensure_ascii=False, allow_nan=False, default=native, separators=(",", ":")
    ).replace("<", r"\u003c")
    (root / "start.html").write_text(
        body
        + '<script type="application/json" id="data">'
        + payload
        + "</script><script>"
        + script
        + "</script></body></html>",
        encoding="utf-8",
    )
