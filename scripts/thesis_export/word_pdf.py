"""Conservative correspondence checks against the visible PDF representation."""

import re
import subprocess
import unicodedata
from collections import defaultdict


def extract_pages(pdf, warnings):
    try:
        text = subprocess.check_output(
            ["pdftotext", "-layout", "-enc", "UTF-8", str(pdf.resolve()), "-"],
            timeout=120,
        ).decode()
    except (OSError, subprocess.SubprocessError, UnicodeError) as error:
        warnings.append(
            f"PDF-Texte nicht lesbar ({type(error).__name__}). Poppler und Seitenansicht prüfen."
        )
        return {}
    pages = text.split("\f")
    if pages and not pages[-1].strip():
        pages.pop()
    empty = [i for i, p in enumerate(pages, 1) if not p.strip()]
    if empty:
        warnings.append(f"PDF ohne lesbaren Text auf den Seiten {empty}.")
    return dict(enumerate(pages, 1))


def pdf_only(pages, sections, events):
    for number, page in pages.items():
        name = f"PDF-Seite {number}"
        sections.append(name)
        for i, line in enumerate(page.splitlines(), 1):
            if line.strip():
                caption = re.match(
                    r"^\s*(Abb(?:ildung)?|Fig(?:ure)?|Tab(?:le|elle)?)\.?\s*(\d+)\s*:",
                    line,
                    re.IGNORECASE,
                )
                if caption and not re.search(r"\.{2,}\s*\d+\s*$", line):
                    is_table = caption[1].casefold().startswith("tab")
                    yield {
                        "part": "pdf",
                        "section": name,
                        "page": number,
                        "position": i,
                        "pdf_state": "pdf-only",
                        "pdf_text": line.strip(),
                        "kind": "heading" if is_table else "figure",
                        "text": line.strip(),
                        "printed": line.strip(),
                        "caption": line.strip(),
                        ("table" if is_table else "figure"): int(caption[2]),
                    }
                for event in events(line.strip()):
                    yield {
                        **event,
                        "part": "pdf",
                        "section": name,
                        "page": number,
                        "position": i,
                        "pdf_state": "pdf-only",
                        "pdf_text": line.strip(),
                    }


def _compact(text):
    """Match glyph variants and spacing without erasing numeric signs or separators."""
    text = unicodedata.normalize("NFKC", text).translate(str.maketrans("−‐‑", "---"))
    text = re.sub(r"(?<=[a-zäöüß])-\s*\n\s*(?=[a-zäöüß])", "", text)
    return "".join(text.split())


def _caption(lines, caption):
    if not caption:
        return None
    # Keep both the caption identifier and the opening subject; exclude lists.
    needle = _compact(caption)[:28]
    hits = [
        i
        for i, (_, line) in enumerate(lines)
        if _compact(line).startswith(needle)
        and not re.search(r"\.{2,}\s*\d+\s*$", line)
    ]
    return hits[0] if len(hits) == 1 else None


def _visible(line):
    return [_compact(word) for word in re.split(r"\s{2,}", line.strip())]


def _header(cells, band):
    """Check rows of merged headings by their horizontal word order."""
    available = [
        cell for cell in cells if cell["vmerge"] != "continue" and cell["printed"]
    ]
    groups = []
    for cell in available:
        if not groups or groups[-1][-1]["span"] != cell["span"]:
            groups.append([])
        groups[-1].append(cell)
    for group in groups:
        values = [_compact(c["printed"]) for c in group]
        for _, line in band:
            words = _visible(line)
            if words == values:
                for c in group:
                    c.update(pdf_state="header", pdf_text=line.strip())
                break
            if (
                len(words) == len(values)
                and sorted(words) == sorted(values)
                and words != values
            ):
                for c in group:
                    c.update(pdf_state="conflict", pdf_text=line.strip())
                break


def _table(cells, lines):
    i = _caption(lines, cells[0]["caption"])
    if i is None:
        return
    page = lines[i][0]
    rows = defaultdict(list)
    for c in cells:
        c.update(page=page, pdf_state="anchor", pdf_text=lines[i][1].strip())
        rows[c["row"]].append(c)
    end = next(
        (
            k
            for k in range(i + 1, len(lines))
            if lines[k][0] > page + 2
            or re.match(r"\s*(?:Quelle\s*:|(?:Tab|Abb)\.\s*\d+\s*:)", lines[k][1])
        ),
        len(lines),
    )
    band = lines[i + 1 : end]
    start = 0
    for row in rows.values():
        if row[0]["kind"] == "header":
            continue
        values = [
            _compact(c["printed"])
            for c in row
            if c["printed"] and c["vmerge"] != "continue"
        ]
        if not values:
            continue
        for k in range(start, len(band)):
            p, line = band[k]
            words = _visible(line)
            # Superscripts sometimes form a separate line in pdftotext -layout.
            # Accept exactly one signed integer above the unique exponential cell.
            if (
                k
                and band[k - 1][0] == p
                and re.fullmatch(r"[+\-]\d+", _compact(band[k - 1][1]))
            ):
                targets = [j for j, v in enumerate(words) if v.endswith(("·10", "*10"))]
                if len(targets) == 1:
                    words[targets[0]] += _compact(band[k - 1][1])
                    line = band[k - 1][1] + "\n" + line
            if words == values:
                for c in row:
                    c.update(page=p, pdf_state="row", pdf_text=line.strip())
                start = k + 1
                break
        else:
            # One altered cell within an otherwise identical row is evidence of
            # disagreement; line wraps and detached exponents remain unresolved.
            near = []
            for p, line in band[start:]:
                words = _visible(line)
                if (
                    len(words) == len(values) >= 3
                    and words[0] == values[0]
                    and sum(a != b for a, b in zip(words, values, strict=True)) == 1
                    and not any("·10" in x or "*10" in x for x in values)
                ):
                    near.append((p, line))
            if len(near) == 1:
                for c in row:
                    c.update(
                        page=near[0][0],
                        pdf_state="conflict",
                        pdf_text=near[0][1].strip(),
                    )
    first = next((c["pdf_text"] for c in cells if c["pdf_state"] == "row"), None)
    stop = next((k for k, (_, line) in enumerate(band) if line.strip() == first), 6)
    for row in rows.values():
        if row[0]["kind"] == "header":
            _header(row, band[:stop])


