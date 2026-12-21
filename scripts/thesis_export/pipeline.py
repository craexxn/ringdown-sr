"""Coordinate immutable source readers, calculations, manuscript matching and publication."""

import os
import platform
import subprocess
import sys
from collections import Counter
from importlib.metadata import version
from pathlib import Path

from . import (
    cases,
    charts,
    family,
    galleries,
    gallery_views,
    hanford,
    inputs,
    manuscript,
    methods,
    packages,
    paired,
    paired_check,
    preparation,
    style,
    verify,
    views,
    windows,
)
from .book import Book, digest, dump

ROOT = Path(__file__).resolve().parents[2]


def provenance():
    def git(*args):
        return subprocess.check_output(
            ["git", "-C", str(ROOT), *args], text=True
        ).strip()

    files = [
        *sorted(Path(__file__).parent.glob("*.py")),
        ROOT / "scripts/export_thesis.py",
        ROOT / "uv.lock",
        ROOT / "docs/results_index.md",
    ]
    return {
        "commit": git("rev-parse", "HEAD"),
        "dirty": bool(git("status", "--porcelain")),
        "files": {p.relative_to(ROOT).as_posix(): digest(p) for p in sorted(files)},
        "python": sys.version,
        "platform": platform.platform(),
        "packages": {
            k: version(k)
            for k in ("numpy", "matplotlib", "scipy", "gmpy2", "pandas", "ringdown-sr")
        },
        "threads": {
            k: os.environ.get(k)
            for k in (
                "OPENBLAS_CORETYPE",
                "OPENBLAS_NUM_THREADS",
                "OMP_NUM_THREADS",
                "MKL_NUM_THREADS",
                "NUMEXPR_NUM_THREADS",
                "NPY_DISABLE_CPU_FEATURES",
            )
        },
        "render_dpi": style.DPI,
    }


def run(source, pdf, output):
    code = provenance()
    if output.exists() or output.is_symlink():
        raise FileExistsError(output)
    if source.resolve().is_relative_to(output.resolve()):
        raise ValueError("Invalid input path")
    output.mkdir(parents=True, exist_ok=False)
    (output / "UNFERTIG").write_text("Noch kein vollständiger technischer Export.\n")
    style.configure()
    book = Book(output)
    pages, info = manuscript.read_pdf(book, pdf)
    print("Transfer- und Versionsprüfung", flush=True)
    reports = inputs.load(
        source,
        book,
        {**methods.PILOT_ARCHIVES, **hanford.OPTIONAL, **preparation.ARCHIVES},
    )
    for key in ("window", "h1"):
        if key + "_run" not in reports:
            book.issue(
                "log_" + key,
                "Getrennte Lauf- und Prüfdauern unvollständig.",
                need=hanford.LOG if key == "window" else hanford.HLOG,
            )
    modules = [
        packages,
        paired,
        paired_check,
        hanford,
        methods,
        preparation,
        family,
        windows,
        cases,
        charts,
    ]
    for i, module in enumerate(modules, 1):
        print(f"Auswertung {i}/{len(modules)} · {module.__name__}", flush=True)
        module.build(book, reports)
    verify.census(book.datasets["uses"], book.datasets["structure"])
    print("Galerien und Fallzuordnungen", flush=True)
    original = galleries.build(book, reports)
    generated = gallery_views.build(book, reports)
    views.bind_cases(book, original, generated)
    print("Fundstellen und Ausgabe", flush=True)
    manuscript.add_examples(book)
    counts = manuscript.compare(book)
    manuscript.locate(book, pages)
    book.data(
        "metrics",
        list(book.metrics.values()),
        "Kennzahlen mit ungerundeten Werten, Darstellungsregel, Zuordnung und Quelle. Zahlen in Prozent oder Prozentpunkten entsprechend der jeweiligen Spaltenbeschriftung.",
    )
    book.data(
        "issues",
        book.issues,
        "Offene Punkte und fehlende Nachweise. Auch manuelle Prüfungen separat erfassen.",
    )
    views.write(book, info)
    if info and digest(pdf) != info["sha256"]:
        raise ValueError("PDF changed during export")
    if provenance() != code:
        raise ValueError("Code changed during export")
    status = {
        "format": "ringdown-sr-thesis-1",
        "state": "partial",
        "complete": False,
        "technical": "generated",
        "scientific": "Kontrollen der verfügbaren Quellen bestanden. Kein erneuter Auswahlwettbewerb.",
        "archive_copies": "nicht bestätigt",
        "manuscript": info,
        "code": code,
        "tables": len(book.tables),
        "figures": len(book.figures),
        "metrics": len(book.metrics),
        "uses": len(book.datasets["uses"]),
        "packages": len(book.datasets["packages"]),
        "comparisons": counts,
        "cells": len(book.cells),
        "locations_by_kind": Counter(r["kind"] for r in book.datasets["locations"]),
        "issues": book.issues,
    }
    dump(output / "pruefung" / "status.json", status)
    (output / "UNFERTIG").unlink()
    verify.seal(output)
    n = len(verify.check(output))
    print(
        f"Technisch verifizierte Teilausgabe · {n} Dateien · {output}/index.html · Gesamtfreigabe offen",
        flush=True,
    )
