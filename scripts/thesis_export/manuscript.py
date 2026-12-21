"""Revision-bound mappings and a separate, deliberately conservative PDF discovery pass."""

import re
import subprocess
from collections import Counter, defaultdict
from decimal import Decimal

from . import pilot
from .book import digest
from .inputs import MANUSCRIPT

SUP = str.maketrans("⁻⁰¹²³⁴⁵⁶⁷⁸⁹", "-0123456789")
NUM = r"[+−-]?\d+(?:,\d+)?(?:\s*[×·*]\s*10[⁻⁰¹²³⁴⁵⁶⁷⁸⁹−0-9-]+)?"
TOKENS = re.compile(
    NUM
    + r"(?:\s*(?:/|von)\s*\d+)?%?|\b(?:zwei|drei|vier|fünf|sechs|sieben|acht|neun|zehn|elf|zwölf|dreizehn|vierzehn|fünfzehn|sechzehn|siebzehn|achtzehn|neunzehn|zwanzig|dreißig|beide)\b",
    re.IGNORECASE,
)


def read_pdf(book, path):
    if path is None:
        book.issue(
            "pdf",
            "Keine Arbeitsfassung bereitgestellt.",
            need="Word-Export als PDF und Fundstellenprüfung.",
        )
        return {}, {}
    sha = digest(path)
    try:
        text = subprocess.run(
            ["pdftotext", "-layout", "-enc", "UTF-8", str(path.resolve()), "-"],
            capture_output=True,
            check=True,
            timeout=120,
        ).stdout.decode()
    except (OSError, subprocess.SubprocessError) as error:
        book.issue(
            "pdf_read",
            "PDF-Textprüfung nicht möglich.",
            need="Poppler installieren und PDF prüfen. " + type(error).__name__,
        )
        text = ""
    pages = {i: s for i, s in enumerate(text.split("\f"), 1) if s.strip()}
    matched = sha == MANUSCRIPT and len(pages) == 68
    if matched:
        book.pdf_pages = pages
    else:
        book.issue(
            "revision",
            "Unbekannte oder nicht vollständig lesbare Fassung. Fundstellen, Tabellennummern und Sollwerte der alten Fassung werden nicht übertragen.",
            need="PDF prüfen und Zuordnungen revisionsbezogen ergänzen.",
        )
    return pages, {
        "filename": path.name,
        "sha256": sha,
        "recognized": matched,
        "readable_pages": len(pages),
        "format": "Word 365 → PDF" if matched else "PDF",
    }


def equivalent(value, printed):
    """Compare at the reported precision, without applying tolerances to the source."""

    def clean(s):
        return "".join(
            str(s)
            .translate(SUP)
            .replace("−", "-")
            .replace("–", "-")
            .replace("von", "/")
            .replace("%", "")
            .split()
        ).lstrip("+")

    literal = clean(printed)
    if value is None:
        return "fehlender Beleg"
    if isinstance(value, str):
        return "gleich" if clean(value) == literal else "abweichend"
    m = re.fullmatch(r"([+-]?\d+(?:,\d+)?)(?:[×·*]10(-?\d+))?", literal)
    if not m:
        return "manuell"
    stated = Decimal(m[1].replace(",", ".")).scaleb(int(m[2] or 0))
    if stated == Decimal(str(value)):
        return "gleich"
    if isinstance(value, int) or (stated == 0 and value != 0):
        return "abweichend"
    # Python's presentation rounding is nearest-even on the actual binary float.
    places = -stated.as_tuple().exponent
    rendered = Decimal(str(round(float(value), places)))
    return "Rundung" if rendered == stated else "abweichend"


def availability_cells(book):
    if not book.pdf_pages:
        return
    table = book.pdf_pages[33].split("Tab. 5:")[-1]
    matches = [
        line.split()[-7:]
        for line in table.splitlines()
        if re.search(r"\d+/\d+\s*$", line)
    ]
    rows = book.tables["availability"]
    if len(matches) != len(rows):
        book.issue("t05", "Verfügbarkeitszeilen nicht eindeutig.", page=33)
        return
    for row, text in zip(rows, matches, strict=True):
        for col, token in zip(list(row)[1:], text, strict=True):
            book.cell(f"availability.{row['id']}.{col}", token, 33)


