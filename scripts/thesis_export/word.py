"""Enumerate visible manuscript candidates before consulting any experimental data."""

import hashlib
import re
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from .book import digest

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
M = "{http://schemas.openxmlformats.org/officeDocument/2006/math}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
PARA = "{http://schemas.microsoft.com/office/word/2010/wordml}paraId"
SUPER = str.maketrans("0123456789−-+()", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁻⁺⁽⁾")
CAPTION = re.compile(
    r"^(Tab(?:elle)?|Abb(?:ildung)?|Table|Figure|Fig)\.?\s*(\d+)\s*[:.\-–]?\s*(.*)",
    re.IGNORECASE,
)


def _prop(node, path, default=""):
    child = node.find(path)
    return default if child is None else child.get(W + "val", default)


def _text(node):
    """Linear reading aid. Preserve visible scripts and separate OMML operands."""
    if node is None:
        return ""
    tag = node.tag
    if tag in (W + "t", M + "t"):
        return node.text or ""
    if tag in (W + "br", W + "cr", W + "tab"):
        return " "
    if tag == W + "noBreakHyphen":
        return "‑"
    if tag == M + "f":
        return (
            "("
            + _text(node.find(M + "num"))
            + ")/("
            + _text(node.find(M + "den"))
            + ")"
        )
    text = "".join(_text(child) for child in node)
    if tag == W + "r" and _prop(node, W + "rPr/" + W + "vertAlign") == "superscript":
        return text.translate(SUPER)
    if tag == M + "sup":
        return (
            text.translate(SUPER)
            if re.fullmatch(r"[+−\d-]+", text)
            else "^(" + text + ")"
        )
    if tag == M + "rad":
        return "√(" + text + ")"
    if tag in (W + "p", W + "txbxContent"):
        return " " + text + " "
    return text


def _plain(node):
    return " ".join(_text(node).split())


def _cells(table, table_id, caption):
    match = CAPTION.match(caption)
    number = int(match[2]) if match else None
    rows, records = [], []
    header_rows = 1
    for i, row in enumerate(table.findall(W + "tr"), 1):
        offset = int(_prop(row, W + "trPr/" + W + "gridBefore", "0"))
        if not 0 <= offset <= 1024:
            raise ValueError("Ungültige Spaltenposition")
        values = [""] * offset
        if row.find(W + "trPr/" + W + "tblHeader") is not None and i == header_rows + 1:
            header_rows = i
        for cell in row.findall(W + "tc"):
            col = len(values) + 1
            span = int(_prop(cell, W + "tcPr/" + W + "gridSpan", "1"))
            if not 0 < span <= 1024:
                raise ValueError("Ungültige Spaltenbreite")
            merge = cell.find(W + "tcPr/" + W + "vMerge")
            state = merge.get(W + "val", "continue") if merge is not None else ""
            value = _plain(cell)
            if state == "continue" and rows and len(rows[-1]) >= col:
                if i == 2:
                    header_rows = i
                value = rows[-1][col - 1]
            values.extend([value] * span)
            records.append(
                {
                    "row": i,
                    "col": col,
                    "span": span,
                    "vmerge": state,
                    "text": value,
                    "printed": value,
                    "paragraph": _anchor(cell),
                }
            )
        rows.append(values)
    for record in records:
        i, j = record["row"], record["col"]
        values = rows[i - 1]
        headings = [r[j - 1] for r in rows[:header_rows] if len(r) >= j and r[j - 1]]
        yield dict(
            record,
            table=number,
            caption=caption,
            table_id=table_id,
            headers=" | ".join(dict.fromkeys(headings)),
            stub=values[0],
            row_values=values,
            header_rows=header_rows,
            kind="header" if i <= header_rows else "cell",
        )


def _anchor(node):
    paragraph = next(node.iter(W + "p"), node)
    return paragraph.get(PARA, "")


# These are locators, not assignments to empirical quantities.
TOKEN = re.compile(
    r"(?P<reference>\b(?:Tab(?:elle)?|Abb(?:ildung)?|Abschnitt|Kapitel|Anhang|Gleichung)\.?\s*(?:\d+(?:\.\d+)*|[A-Z]\b))"
    r"|(?P<number>[+−-]?(?:10[⁺⁻]?[⁰¹²³⁴⁵⁶⁷⁸⁹]+|\d{1,3}(?: \d{3})+(?!\d)|\d+)(?:[.,]\d+)*(?:\s*[*·×]\s*10(?:\^?[+−-]?\d+|[⁺⁻]?[⁰¹²³⁴⁵⁶⁷⁸⁹]+)|[Ee][+−-]?\d+)?(?:\s*(?:/|von)\s*\d+(?!\d|[.,]\d|\s*%))?\s*%?)"
    r"|(?P<word>\b(?:null|ein(?:s|e|em|en|er|es)?|zwei|drei|vier|fünf|sechs|sieben|acht|neun|zehn|elf|zwölf|[a-züß]+(?:zehn|zig|ßig|hundert|tausend))\b)"
    r"|(?P<claim>\b(?:alle[nrs]?|kein(?:e|en|em|er|es)?|häufiger|größt\w*|kleinst\w*|nur|beide[nrs]?|stets|niemals|jeder|jeweils|höchste\w*|weniger|mehr|höher|ausschließlich|sämtlich\w*|none|both|only|all|largest|smallest)\b)",
    re.IGNORECASE,
)


def _events(text, kind="text"):
    tokens = list(TOKEN.finditer(text))
    if kind in ("heading", "reference") or not tokens:
        yield {
            "kind": kind,
            "text": text,
            "printed": text,
            "start": 0,
            "end": len(text),
            "token": "context",
        }
        return
    for m in tokens:
        token = m[0].strip()
        n = m.start()
        unit = re.match(
            r"\s*(kHz|Hz|ms|µs|ns|s⁻¹|s|h|min|Prozentpunkte?n?|Prozent|Strain|dB)(?=\b|\d)",
            text[n + len(token) :],
            re.IGNORECASE,
        )
        yield {
            "kind": ("reference" if m.lastgroup == "reference" else kind),
            "text": text,
            "printed": token,
            "start": n,
            "end": n + len(token),
            "token": m.lastgroup,
            "unit": unit[1] if unit else "",
        }


def _scrub(node):
    """Select one compatibility branch and suppress deleted/hidden Word runs."""
    for child in list(node):
        if child.tag.endswith("}AlternateContent"):
            for alternative in list(child)[1:]:
                child.remove(alternative)
        if child.tag in (W + "del", W + "moveFrom") or (
            child.tag == W + "r"
            and any(
                n.get(W + "val", "1") not in {"0", "false", "off"}
                for n in child.findall(W + "rPr/" + W + "vanish")
            )
        ):
            node.remove(child)
        else:
            _scrub(child)


def _field_results(tree, warnings):
    """Suppress field instructions even in math runs carrying normal text."""
    fields = []
    for e in tree.iter():
        if e.tag == W + "fldChar":
            state = e.get(W + "fldCharType")
            if state == "begin":
                fields.append(False)
            elif fields and state == "end":
                fields.pop()
            elif fields and state == "separate":
                fields[-1] = True
        elif e.tag in (W + "t", M + "t") and False in fields:
            e.text = ""
    if fields:
        warnings.append("Nicht abgeschlossene Word-Felder. Sichtbare Werte prüfen.")


def _blocks(node):
    for child in node:
        if child.tag in {W + "p", W + "tbl"}:
            yield child
        elif child.tag != W + "sectPr":
            yield from _blocks(child)


def _assets(archive, part, drawing, root):
    """Use only typed, internally referenced raster previews. Never embed raw SVG."""
    data = {}
    relpath = "word/_rels/" + Path(part).name + ".rels"
    if relpath not in archive.namelist():
        return data
    refs = {
        r.get("Id"): r.get("Target", "")
        for r in ET.fromstring(archive.read(relpath))
        if r.get("TargetMode") != "External"
    }
    for node in drawing.iter():
        key = node.get(R + "embed") or node.get(R + "id")
        path = refs.get(key, "")
        if not re.fullmatch(r"(?:/word/)?media/[^/\\]+", path):
            continue
        file = path.lstrip("/") if path.startswith("/") else "word/" + path
        if file not in archive.namelist():
            continue
        blob = archive.read(file)
        sha = hashlib.sha256(blob).hexdigest()
        if path.lower().endswith(".svg"):
            data["vector_sha256"] = sha
            continue
        ext = (
            "png"
            if blob.startswith(b"\x89PNG\r\n\x1a\n")
            else "jpg"
            if blob.startswith(b"\xff\xd8\xff")
            else None
        )
        if ext:
            relative = f"pruefung/bilder/{sha}.{ext}"
            target = root / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(blob)
            data.update(image_sha256=sha, image=relative)
    return data


def _title(text, prefix):
    match = CAPTION.match(text)
    if match and match[1].casefold().startswith(prefix):
        return int(match[2])
    return None


def _heading(node, style):
    m = re.fullmatch(r"(?:Heading|Überschrift)\s*(\d)", style, re.IGNORECASE)
    level = _prop(node, W + "pPr/" + W + "outlineLvl")
    return (
        int(m[1]) if m else int(level) + 1 if level.isdigit() and int(level) < 9 else 0
    )


def _read_word(archive, root, sections, warnings):
    """Read body and secondary story parts in their own local contexts."""
    part_names = ["word/document.xml"] + sorted(
        p
        for p in archive.namelist()
        if re.fullmatch(r"word/(?:footnotes|endnotes|header\d*|footer\d*)\.xml", p)
    )
    listed = {"tab": [], "abb": []}
    seen = {"tab": [], "abb": []}
    for path in part_names:
        tree = ET.fromstring(archive.read(path))
        _scrub(tree)
        _field_results(tree, warnings)
        section = "Vorspann" if path == "word/document.xml" else Path(path).stem
        numbering = [0] * 10
        if any(t.tag in (W + "altChunk", W + "object", W + "sym") for t in tree.iter()):
            warnings.append(
                f"{path} enthält externen Inhalt, Objekte oder Symbolzeichen. Sichtprüfung erforderlich."
            )
        nodes = list(_blocks(tree))
        words = [_plain(e) for e in nodes]
        for j, (node, text) in enumerate(zip(nodes, words, strict=True)):
            prev = words[j - 1] if j else ""
            nxt = words[j + 1] if j + 1 < len(words) else ""
            style = _prop(node, W + "pPr/" + W + "pStyle")
            level = _heading(node, style)
            if level or text.casefold() in {"inhaltsverzeichnis", "table of contents"}:
                section = text or "(Leere Überschrift)"
                if (
                    level
                    and _prop(node, W + "pPr/" + W + "numPr/" + W + "numId") != "0"
                    and not re.match(r"^\d", text)
                ):
                    numbering[level] += 1
                    numbering[level + 1 :] = [0] * (len(numbering) - level - 1)
                    if all(numbering[1 : level + 1]):
                        section = (
                            ".".join(map(str, numbering[1 : level + 1])) + " " + section
                        )
                if section in sections:
                    section += f" [{j + 1}]"
            if (
                not text
                and not level
                and node.tag == W + "p"
                and not any(
                    t.tag in (W + "drawing", W + "pict", M + "oMath")
                    for t in node.iter()
                )
            ):
                continue
            if section not in sections:
                sections.append(section)
            base = {
                "section": section,
                "part": path,
                "position": j + 1,
                "paragraph": _anchor(node),
                "style": style,
            }
            if node.tag == W + "tbl":
                caption = next(
                    (x for x in (prev, nxt) if _title(x, "tab") is not None), ""
                )
                number = _title(caption, "tab")
                if not number:
                    warnings.append(
                        f"{path} · Tabelle bei Absatz {j + 1} hat keine eindeutige Überschrift."
                    )
                else:
                    seen["tab"].append(number)
                if len(list(node.iter(W + "tbl"))) > 1:
                    warnings.append(
                        f"{path} · verschachtelte Tabelle bei Absatz {j + 1}. Gliederung manuell prüfen."
                    )
                table_id = f"{Path(path).stem}-{j + 1}"
                cells = list(_cells(node, table_id, caption))
                if not cells:
                    warnings.append(
                        f"{path} · Tabelle bei Absatz {j + 1} enthält keine lesbaren Zellen."
                    )
                for cell in cells:
                    yield {**base, **cell}
            elif text or level:
                editorial = style.startswith(("TOC", "TableofFigures", "Bibliography"))
                if style.startswith("TableofFigures"):
                    for prefix, captions in listed.items():
                        if n := _title(text, prefix):
                            captions.append(n)
                kind = (
                    "heading"
                    if level
                    else "reference"
                    if editorial
                    else "note"
                    if path != "word/document.xml" or style == "Caption"
                    else "text"
                )
                for event in _events(text, kind):
                    yield {**base, **event}
            for formula in node.iter(M + "oMath"):
                value = _plain(formula)
                if not value:
                    warnings.append(
                        f"{path} · leere oder nicht lesbare Formel bei Absatz {j + 1}."
                    )
                yield dict(
                    base,
                    kind="formula",
                    text=text,
                    printed=value,
                    xml_sha256=hashlib.sha256(ET.tostring(formula)).hexdigest(),
                )
            for drawing in (
                x for x in node.iter() if x.tag in (W + "drawing", W + "pict")
            ):
                caption = next(
                    (
                        x
                        for x in (text, prev, nxt)
                        if _title(x, "abb") or _title(x, "fig")
                    ),
                    "",
                )
                caption = caption.split(" Quelle:")[0]
                number = _title(caption, "abb") or _title(caption, "fig")
                if number:
                    seen["abb"].append(number)
                info = _assets(archive, path, drawing, root)
                if not info.get("image"):
                    warnings.append(
                        f"{path} · Bild bei Absatz {j + 1} ohne lesbare Rastervorschau."
                    )
                yield dict(
                    base,
                    kind="figure" if number else "illustration",
                    figure=number,
                    caption=caption,
                    text=caption or text,
                    printed=caption or "Bild ohne Nummer",
                    **info,
                )
    for prefix, label in (("tab", "Tabellen"), ("abb", "Abbildungen")):
        if listed[prefix] and listed[prefix] != seen[prefix]:
            warnings.append(
                f"{label} im Verzeichnis {listed[prefix]} gegenüber {seen[prefix]} im Inhalt. Felder in Word aktualisieren und Export wiederholen."
            )
        if len(set(seen[prefix])) != len(seen[prefix]):
            warnings.append(
                f"{label} mit mehrfach verwendeten Nummern. Beschriftung prüfen."
            )


def inventory(docx: Path | None, pdf: Path | None, root: Path):
    from .word_pdf import compare_pages, extract_pages, pdf_only, snapshots

    sources = {
        fmt: {"filename": p.name, "sha256": digest(p)}
        for fmt, p in (("docx", docx), ("pdf", pdf))
        if p
    }
    sections, warnings, items = [], [], []
    if docx:
        with ZipFile(docx) as archive:
            items = list(_read_word(archive, root, sections, warnings))
    pages = extract_pages(pdf, warnings) if pdf else {}
    if pdf:
        sources["pdf"].update(
            pages=len(pages),
            readable_pages=sum(bool(t.strip()) for t in pages.values()),
        )
    for fmt, p in (("docx", docx), ("pdf", pdf)):
        if p and digest(p) != sources[fmt]["sha256"]:
            raise ValueError("Dokument während des Lesens geändert")
    status = "single" if sources else "missing"
    if docx and pdf:
        status = compare_pages(items, pages, pdf, root, warnings)
    elif pdf:
        items = list(pdf_only(pages, sections, _events))
        warnings.append(
            "PDF ohne DOCX. Die Textzeilen enthalten auch Kopf- und Fußzeilen. Tabellenstruktur, Formeln und Bildaussagen manuell prüfen."
        )
        snapshots(items, pdf, root, warnings)
    elif docx:
        warnings.append(
            "DOCX ohne PDF. Die tatsächliche Seitendarstellung, Feldwerte und Bilder manuell prüfen."
        )
    counts = Counter()
    for item in items:
        item.setdefault("page", None)
        item.setdefault("pdf_state", "missing")
        identity = (
            item.get("part"),
            item["kind"],
            item.get("paragraph") or item["text"],
            item.get("row"),
            item.get("col"),
            item.get("start"),
        )
        uid = hashlib.sha256(repr(identity).encode()).hexdigest()[:20]
        counts[uid] += 1
        item["id"] = f"{item['kind']}-{uid}-{counts[uid]}"
    if (
        docx
        and any(re.search(r"anhangsverzeichnis", s, re.IGNORECASE) for s in sections)
        and not any(
            re.search(r"\b(?:anhang|appendix)\b", s, re.IGNORECASE) for s in sections
        )
    ):
        warnings.append(
            "Anhangsverzeichnis erkannt, aber kein eigener Anhangsabschnitt. Verweise und beigefügte Anlagen kontrollieren."
        )
    return {
        "sources": sources,
        "sections": sections,
        "warnings": warnings,
        "items": items,
        "match": status,
    }
