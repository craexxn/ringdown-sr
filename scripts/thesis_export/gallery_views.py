"""Generate offline, point-only N103 views, independent of the optional original galleries."""

import csv
import gzip
import hashlib
import io
import math
from html import escape
from pathlib import Path

from ringdown_sr.main_study_inputs import SIGNALS

from .packages import METHODS
from .points import FIELDS
from .style import COLORS, fmt

_COUNTS = {"training": 103, "main": 1024, "support": 1024, "endpoints": 2}
_LEVEL = {
    "reference": "Referenzpegel",
    "higher_noise": "Stärkeres Rauschen",
    "original": "Gesonderter Pegel der Hauptserie",
}
_PANELS = (
    ("training", "Messzeiten", "L_train"),
    ("main", "Hauptraster", "L25"),
    ("support", "Zweites Prüfraster", "L_support"),
)
_CSS = """
body{font:16px/1.45 system-ui,sans-serif;color:#142635;background:#f3f5f7;margin:0}
main{max-width:1050px;margin:auto;background:white;padding:2rem}
h1{font-size:1.55rem;line-height:1.3;margin:0 0 .4rem}
p{margin:.5rem 0}a{color:#075681}code,small{overflow-wrap:anywhere}
code{display:block;white-space:pre-wrap;background:#f3f5f7;padding:.8rem;margin:.5rem 0}
.legend{display:flex;gap:1.4rem;flex-wrap:wrap;font-weight:600}
div.graph{overflow-x:auto}svg{display:block;width:100%;min-width:800px}
svg text{font:15px system-ui,sans-serif;fill:#142635}svg .head{font-size:17px;font-weight:650}
footer{padding-top:.6rem;border-top:1px solid #ccc}
"""


def _read(raw, entry):
    """Refuse substituted files or point records before any plotting."""
    if hashlib.sha256(raw).hexdigest() != entry["csv_sha256"]:
        raise ValueError("Wrong compressed point checksum.")
    rows = csv.reader(io.StringIO(gzip.decompress(raw).decode("utf-8")))
    if tuple(next(rows, ())) != ("package_sha256", *FIELDS):
        raise ValueError("Unexpected point columns.")
    package = entry["package_sha256"]
    selected = entry["status"] == "success"
    grids = {key: [] for key in _COUNTS}
    for (
        pid,
        role,
        index,
        t,
        truth,
        y,
        prediction,
        _err,
        _origin,
        status,
        reason,
    ) in rows:
        series = grids[role]
        if (
            pid != package
            or int(index) != len(series)
            or bool(y) != (role == "training")
            or selected != bool(prediction)
            or selected != (status == "available")
            or selected == bool(reason)
        ):
            raise ValueError("Point assignment differs from the original output.")
        series.append(
            (
                float(t),
                float(truth),
                float(y) if y else None,
                float(prediction) if prediction else None,
            )
        )
    if {k: len(v) for k, v in grids.items()} != _COUNTS or entry["rows"] != sum(
        _COUNTS.values()
    ):
        raise ValueError("Incomplete grid inventory.")
    return grids


def _marks(series, field, low, high, *, ends=False):
    """Each point starts a separate SVG subpath. No line spans neighboring samples."""
    if series[0][field] is None:
        return ""
    # SVG coordinates are tenths of a pixel. Only display coordinates are
    # quantized. The corresponding CSV retains each original Float64 value.
    factor = 1450 / (high - low)
    glyph = {1: "h.1", 2: "m-28 -28l56 56m0 -56l-56 56", 3: "m0 -22v44"}[field]
    color = (None, "#7f909c", COLORS["O"], COLORS["E64"])[field]
    width = (0, 41, 14, 15)[field]
    if ends:
        width *= 1.6
    marks = "".join(
        f"M{round(1020 + r[0] * 344000)} {round(1930 - (r[field] - low) * factor)}{glyph}"
        for r in series
    )
    return f'<path transform="scale(.1)" d="{marks}" stroke="{color}" stroke-width="{width}" fill="none" stroke-linecap="round"/>'