def _find(text, dense):
    if not text:
        return None
    matches = [p for p, t in dense.items() if text in t]
    return matches[0] if len(matches) == 1 else None


def _paragraph(group, dense, lines):
    """Anchor a paragraph independently of the result index. Return coverage vote."""
    raw = group[0]["text"]
    text = _compact(raw)
    if group[0]["kind"] == "heading":
        hits = [
            p
            for p, t in lines
            if _compact(t) == text
            or _compact(re.sub(r"^\s*\d+(?:\.\d+)*\.?\s+", "", t)) == text
        ]
        if len(hits) == 1:
            group[0].update(page=hits[0], pdf_state="text")
            return True
    whole = _find(text, dense)
    if whole:
        for item in group:
            item.update(page=whole, pdf_state="text")
        return True
    widths = 24
    fragments = [text[j : j + widths] for j in range(0, len(text) - widths + 1, widths)]
    anchors = [p for v in fragments if (p := _find(v, dense))]
    for item in group:
        if item.get("token") and item["token"] != "context":
            left = _compact(raw[: item["start"]])[-16:]
            right = _compact(raw[item["end"] :])[:16]
            token = _compact(item["printed"])
            found = _find(left + token + right, dense)
            if found:
                item.update(page=found, pdf_state="text")
                continue
            if item["token"] == "number" and len(left) == len(right) == 16:
                p = _find(left, dense)
                if p and p == _find(right, dense):
                    window = dense[p].split(left, 1)[-1].split(right, 1)[0]
                    if window != token and re.fullmatch(r"[+\-\d.,%/]+", window):
                        item.update(page=p, pdf_state="conflict", pdf_text=window)
                        continue
        if len(set(anchors)) == 1:
            item.update(page=anchors[0], pdf_state="anchor")
    return bool(fragments) and len(anchors) * 2 >= len(fragments)


def snapshots(items, pdf, root, warnings):
    requested = {
        x["page"]
        for x in items
        if x.get("page") and x["kind"] in {"figure", "cell", "header"}
    }
    if not requested:
        return
    directory = root / "pruefung" / "bilder"
    directory.mkdir(parents=True, exist_ok=True)
    for page in sorted(requested):
        path = directory / f"pdf-{page:04d}.jpg"
        try:
            subprocess.run(
                [
                    "pdftoppm",
                    "-f",
                    str(page),
                    "-l",
                    str(page),
                    "-singlefile",
                    "-jpeg",
                    "-scale-to",
                    "1600",
                    str(pdf.resolve()),
                    str(path.with_suffix("")),
                ],
                check=True,
                capture_output=True,
                timeout=60,
            )
            if not path.is_file():
                raise FileNotFoundError(path)
        except (OSError, subprocess.SubprocessError) as error:
            warnings.append(
                f"PDF-Vorschau ab Seite {page} fehlt ({type(error).__name__}). Original prüfen."
            )
            break
        for x in items:
            if x.get("page") == page:
                x["pdf_image"] = path.relative_to(root).as_posix()


def compare_pages(items, pages, pdf, root, warnings):
    if not pages:
        return "unconfirmed"
    lines = [
        (p, line)
        for p, text in pages.items()
        for line in text.splitlines()
        if line.strip()
    ]
    dense = {p: _compact(text) for p, text in pages.items()}
    tables = defaultdict(list)
    paragraphs = defaultdict(list)
    for item in items:
        item["pdf_state"] = "unresolved"
        if item.get("table_id"):
            tables[item["table_id"]].append(item)
        elif item["kind"] == "figure":
            i = _caption(lines, item["caption"])
            if i is not None:
                item.update(
                    page=lines[i][0], pdf_state="anchor", pdf_text=lines[i][1].strip()
                )
        elif item["kind"] != "illustration":
            paragraphs[item["part"], item["position"]].append(item)
    for cells in tables.values():
        _table(cells, lines)
    votes = []
    for group in paragraphs.values():
        found = _paragraph(group, dense, lines)
        if (
            group[0]["part"] == "word/document.xml"
            and group[0]["style"] == ""
            and len(group[0]["text"]) >= 60
        ):
            votes.append(found)
    conflicts = sum(item["pdf_state"] == "conflict" for item in items)
    unresolved = sum(item["pdf_state"] == "unresolved" for item in items)
    if unresolved:
        warnings.append(
            f"{unresolved} Fundstellen ohne eindeutigen PDF-Anker. Seiten und Formelsatz manuell prüfen."
        )
    if conflicts:
        warnings.append(
            f"{conflicts} Fundstellen mit möglichem Widerspruch zwischen Word und PDF. Fassungen prüfen."
        )
        return "conflict"
    # This is a conservative document correspondence heuristic, not a result check.
    if not votes or sum(votes) * 5 < len(votes) * 4:
        warnings.append(
            f"Word und PDF nicht sicher zugeordnet. {sum(votes)} von {len(votes)} längeren Textankern gefunden."
        )
        return "unconfirmed"
    snapshots(items, pdf, root, warnings)
    return "paired"
