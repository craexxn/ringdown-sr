"""Scalar controls from plot vectors, retaining both sums and every failed slot."""

import csv
import gzip
import math
from hashlib import sha256
from struct import pack

from verify_hanford_metrics import axes
from verify_window_metrics import Comparisons


def measure(path, use, times):
    """Check all coordinates, paired truth and predictions before scalar reduction."""
    reader = gzip.open if path.suffix == ".gz" else open
    truth, errors = [], []
    with reader(path, "rt", encoding="utf-8", newline="") as stream:
        table = csv.reader(stream)
        head = next(table)
        grid, index, t, y, pred, reason = map(
            head.index,
            ("grid", "index_zero_based", "time_s", "truth", "prediction", "reason"),
        )
        for row in table:
            if row[grid] != "main":
                continue
            pos = len(truth)
            if (
                pos >= len(times)
                or int(row[index]) != pos
                or float(row[t]) != times[pos]
            ):
                raise ValueError(f"Unpaired L25 raster {path}")
            target = float(row[y])
            truth.append(target)
            if use["reason"]:
                if row[pred] or not row[reason]:
                    raise ValueError(f"Unexpected prediction {path}")
            else:
                errors.append(float(row[pred]) - target)
    if len(truth) != len(times) or (not errors) != (use["L25"] is None):
        raise ValueError(f"Incomplete L25 raster {path}")
    denominator = math.fsum(y * y for y in truth)
    # A finite error near an interior pole can overflow when squared.
    scale = max(map(abs, errors), default=0.0) or 1.0
    numerator = math.fsum((e / scale) ** 2 for e in errors) if errors else None
    direct = scale * math.sqrt(numerator / denominator) if errors else None
    # Same scalar-control bound as the pre-existing independent grid checks.
    Comparisons()(use["use_id"], direct, use["L25"])
    return {
        "points": use["points"],
        "n": len(truth),
        "truth_sha256": sha256(pack(f"<{len(truth)}d", *truth)).hexdigest(),
        "max_abs_error": max(map(abs, errors), default=None),
        "scale": scale,
        "sum_scaled_error_squared": numerator,
        "sum_truth_squared": denominator,
        "direct": direct,
        "difference": direct - use["L25"] if errors else None,
    }


def check(book):
    times = axes(103)["main"]
    cache, references, rows = {}, {}, []
    for u in book.datasets["uses"]:
        path = book.root / u["points"]
        if path not in cache:
            cache[path] = measure(path, u, times)
        row = cache[path]
        key = (u["hz"], u["series"] == "h1")
        if references.setdefault(key, row["truth_sha256"]) != row["truth_sha256"]:
            raise ValueError("Mismatched L25 reference ordinates")
        Comparisons()(u["use_id"], row["direct"], u["L25"])
        rows.append(
            {
                **{
                    k: u[k]
                    for k in ("use_id", "package_id", "source_path", "L25", "reason")
                },
                **row,
            }
        )
    book.data(
        "l25_check",
        rows,
        "Je Verwendung das feste unregelmäßige 1.024er-Hauptraster (main), t in s. L₂₅ = scale × √[Σ((prediction − truth)/scale)² / Σtruth²] aus den Punktdateien, getrennte math.fsum-Summen. Fehlergrenze für diese Gegenrechnung 256 × ulp(1) × max(1, |a|, |b|). Unveränderte Archivwerte bleiben die Operanden der Kontraste. Fehlende Auswahl bleibt leer.",
    )
