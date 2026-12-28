"""Static, local-only publication views. The table cells all use the same registry."""

from html import escape
from urllib.parse import quote

from .book import datafiles, digest, dump

CSS = """
*{box-sizing:border-box}
body{background:#fff;margin:3.8vw auto;max-width:1150px;padding:0 24px;color:#192f3e;
font:16px/1.5 'Segoe UI',Arial,sans-serif;font-variant-numeric:tabular-nums}
a{color:#075877;text-underline-offset:3px}
h1,h2,h3{line-height:1.2;font-family:Georgia,serif;font-weight:normal}
h1{font-size:2.1rem;margin:.5em 0} h2{margin:1.5em 0 .45em}
header{border-top:5px solid #07394d;padding-top:1em;font-size:.84em;letter-spacing:.04em}
aside{background:#f4f3ec;border-left:4px solid #ad542c;padding:.6em 1em;margin:1em 0}
table{width:100%;border-collapse:collapse;font:14px/1.36 Arial,sans-serif}
th,td{padding:7px 6px;border-bottom:1px solid #c6d1d6;text-align:right;vertical-align:top;overflow-wrap:anywhere}
th{background:#e5edf0;font-weight:bold;color:#183748}
td:first-child,th:first-child,.list td,.list th{text-align:left}
tbody tr:nth-child(even){background:#f5f8f8}tr:hover, tr:target{background:#fff0c8!important}
table.list{table-layout:fixed}small,.source{font-size:90%;color:#38505b}
nav{display:flex;flex-wrap:wrap;gap:14px}
img{max-width:100%;max-height:740px}
code,.wrap,li,p{overflow-wrap:anywhere}
input{font:inherit;width:100%;border:1px solid #849ca4;border-radius:4px;padding:.6em;margin-top:12px}
.fil{position:sticky;top:0;background:white;z-index:1;padding-bottom:8px}
@media print{body{padding:0;margin:0;font:10pt/1.3 Arial}table{font-size:9pt}
nav,.fil,header{display:none}h1{font-size:15pt}a{text-decoration:none;color:inherit}
tr,figure{break-inside:avoid}thead{display:table-header-group}td,th{padding:4px 3px}
table{break-before:auto}h1,h2{break-after:avoid}}
"""


def e(value):
    return escape(str(value), quote=True)


def a(path, label):
    return f'<a href="{e(path)}">{e(label)}</a>'


def page(path, title, body, *, wide=False, search=False, front=False):
    fil = ""
    if search:
        fil = """<div class="fil"><input type="search" aria-label="Suche" placeholder="Zeilen durchsuchen …" oninput="for (const row of document.querySelectorAll('tbody tr')) row.hidden=!row.textContent.toLowerCase().includes(this.value.toLowerCase())"></div>"""
    orientation = "landscape" if wide else "portrait"
    nav = "" if front else a("../index.html", "Übersicht") + " · "
    content = f"""<!doctype html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{e(title)}</title>
<style>@page{{size:A4 {orientation};margin:18mm}}{CSS}</style></head>
<body><header>{nav}RINGDOWN-SR　/　MASTERARBEIT　/　PRÜFAUSGABE</header><main><h1>{e(title)}</h1>{fil}{body}</main></body></html>"""
    path.write_text(content, encoding="utf-8")


def grid(headers, rows, *, kind="list"):
    return (
        '<table class="'
        + kind
        + '"><thead><tr>'
        + "".join("<th>" + e(h) + "</th>" for h in headers)
        + "</tr></thead><tbody>"
        + "".join(rows)
        + "</tbody></table>"
    )


def tr(values, anchor=""):
    key = f' id="{e(anchor)}"' if anchor else ""
    return f"<tr{key}>" + "".join(f"<td>{v}</td>" for v in values) + "</tr>"


def links(book, ref, prefix="../"):
    return a(prefix + ref, ref) if ref and (book.root / ref).is_file() else e(ref)