def _panel(index, grids, package):
    role, title, metric = _PANELS[index]
    items = grids[role]
    endpoints = grids["endpoints"] if role == "main" else []
    values = [v for r in items + endpoints for v in r[1:] if v is not None]
    low, high = min(values), max(values)
    if not (math.isfinite(high - low) and low < high):
        raise ValueError("Invalid signal axis.")
    power = math.floor(math.log10(max(abs(low), abs(high))))
    # Let the limits enclose both extrema. In particular a very small
    # negative bound next to a spike must still be legible on a scaled axis.
    step = 10.0 ** (power - 1)
    low = min(low, math.floor(low / step) * step)
    high = max(high, math.ceil(high / step) * step)
    power = power if power >= 2 else 0
    exponent = str(power).translate(str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹"))
    unit = "Signal [1]" if not power else f"Signal [10{exponent}]"
    head = f"{title} · {len(items)} Punkte"
    if endpoints:
        head += " und beide Ränder"
    label = (
        "ohne Auswahl"
        if package[metric] is None
        else "Relativer L₂-Fehler  " + fmt(package[metric])
    )
    parts = [
        f'<g transform="translate(0 {index * 250})">',
        f'<text class="head" x="12" y="24">{head}</text>',
        f'<text x="982" y="24" text-anchor="end">{label}</text>',
        f'<text x="0" y="0" transform="translate(18 120) rotate(-90)" text-anchor="middle">{unit}</text>',
    ]
    for j in range(5):
        h = 193 - j * 145 / 4
        # Select display ticks on the same integer lattice as the limits
        # to avoid a spurious nonzero label at exact zero due to cancellation.
        value = (round(low / step) * (4 - j) + round(high / step) * j) * step / 4
        parts.append(
            f'<path d="M96 {h}H968" stroke="#d8dfe4"/><text x="90" y="{h + 5}" text-anchor="end">{fmt(value / 10**power, 2)}</text>'
        )
    for ms in range(0, 26, 5):
        x = 102 + ms * 34.4
        parts.append(
            f'<path d="M{x} 201v5" stroke="#536573"/><text x="{x}" y="222" text-anchor="middle">{ms}</text>'
        )
    parts.append('<text x="532" y="243" text-anchor="middle">Zeit [ms]</text>')
    for field in (1, 2, 3):
        parts.append(_marks(items, field, low, high))
        if endpoints:
            parts.append(_marks(endpoints, field, low, high, ends=True))
    return "".join(parts) + "</g>"


def _view(entry, package, grids):
    selected = entry["status"] == "success"
    formula = (
        escape(package["formula"])
        if selected
        else "Keine Auswahl · " + escape(package["reason"])
    )
    noise = "AR(1)" if package["noise"] == "ar1" else "weißes Rauschen"
    heading = (
        f"{package['method']} · {package['hz']} Hz · {noise} · Block {package['block']}"
    )
    title = heading + " · " + _LEVEL[entry["level"]]
    signal = SIGNALS[entry["case_id"].split("-")[0]]
    tau = fmt(signal["decay_time_s"] * 1000, 0)
    panels = "".join(_panel(i, grids, package) for i in range(len(_PANELS)))
    prediction = (
        f'<span style="color:{COLORS["E64"]}">┃ Vorhersage</span>' if selected else ""
    )
    usage = (
        "An Messzeiten gelten die gespeicherten nativen Vorhersagen, sonst die Werte des Originalbaums."
        if selected
        else "Der Ausfall wird mit der Beobachtung und dem Reinsignal gezeigt."
    )
    return f"""<!doctype html>
<html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><style>{_CSS}</style></head>
<body><main><h1>{title}</h1>
<p>τ = {tau} ms · σ = {str(entry["sigma"]).replace(".", ",")} · 25 ms · 4096 Hz · {escape(package["package_id"])}</p>
<strong>Originalformel · t in Sekunden</strong><code>{formula}</code>
<div class="legend"><span style="color:#536573">● Reinsignal</span><span>× Messung</span>{prediction}</div>
<p>Alle Rasterpunkte, je Teilbild eigene Werteskala. Der Fehler des Hauptrasters bezieht sich nur auf die 1.024 inneren Prüfzeiten.</p>
<div class="graph"><svg xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{title}" viewBox="0 0 1000 755">{panels}</svg></div>
<footer><p>Eigene Nachrechnung aus dem Ergebnisbericht. {usage} Rasterpunkte belegen keinen stetigen Verlauf.</p>
<p><a href="../punkte/{escape(Path(entry["points"]).name)}">Punktdaten (CSV.gz)</a> · <a href="../formulas.json">Originalbäume (JSON)</a></p>
<small>Paket-SHA-256 · {entry["package_sha256"]}</small></footer></main></body></html>
"""


def build(book, reports):
    """Link the checked point inventory to the independently keyed package inventory."""
    directory = book.root / "digital" / "fallgrafiken"
    directory.mkdir()
    packages = [
        p for p in book.datasets["packages"] if p["series"] in ("main", "matrix")
    ]
    remaining = {p["package_sha256"]: p for p in packages}
    if not packages or len(remaining) != len(packages):
        raise ValueError("Empty or duplicate gallery packages.")
    result = {}
    for entry in book.datasets["point_index"]:
        package = remaining.pop(entry["package_sha256"], None)
        path = entry["points"]
        stem = "__".join(entry[k] for k in ("case_id", "level", "condition"))
        if (
            package is None
            or path != f"digital/punkte/{stem}.csv.gz"
            or path in result
            or Path(stem).name != stem
            or METHODS[entry["condition"]] != package["method"]
            or any(
                entry[k] != package[k]
                for k in (
                    "case_id",
                    "level",
                    "sigma",
                    "status",
                    "formula",
                    "tree_sha256",
                )
            )
        ):
            raise ValueError("Mismatched formula, level or point file.")
        grids = _read((book.root / path).read_bytes(), entry)
        target = directory / f"{stem}.html"
        target.write_text(_view(entry, package, grids), encoding="utf-8")
        result[path] = target.relative_to(book.root).as_posix()
    if remaining:
        raise ValueError("Missing gallery point files.")
    return result
