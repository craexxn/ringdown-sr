"""Bindings for structured rows in the attested Word PDF, without storing its text."""

import re

from .style import fmt

# Captions and numbers can change. Identify data by row labels and semantic columns.
SPREAD = ("pairs", "negative", "mean", "median", "minimum", "maximum")
ESTIMATES = tuple(
    f"{measure}_e{seconds}"
    for seconds in (64, 512, 4096)
    for measure in ("median", "decrease")
)
PAGES = {
    "noise_change": (38, ("reference", "higher", "delta_pp", "increase")),
    "duration_delta": (41, SPREAD),
    "interaction": (42, SPREAD),
    "adjacent": (
        45,
        (
            "median_first",
            "decrease_first",
            "median_second",
            "decrease_second",
            "decrease_both",
        ),
    ),
    "weighted_ordinary": (46, ("pairs", "negative", "mean", "median")),
    "estimated_known": (48, ESTIMATES),
    "white_ordinary": (49, ESTIMATES),
}
ROW_TOKENS = {
    "200Hz": "200",
    "250Hz": "250",
    "AR(1)": "AR1",
    "Weiß": "weiß",
    "Rref": "Ref",
    "Rref/4": "Ref/4",
    "26,089¹": "σ0,05",
}


def _rows(page, expected, columns):
    """Retain the actual rounded mantissa and convert flattened superstrings."""
    parsed = {}
    for line in page.splitlines():
        if not re.match(r"\s*(?:200|250)Hz\s", line):
            continue

        def superscript(m):
            return "×10" + m[1].translate(str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹"))

        line = re.sub(r"\s*\*\s*10([0-9]+)", superscript, line)
        fields = line.split()
        name = ".".join(ROW_TOKENS.get(k, k) for k in fields[: -len(columns)])
        if name in parsed or name not in expected:
            raise ValueError(f"Unknown or repeated row {name}.")
        cells = [v.replace("×10", " × 10") for v in fields[-len(columns) :]]
        parsed[name] = dict(zip(columns, cells, strict=True))
    if parsed.keys() != expected:
        raise ValueError("Incomplete PDF table.")
    return parsed


def _white_row(row, column, printed, metric, summaries):
    """Identify a potential shift only when the alternate calculation actually agrees."""
    shifted = {"e64": "K", "e512": "E64", "e4096": "E512"}[column.split("_")[1]]
    hz, level = row["id"].split(".")
    lev = {"Ref": "reference", "Ref/4": "higher_noise", "σ0,05": "sigma"}[level]
    alt = summaries.get((int(hz), "white", lev, f"{shifted}-O"))
    proposed = None
    if alt is not None:
        proposed = (
            alt["median"]
            if column.startswith("median")
            else f"{alt['negative']}/{alt['available']}"
        )
    return {
        "row_id": row["id"],
        "column": column,
        "printed": printed,
        "computed": row[column],
        "actual_contrast": f"{shifted}-O"
        if printed.lstrip("+") == fmt(proposed)
        else None,
        "match": printed.lstrip("+") == fmt(row[column]),
        "metric": metric,
    }


def audit(book, summaries):
    if not book.pdf_pages:
        return
    white = []
    for key, (page, columns) in PAGES.items():
        rows = book.tables[key]
        try:
            values = _rows(book.pdf_pages[page], {r["id"] for r in rows}, columns)
        except (KeyError, ValueError):
            book.issue(
                "pdf_" + key,
                "Tabellenzeilen im PDF nicht eindeutig lesbar.",
                page=page,
                need=f"Spalten und Zeilen mit digital/{key}.csv abgleichen.",
            )
            continue
        for row in rows:
            for column, printed in values[row["id"]].items():
                metric = f"{key}.{row['id']}.{column}"
                note = ""
                if key == "white_ordinary":
                    entry = _white_row(row, column, printed, metric, summaries)
                    white.append(entry)
                    if not entry["match"]:
                        alt = entry["actual_contrast"]
                        note = (
                            f"Bei Druckgenauigkeit passend zu {alt}. Spaltenversatz prüfen."
                            if alt
                            else "Abweichung im Weißrauschvergleich."
                        )
                book.cell(metric, printed, page, note=note)
    if white:
        book.data(
            "white_audit",
            white,
            "Abgleich mit Tab. 14 des Entwurfs vom 21.12.2026. actual_contrast zeigt den bei Druckgenauigkeit passenden versetzten Kontrast. Die Quelle der Abweichung ist nicht abschließend belegt.",
        )
        if not all(r["match"] for r in white) and all(
            r["actual_contrast"] for r in white
        ):
            book.issue(
                "white_headers",
                "Tab. 14 bei weißem Rauschen. Die Spalten unter E64, E512 und E4096 stimmen bei Druckgenauigkeit mit K, E64 und E512 gegenüber O überein. E4096 fehlt. Die korrigierten Spalten folgen den Überschriften.",
                page=49,
                need="Beschriftung und Zellen mit digital/white_audit.csv und digital/white_ordinary.csv abgleichen.",
            )


def text_references(book):
    """Attach the verified draft's comparison targets only after every calculation."""
    if not book.pdf_pages:
        return
    # Ratios normalize split prose (including spelled-out numbers) to count/denominator.
    targets = {
        "intersection.200.reference.mean": "−0,06171",
        "intersection.200.higher_noise.mean": "−0,02139",
        "intersection.200.reference.negative": "12/28",
        "intersection.200.higher_noise.negative": "14/28",
        "intersection.250.reference.negative": "15/30",
        "intersection.250.higher_noise.negative": "13/30",
        "shift.200.new": "8/15",
        "shift.250.new": "4/13",
        "shift.200.never": "6/15",
        "shift.250.never": "2/13",
        "joint.200.reference.all": "6/28",
        "joint.200.higher_noise.all": "9/30",
        "joint.250.reference.all": "14/29",
        "joint.250.higher_noise.all": "6/28",
        "joint.250.reference.some": "14/29",
        "joint.250.reference.none": "1/29",
        "shift.200.ar1.3.reference": "+1,38101",
        "shift.200.ar1.3.higher_noise": "+0,01004",
        "shift.200.ar1.3.I": "−1,37097",
        "shift.200.ar1.27.reference": "−3,99447",
        "shift.200.ar1.27.higher_noise": "+0,35656",
        "shift.200.ar1.27.I": "+4,35102",
        "shift.250.white.5.reference": "+0,21695",
        "shift.250.white.5.higher_noise": "−2,68069",
        "interval.main.mcse": "3,2484 × 10⁹",
        "interval.main.lower": "−4,4303 × 10⁹",
        "interval.main.upper": "+1,0927 × 10¹⁰",
        "interval.matrix.mcse": "0,13880",
        "interval.matrix.lower": "−0,35259",
        "interval.matrix.upper": "+0,30361",
        "ref_median.O": "16,18",
        "ref_median.K": "16,18",
        "ref_known.positive": "13",
        "ref_known.equal": "0",
        "reference.200.reference.K-O": "+0,00073",
        "reference.250.reference.K-O": "+0,00661",
        "reference.250.higher_noise.E4096-K": "−2,18904",
        "sum.above": "+3,80039",
        "sum.remaining": "−0,67842",
        "extreme_k": "−67,11987",
    }
    details = {
        "signal_250_6ms-ar1-14.reference.estimated_64s": {"main": "0,09099"},
        "signal_250_6ms-ar1-14.reference.estimated_512s": {
            "main": "8,0254 × 10¹⁹⁵",
            "training": "0,10027",
        },
        "signal_250_6ms-ar1-14.reference.estimated_4096s": {"main": "0,05905"},
        "signal_250_6ms-ar1-14.higher_noise.estimated_512s": {"main": "6,0717 × 10¹⁰"},
        "signal_250_6ms-ar1-08.reference.estimated_4096s": {
            "main": "144,20",
            "training": "17,44",
            "frequency": "7947,11",
            "alias": "244,89",
        },
        "signal_250_6ms-ar1-18.reference.estimated_4096s": {
            "training": "10,09",
            "frequency": "12539,10",
            "alias": "251,10",
        },
        "signal_250_6ms-ar1-19.reference.estimated_4096s": {
            "main": "140,66",
            "frequency": "4345,71",
            "alias": "249,71",
        },
        "signal_250_6ms-ar1-22.higher_noise.known_covariance": {
            "main": "67,29400",
            "training": "0,19665",
            "time": "0,441",
            "numerator": "0,76852",
            "denominator": "0,00149",
            "share": "94,86",
        },
        "signal_200_4ms-white-10.higher_noise.ordinary": {
            "main": "3,4125 × 10¹²",
            "training": "0,15225",
            "support": "0,30419",
            "root": "2,00230",
            "delay": "1,17 × 10⁻⁶",
        },
    }
    for stem, items in details.items():
        for field, target in items.items():
            targets[f"detail.{stem}.{field}"] = target
    for name, value in targets.items():
        key = f"synthetic.{name}"
        if key in book.metrics:
            book.metrics[key]["expected"] = value
        else:
            book.issue(
                "missing_" + name,
                "Ein im Text genanntes Beispiel fehlt in der nachgerechneten Auswahl.",
                page=47,
            )
    # Additional locations for reused table values in the body text.
    for stem, columns, page in (
        ("duration_delta.200.AR1.Ref/4", "negative pairs", 38),
        ("duration_delta.250.AR1.Ref/4", "negative pairs", 38),
        ("noise_change.200.AR1.E512", "delta_pp", 39),
        ("noise_change.200.AR1.E4096", "delta_pp", 39),
        ("noise_change.250.AR1.E64", "delta_pp", 39),
        ("noise_change.250.AR1.E4096", "delta_pp", 39),
        ("duration_delta.200.AR1.Ref", "median mean minimum pairs", 42),
        ("duration_delta.200.AR1.Ref/4", "mean", 42),
        ("duration_delta.250.AR1.σ0,05", "negative pairs median mean maximum", 42),
        ("interaction.250.AR1", "mean pairs", 43),
        ("interaction.200.weiß", "negative pairs", 43),
        ("interaction.250.weiß", "negative pairs", 43),
        ("noise_change.200.AR1.E64", "higher", 45),
        ("noise_change.200.AR1.E512", "higher", 45),
        ("weighted_ordinary.200.Ref.K", "negative pairs", 48),
        ("weighted_ordinary.250.σ0,05.K", "negative pairs", 49),
        ("weighted_ordinary.250.σ0,05.E64", "negative pairs", 49),
        ("weighted_ordinary.250.σ0,05.E4096", "negative pairs", 49),
        ("estimated_known.250.σ0,05", "decrease_e64 decrease_e4096", 49),
    ):
        for column in columns.split():
            refs = book.metrics[f"{stem}.{column}"]["page"]
            refs[:] = sorted({*refs, page})
