"""Accumulate scientific outputs once and render every view from that registry."""

import csv
import json
import re
from pathlib import Path

import numpy as np
from matplotlib.ticker import ScalarFormatter

from .style import DPI, fmt


def native(v):
    if isinstance(v, np.generic):
        return v.item()
    if isinstance(v, Path):
        return v.as_posix()
    raise TypeError(type(v).__name__)


def dump(path, obj):
    path.write_text(
        json.dumps(obj, ensure_ascii=False, allow_nan=False, indent=2, default=native)
        + "\n",
        encoding="utf-8",
    )


def digest(path):
    with path.open("rb") as file:
        import hashlib

        return hashlib.file_digest(file, "sha256").hexdigest()


def encode(v):
    if isinstance(v, (list, dict, tuple)):
        return json.dumps(v, ensure_ascii=False, allow_nan=False, default=native)
    return v.item() if isinstance(v, np.generic) else v


def datafiles(root, key, rows):
    if not re.fullmatch(r"[a-zA-Z0-9_-]+", key):
        raise ValueError(f"Bad dataset key {key}")
    dump(root / f"{key}.json", rows)
    with (root / f"{key}.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(
            file, list(dict.fromkeys(k for r in rows for k in r)), lineterminator="\n"
        )
        writer.writeheader()
        for row in rows:
            writer.writerow({k: encode(v) for k, v in row.items()})


def pages(page):
    return [int(page)] if isinstance(page, int) else list(page or ())


class Book:
    def __init__(self, root):
        self.root = Path(root)
        for folder in ("digital", "haupttext", "anhang", "abbildungen", "pruefung"):
            (self.root / folder).mkdir(parents=True, exist_ok=True)
        self.tables = {}
        self.datasets = {}
        self.catalog = {}
        self.metrics = {}
        self.issues = []
        self.figures = {}
        self.metadata = {}
        self.pilot_archives = {}
        self.full_archives = {}
        self.pdf_pages = {}
        self.cells = []

    def cell(self, key, printed, page, *, note=""):
        self.cells.append(
            {"key": key, "printed": str(printed), "page": page, "note": note}
        )

    def issue(self, key, reason, *, page=None, need="", blocking=True):
        self.issues.append(
            {
                "key": key,
                "reason": reason,
                "page": pages(page),
                "need": need,
                "blocking": blocking,
            }
        )

    def metric(
        self,
        key,
        value,
        *,
        label,
        page=None,
        source,
        rule,
        unit="",
        digits=5,
        kind="empirisch",
        evidence="",
        status="berechnet",
        expected="",
        target="haupttext/textwerte.html",
        table="",
        row="",
        column="",
    ):
        if key in self.metrics:
            raise ValueError(f"Duplicate metric {key}")
        if kind == "Literatur":
            status = "Originalquelle manuell prüfen"
        elif kind == "Parameter":
            status = "Vorgabe"
        self.metrics[key] = {
            "key": key,
            "label": label,
            "value": value,
            "display": fmt(value, digits),
            "unit": unit,
            "digits": digits,
            "kind": kind,
            "status": "fehlt" if value is None else status,
            "source": source,
            "rule": rule,
            "page": pages(page),
            "evidence": evidence,
            "target": target,
            "table": table,
            "row": row,
            "column": column,
            "expected": expected,
        }

    def data(self, key, rows, description):
        if key in self.datasets:
            raise ValueError(f"Duplicate dataset {key}")
        rows = list(rows)
        datafiles(self.root / "digital", key, rows)
        self.datasets[key] = rows
        self.catalog[key] = description

    def table(
        self,
        key,
        title,
        rows,
        *,
        page=None,
        number=None,
        rule,
        source,
        unit="",
        digits=5,
        kind="empirisch",
        main=True,
        labels=None,
        units=None,
        evidence="",
    ):
        rows = list(rows)
        if not rows or len({str(row["id"]) for row in rows}) != len(rows):
            raise ValueError(f"Empty or duplicate table rows {key}")
        self.data(key, rows, title)
        self.tables[key] = rows
        target = ("haupttext" if main else "anhang") + f"/{key}.html"
        labels = labels or {}
        self.metadata[key] = {
            "key": key,
            "title": title,
            "source": source,
            "rule": rule,
            "unit": unit,
            "kind": kind,
            "page": pages(page),
            "number": number,
            "target": target,
            "labels": labels,
            "units": units or {},
            "evidence": evidence,
        }
        for r in rows:
            for k, v in r.items():
                if k == "id":
                    continue
                places = digits.get(k, 5) if isinstance(digits, dict) else digits
                self.metric(
                    f"{key}.{r['id']}.{k}",
                    v,
                    label=f"{title} · {r['id']} · {labels.get(k, k)}",
                    page=page,
                    source=source,
                    unit=(units or {}).get(k, unit),
                    rule=rule,
                    digits=places,
                    kind=kind,
                    evidence=evidence or f"digital/{key}.csv",
                    target=target,
                    table=key,
                    row=str(r["id"]),
                    column=k,
                )

    def figure(self, key, fig, rows, *, title, source, rule, page=None, number=None):
        import matplotlib.pyplot as plt
        from matplotlib.text import Text
        from matplotlib.ticker import ScalarFormatter

        self.data("plot_" + key, rows, title)
        for ax in fig.axes:
            for axis in (ax.xaxis, ax.yaxis):
                if type(axis.get_major_formatter()) is ScalarFormatter:
                    axis.set_major_formatter(DecimalComma())
        fig.canvas.draw()
        renderer = fig.canvas.get_renderer()
        size = fig.get_tightbbox(renderer)
        smallest = min(
            (
                t.get_fontsize()
                for t in fig.findobj(Text)
                if t.get_visible() and t.get_text()
            ),
            default=9,
        )
        for ext, meta in [
            ("pdf", {"CreationDate": None, "ModDate": None}),
            ("png", {}),
        ]:
            fig.savefig(
                self.root / "abbildungen" / f"{key}.{ext}",
                dpi=DPI,
                bbox_inches="tight",
                pad_inches=0.07,
                metadata=meta,
            )
        plt.close(fig)
        self.figures[key] = {
            "key": key,
            "title": title,
            "source": source,
            "rule": rule,
            "page": pages(page),
            "number": number,
            "target": f"abbildungen/{key}.pdf",
            "evidence": f"digital/plot_{key}.csv",
            "width_in": size.width,
            "height_in": size.height,
            "smallest_pt": smallest,
        }


class DecimalComma(ScalarFormatter):
    def __call__(self, x, pos=None):
        return super().__call__(x, pos).replace(".", ",")