def table(book, t):
    key = t["key"]
    rows = book.tables[key]
    columns = list(dict.fromkeys(k for row in rows for k in row if k != "id"))
    labels = t["labels"]
    rendered = []
    for r in rows:
        cells = []
        for c in columns:
            m = book.metrics.get(f"{key}.{r['id']}.{c}")
            cells.append(e(m["display"]) if m else "–")
        rendered.append(tr([e(r["id"]), *cells], str(r["id"])))
    heads = [labels.get(c, c) for c in ["id", *columns]]
    title = t["title"]
    intro = (
        "Entwurf · Tabelle " + str(t["number"])
        if t["number"]
        else "Vorschlag für die Arbeit"
    )
    note = ""
    if key == "white_ordinary":
        note = (
            "<aside>Nachgerechnete Zuordnung. Die Spalten des Entwurfs sind verschoben. "
            + a("../digital/white_audit.csv", "Zellprüfung")
            + "</aside>"
            if "white_audit" in book.datasets
            else ""
        )
    if key.startswith("pilot_") and any(v is None for r in rows for v in r.values()):
        note = "<aside>Teilnachweis. Fehlende Originaldaten im Prüfbericht beachten.</aside>"
    body = (
        f"<p>{e(intro)} · {e(t['kind'])}　{e(t['unit'])}</p>"
        + note
        + grid(heads, rendered, kind="values")
    )
    body += f'<p>{e(t["rule"])}</p><p class="source">Quelle · {e(t["source"])}</p>'
    body += '<p class="source">Ein Strich bezeichnet fehlende oder nicht anwendbare Werte. Zeilen und Spalten bleiben beim Kopieren nach Word editierbar.</p>'
    body += (
        "<nav>"
        + a(f"../digital/{key}.csv", "CSV")
        + a(f"../digital/{key}.json", "JSON")
        + links(book, t["evidence"])
        + a("../pruefung/abgleich.html", "Prüfstatus")
        + "</nav>"
    )
    page(
        book.root / t["target"],
        title,
        body,
        wide=len(heads) > 6 or max(len(str(r["id"])) for r in rows) > 35,
    )


def metric_view(book):
    out = []
    for m in sorted(
        book.metrics.values(), key=lambda m: (min(m["page"] or [999]), m["key"])
    ):
        key = m["key"]
        target = ("../" + m["target"] + "#" + quote(m["row"])) if m["table"] else ""
        loc = ", ".join(str(i) for i in m["page"]) or "Vorschlag"
        heading = a(target, m["label"]) if target else e(m["label"])
        out.append(
            tr(
                [
                    f"{heading}<br><small>{e(key)}</small>",
                    f"<b>{e(m['display'])}</b> {e(m['unit'])}<br>{e(m['status'])}",
                    e(loc),
                    e(m["rule"])
                    + "<br><small>"
                    + e(m["source"])
                    + " "
                    + links(book, m["evidence"])
                    + "</small>",
                ],
                key,
            )
        )
    body = (
        "<p>Seiten ab Deckblatt. Zahlenwerte vor Rundung, Zeilenschlüssel und Belegzuordnung in "
        + a("../digital/metrics.json", "metrics.json")
        + ".</p>"
    )
    body += grid(
        ["Bedeutung und Kennung", "Darstellung", "PDF-Seite", "Berechnung und Beleg"],
        out,
    )
    page(
        book.root / "haupttext/textwerte.html",
        "Kennzahlen und Fundstellen",
        body,
        wide=True,
        search=True,
    )


def audit_view(book):
    rows = []
    for r in book.datasets["comparisons"]:
        m = book.metrics[r["key"]]
        rows.append(
            (
                r["comparison"] in ("gleich", "Rundung", "beide ohne Wert"),
                tr(
                    [
                        e(r["page"]) + " · " + e(r["location"]),
                        a("../haupttext/textwerte.html#" + quote(r["key"]), r["key"]),
                        e(r["printed"]),
                        e(m["display"]),
                        e(r["comparison"]) + " " + e(r["note"]),
                    ]
                ),
            )
        )
    report = "<p>Die bestätigten Zuordnungen beziehen sich auf die dokumentierte Fassung. Bildinhalte und noch ungeklärte Fundstellen bleiben getrennt.</p>"
    if hasattr(book, "review"):
        report = (
            a("start.html", "Eine Angabe selbst prüfen")
            + " · "
            + a("abweichungen.html", "Abweichungen und nächste Schritte")
            + report
        )
    report += (
        "<h2>Offene Nachweise</h2><ul>"
        + "".join(f"<li>{e(r['reason'])} {e(r['need'])}</li>" for r in book.issues)
        + "</ul>"
    )
    report += "<h2>Manuskript und Berechnung</h2>" + grid(
        ["PDF-Seite", "Kennung", "Manuskript", "Ergebnis", "Befund"],
        [x for _, x in sorted(rows, key=lambda t: t[0])],
    )
    page(
        book.root / "pruefung/abgleich.html",
        "Abgleich und Abweichungen",
        report,
        wide=True,
        search=True,
    )