def _pilot_text(book):
    """Bind the normalized prose targets on pages 31–32 to their original roles."""
    if not book.pdf_pages:
        return
    for key, printed in {
        "local_iterations": "200",
        "local_profiles": "4",
        "local_seeds": "5",
        "confirm_grid": "128",
        "confirm_diag": "889",
        "confirm_rms": "0,001",
        "confirm_max": "0,01",
        "confirm_iters": "4 000",
        "confirm_min": "8",
        "pilot_n": "128",
        "pilot_ar1": "6",
        "pilot_train": "64",
        "preflight_cases": "2",
        "preflight_iterations": "10",
    }.items():
        book.metrics["setup." + key]["expected"] = printed

    def bind(key, printed, archive, page, label):
        # Some optional readers omit an entire table if there is no archive.
        if key not in book.metrics:
            if archive in book.pilot_archives:
                raise ValueError(f"Missing pilot metric for supplied archive: {key}")
            book.metric(
                key,
                None,
                label=label,
                page=page,
                source=archive,
                rule="Prüfung der Textangabe erfordert das Originalarchiv.",
            )
        book.metrics[key]["expected"] = printed

    for arm in ("local_100_2", "local_300_2", "local_100_5", "local_300_5"):
        bind(f"pilot_local.{arm}.planned", "5", pilot.LOCAL, 31, arm + " · Startwerte")
        bind(
            f"pilot_local.{arm}.supported",
            "1",
            pilot.LOCAL,
            31,
            arm + " · auch Struktur und Parameter",
        )
    for arm, count in (("local_100_2", "1"), ("local_300_5", "3")):
        bind(
            f"pilot_local.{arm}.curve", count, pilot.LOCAL, 31, arm + " · Kurvenerfolge"
        )
    # First confirmation: the joint count belongs to R, not I or the curve alone.
    book.metrics["pilot_restart.variant_high.planned"]["expected"] = "10"
    book.metrics["pilot_restart.variant_high.restart"]["expected"] = "4"
    # Table 4 and its following prose share the same joint count.
    book.metrics["pilot_confirmation.confirm_high.restart"]["expected"] = "9"
    bind(
        "pilot_confirmation.confirm_high.curve",
        "10",
        pilot.CONFIRM,
        31,
        "Zweite Bestätigung · confirm_high · Kurvenerfolge im Viererpaket",
    )
    for metric, printed, label in (
        ("training", "1,40 %", "AR(1) · Block 5 · K · Messpunkte"),
        ("irregular", "9,00 %", "AR(1) · Block 5 · K · unregelmäßiges Raster"),
        ("fits", "36", "Erfolgreiche klassische Fits"),
    ):
        bind("pilot_noise." + metric, printed, pilot.NOISE, 32, label)
    bind(
        "pilot_duration.matrix",
        "20",
        pilot.FOLLOW,
        32,
        "Folgestudie · genauere Matrixschätzungen",
    )
    bind(
        "pilot_duration.curve",
        "8",
        pilot.FOLLOW,
        32,
        "Folgestudie · kleinere Kurvenfehler",
    )
    interval = None
    if "pilot_duration_blocks" in book.datasets:
        lower, upper = (
            book.metrics["pilot_duration." + k]["value"] for k in ("lower", "upper")
        )
        if lower is not None and upper is not None:
            interval = "ja" if lower <= 0 <= upper else "nein"
    book.metric(
        "pilot_duration.includes_zero",
        interval,
        expected="ja",
        page=32,
        label="Folgestudie · enthält das Intervall der mittleren Fehlerdifferenz null?",
        source=pilot.FOLLOW,
        rule="AR(1), 4096 s minus 64 s. Prüfen, ob pilot_duration.lower ≤ 0 ≤ pilot_duration.upper.",
        evidence=book.metrics["pilot_duration.curve"]["evidence"],
    )


def add_examples(book):
    _pilot_text(book)
    rows = [
        r
        for r in book.datasets["window_blocks"]
        if r["group"] == "200.AR1" and r["grid"] == "main"
    ]
    m = book.metrics["window_delta.200.AR1.negative"]
    available = [r for r in rows if r["delta"] is not None]
    if m["value"] != sum(r["delta"] < 0 for r in available):
        raise ValueError("Wrong block count")
    book.data(
        "window_example",
        rows,
        "Tab. 19 · alle geplanten 200-Hz-Blöcke unter AR(1) auf dem gemeinsamen Hauptraster, beide Eingaben und Δ.",
    )
    book.metric(
        "window.example.count",
        f"{m['value']} von {len(available)}",
        label="K · 200 Hz · AR(1) · kleinerer L₂₅ bei 50 ms",
        source=m["source"],
        rule=m["rule"],
        page=59,
        evidence="digital/window_example.csv",
        expected="23 von 30",
    )
    for col, expected in [("worker_h", "253,04"), ("cpu_h", "251,94")]:
        book.metrics["effort.matrix." + col].update(expected=expected, page=[34])
    for key in ("O", "E64", "E512", "E4096", "K"):
        book.metrics[f"effort.matrix · {key} · 25 ms.worker_h"]["page"] = [34]
    for ms in (25, 50):
        for col in ("starts", "worker_h", "cpu_h", "callbacks"):
            book.metrics[f"effort.window · K · {ms} ms.{col}"]["page"] = [64]
    for row, page, wall, cpu in [
        ("matrix · Ausfälle", 34, "2,59", "2,57"),
        ("250 Hz · σ = 0,05", 34, "52,75", "52,51"),
        ("250 Hz · σ = 0,05 · Ausfälle", 35, "0,79", "0,79"),
    ]:
        for col, expected in [("worker_h", wall), ("cpu_h", cpu)]:
            v = book.metrics[f"effort.{row}.{col}"]
            v["expected"] = expected
            v["page"] = [page]


def compare(book):
    availability_cells(book)
    rows = []

    def record(key, page, printed, where, note=""):
        m = book.metrics[key]
        eq = equivalent(m["value"], printed)
        if note and m["table"] == "white_ordinary":
            eq = "abweichend"
        if m["value"] is None and str(printed).strip() in ("–", "—", "-", ""):
            eq = "beide ohne Wert"
        item = {
            "key": key,
            "page": page,
            "location": where,
            "printed": printed,
            "value": m["value"],
            "display": m["display"],
            "comparison": eq,
            "source": m["source"],
            "target": m["target"],
            "evidence": m["evidence"],
            "note": note,
        }
        rows.append(item)

    if book.pdf_pages:
        for c in book.cells:
            record(c["key"], c["page"], c["printed"], "Tabelle", c["note"])
        for m in book.metrics.values():
            if m["expected"] not in (None, ""):
                record(m["key"], m["page"], m["expected"], "Textbezug")
    else:
        for m in book.metrics.values():
            m.update(page=[], expected="")
        for item in [*book.figures.values(), *book.metadata.values()]:
            item.update(page=[], number=None)
        for issue in book.issues:
            issue["page"] = []
    problems = [
        r
        for r in rows
        if r["comparison"] not in ("gleich", "Rundung", "beide ohne Wert") or r["note"]
    ]
    if problems:
        book.issue(
            "comparison",
            "Abweichungen oder ausstehende Einzelbelege in den gebundenen Fundstellen.",
            need="digital/differences.csv prüfen und fachlich auflösen.",
        )
    book.data(
        "comparisons",
        rows,
        "Zell- und Textabgleich zur erkannten PDF-Fassung, mit lokalisierten Sollwerten und ungerundeten Ergebnissen. Seiten physisch ab eins.",
    )
    book.data(
        "differences",
        problems,
        "Abweichungen, offene Belege und mögliche Ursachen. Reine Darstellungsrundungen separat in comparisons.",
    )
    return Counter(r["comparison"] for r in rows)


def locate(book, pages):
    """Textual hits are navigation aids, not an assertion of semantic identity."""
    candidates = defaultdict(list)
    for m in book.metrics.values():
        for p in m["page"]:
            for form in {str(m["expected"]), m["display"]}:
                if form:
                    candidates[
                        p, form.replace("−", "-").lstrip("+").rstrip("%")
                    ].append(m["key"])
    occurrences = []
    captions = []
    for p, s in pages.items():
        for line_num, line in enumerate(s.splitlines(), 1):
            if not line.strip():
                continue
            hit = re.match(r"^\s*(Tab\.|Abb\.)\s*(\d+)\s*:", line)
            if hit:
                group = book.metadata if hit[1] == "Tab." else book.figures
                targets = [k for k, m in group.items() if m["number"] == int(hit[2])]
                captions.append(
                    {
                        "page": p,
                        "line": line_num,
                        "kind": hit[1],
                        "number": int(hit[2]),
                        "target": targets,
                        "status": "Beschriftung und Inhalt visuell prüfen",
                    }
                )
            for match in TOKENS.finditer(line):
                token = match.group()
                related = sorted(
                    set(
                        candidates.get(
                            (p, token.replace("−", "-").lstrip("+").rstrip("%")), ()
                        )
                    )
                )
                kind = "ungeklärt"
                if book.pdf_pages and (p <= 6 or p >= 65 or line.strip() == str(p - 6)):
                    kind = "Redaktion oder Verzeichnis"
                elif re.search(r"\b(?:19|20)\d{2}[a-z]?, S\.|et al\.,|doi\.org", line):
                    kind = "Literaturhinweis"
                elif related:
                    kinds = {book.metrics[k]["kind"] for k in related}
                    kind = next(iter(kinds)) if len(kinds) == 1 else "mehrdeutig"
                occurrences.append(
                    {
                        "location": f"p{p}.l{line_num}.c{match.start() + 1}",
                        "page": p,
                        "line": line_num,
                        "column": match.start() + 1,
                        "token": token,
                        "kind": kind,
                        "candidates": related,
                        "status": "Zuordnung prüfen" if related else "manuell prüfen",
                    }
                )
    book.data(
        "locations",
        occurrences,
        "Suchindex aller erkannten Ziffernfolgen und ausgewählter Zahlwörter nach physischer PDF-Seite, Zeile und Spalte in pdftotext -layout. Kandidaten sind reine Texthilfen, kein Beleg.",
    )
    book.data(
        "captions",
        captions,
        "Erkannte Tabellen- und Abbildungsbeschriftungen. Positionen und Reihenfolge können sich im Schreibprozess ändern.",
    )
    book.issue(
        "manual_pdf",
        "Nur zugeordnete Felder geprüft. Extrahierte Zahlen, Literatur, Bildinhalte, Formelsatz, Zahlwörter und wiederholte Textstellen erfordern eine redaktionelle Sichtprüfung. Diskussion und Anhang im Entwurf offen.",
        need="Fundstellen und Abbildungsrechte am abgeschlossenen Manuskript abzeichnen.",
    )