def bind_cases(book, original, views):
    structure = {r["use_id"]: r for r in book.datasets["structure"]}
    if len(structure) != len(book.datasets["uses"]) or len(structure) != len(
        book.datasets["structure"]
    ):
        raise ValueError("Incomplete structure index")
    points = {p["points"]: p for p in book.datasets["point_index"]}
    proofs = {
        (r["case_id"], r["search_ms"]): r["family_posthoc"]
        for r in book.datasets["window_proofs"]
        if r["end_ms"] == r["search_ms"]
    }
    cases = []
    html = []
    for u in book.datasets["uses"]:
        key = u["use_id"]
        s = structure[key]
        if s["tree_sha256"] != u["tree_sha256"]:
            raise ValueError("Formula/structure mismatch " + key)
        if u["series"] in ("main", "matrix"):
            record = points[u["points"]]
            if (
                any(
                    record[k] != u[k]
                    for k in (
                        "formula",
                        "status",
                        "package_sha256",
                        "tree_sha256",
                        "sigma",
                    )
                )
                or digest(book.root / u["points"]) != record["csv_sha256"]
            ):
                raise ValueError("Formula/plot mismatch " + key)
        graphic = u["graphic"] or views[u["points"]]
        if (
            not (book.root / graphic).is_file()
            or not (book.root / u["points"]).is_file()
        ):
            raise ValueError("Missing linked evidence " + key)
        rank = (
            (proofs[u["case_id"], u["ms"]] if u["formula"] else "not_assessed")
            if u["series"] == "window"
            else s["posthoc_rank"]
        )
        cases.append(
            {
                "use_id": key,
                "package_id": u["package_id"],
                "formula": u["formula"],
                "reason": u["reason"],
                "family": s["original_family"],
                "domain": s["original_domain"],
                "rank": rank,
                "graphic": graphic,
                "points": u["points"],
                "original_gallery": original.get(u["package_id"]),
                "tree_sha256": u["tree_sha256"],
            }
        )
        html.append(
            tr(
                [
                    e(key),
                    e(u["formula"] or u["reason"]),
                    e(s["original_domain"]) + "<br>" + e(rank),
                    a("../" + graphic, "Fallgrafik")
                    + " · "
                    + a("../" + u["points"], "Punkte"),
                ],
                key,
            )
        )
    book.data(
        "case_index",
        cases,
        "Jede Verwendung mit unveränderter Auswahl, ursprünglichem Definitionsstatus für 25 ms, ergänzendem Rangnachweis, Grafik und Punkten. Weitere Bereiche in structure und window_proofs.",
    )
    page(
        book.root / "digital/faelle.html",
        "Fallindex aller Verwendungen",
        "<p>H1 in 10⁻²⁰ Strain, synthetische Signale dimensionslos. t in Sekunden. Zuordnungen, Kosten und Ausfälle in "
        + a("uses.csv", "uses.csv")
        + ".</p>"
        + grid(
            [
                "Verwendung",
                "Originalformel oder Grund",
                "Definitionsbereich bei 25 ms und Rangprüfung",
                "Darstellung",
            ],
            html,
        ),
        search=True,
        wide=True,
    )


def write(book, info):
    for t in book.metadata.values():
        table(book, t)
    metric_view(book)
    audit_view(book)
    front = (
        "<aside><b>Geprüfte Teilbereiche.</b> Offene Belege und Abweichungen verhindern eine Freigabe des gesamten Manuskripts. "
        + a("pruefung/abgleich.html", "Prüfbericht")
        + "</aside>"
    )
    if hasattr(book, "review"):
        front = (
            "<aside><h2>"
            + a("pruefung/start.html", "Eine Angabe selbst prüfen")
            + "</h2>"
            + e(book.review["revision"])
            + " · "
            + (
                "Fachliche Prüfung offen"
                if not book.review["complete"]
                else "Einzelprüfungen abgeschlossen"
            )
            + " · "
            + a("pruefung/abweichungen.html", "Abweichungen und nächste Schritte")
            + "</aside>"
        )
    front += (
        "<nav>"
        + a("haupttext/textwerte.html", "Textwerte und Zellen")
        + a("digital/faelle.html", "Fallindex")
        + a("digital/locations.csv", "PDF-Suchindex")
        + a("digital/catalog.csv", "Datenverzeichnis")
        + a("pruefung/status.json", "Prüfprotokoll")
        + "</nav>"
    )
    front += f"<p>Arbeitsfassung · {e(info.get('filename', 'keine'))}<br><small>{e(info.get('sha256', ''))}</small></p>"
    front += (
        "<h2>Vom Textwert zu den Blöcken</h2><p>"
        + a(
            "haupttext/textwerte.html#window.example.count",
            book.metrics["window.example.count"]["display"],
        )
        + " bei 200 Hz unter AR(1) · "
        + a("digital/window_example.csv", "alle Einzelwerte und Differenzen")
        + " · "
        + a("haupttext/window_delta.html", "Fenstervergleich")
        + "</p>"
    )
    for folder, label in (
        ("haupttext", "Haupttext · editierbare Tabellen"),
        ("anhang", "Schriftlicher Anhang · ergänzende Tabellen"),
    ):
        front += "<h2>" + label + "</h2><ol>"
        for t in sorted(
            book.metadata.values(), key=lambda t: (t["number"] or 99, t["key"])
        ):
            if not t["target"].startswith(folder):
                continue
            prefix = "Tab. " + str(t["number"]) if t["number"] else "Vorschlag"
            front += (
                "<li>"
                + a(t["target"], prefix + " · " + t["title"])
                + " · "
                + a("digital/" + t["key"] + ".csv", "CSV")
                + "</li>"
            )
        front += "</ol>"
    front += "<h2>Abbildungen</h2>"
    gallery = []
    for f in sorted(book.figures.values(), key=lambda f: (f["number"] or 99, f["key"])):
        title = (
            ("Abb. " + str(f["number"]) if f["number"] else "Vorschlag")
            + " · "
            + f["title"]
        )
        links_ = "　".join(
            [
                a(f["target"], "Vektor-PDF"),
                a(f["target"][:-3] + "png", "PNG"),
                a(f["evidence"], "Plotdaten"),
            ]
        )
        gallery.append(
            f'<section><h3>{e(title)}</h3><nav>{links_}</nav><p>{e(f["rule"])}</p><p class="source">Quelle · {e(f["source"])}</p></section>'
        )
    front += "".join(gallery)
    front += "<h2>Digitales Begleitmaterial · optional</h2><p>CSV in UTF-8 mit Dezimalpunkt. Leere numerische Felder sind keine Nullen. JSON bewahrt Typ und Genauigkeit. Nachweise der Zweitkopien stehen aus. Das zulässige IU-Abgabeformat ist offen.</p>"
    front += grid(
        ["Datensatz", "Inhalt", "Zeilen"],
        (
            tr(
                [
                    a(f"digital/{k}.csv", k) + " · " + a(f"digital/{k}.json", "JSON"),
                    e(v),
                    str(len(book.datasets[k])),
                ]
            )
            for k, v in sorted(book.catalog.items())
        ),
    )
    page(book.root / "index.html", "Ringdown-Rekonstruktion", front, front=True)
    datafiles(
        book.root / "digital",
        "catalog",
        [
            {
                "key": k,
                "description": book.catalog[k],
                "rows": len(v),
                "columns": list(dict.fromkeys(c for row in v for c in row)),
            }
            for k, v in sorted(book.datasets.items())
        ],
    )
    dump(
        book.root / "digital" / "manifest.json",
        {"figures": book.figures, "tables": book.metadata},
    )
