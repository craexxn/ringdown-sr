"""Independent scalar cross-checks for the selected pole and alias examples."""

import csv
import gzip
import math

from verify_window_metrics import Comparisons

from . import cases
from .ledger import stamp


def _leaves(tree):
    pending = [tree]
    while pending:
        node = pending.pop()
        if node["kind"] == "constant":
            yield node["value_hex"]
        pending.extend(reversed(node.get("children", [])))


def replay(recipe):
    rows, op = recipe["rows"], recipe["operation"]
    if (
        not rows
        or len(rows) != recipe["planned"]
        or stamp(rows) != recipe["rows_sha256"]
    ):
        raise ValueError("Unvollständige Beispielrechnung")
    data = rows[0]
    if op == "constant":
        return data["factor"] * float.fromhex(data["hex"])
    if op in ("alias", "frequency", "alias_main", "alias_training"):
        a, k, c, b, d = map(float.fromhex, data["constants"])
        hz = abs(k) / math.tau
        alias = math.remainder(hz, data["fs"])
        if op in ("alias", "frequency"):
            return alias if op == "alias" else hz

        def predict(t):
            return math.sin(
                t * t * a + math.cos(math.tau * alias * t) / c * (b + math.exp(t * d))
            )

        error = math.hypot(
            *(predict(t) - v for t, v in zip(data["t"], data["truth"], strict=True))
        )
        return 100 * error / math.hypot(*data["truth"])
    if op.startswith(("poles_", "near_")):
        if any(
            not (
                r["left_s"] < r["time_s"] < r["right_s"]
                and r["den_left_sign"] * r["den_right_sign"] < 0
                and r["numerator_sign"]
            )
            for r in rows
        ):
            raise ValueError("Fehlender Polnachweis")
        if op.startswith("poles_"):
            return len(rows)
        (other,) = (r["time_s"] for r in rows if r["method"] == "E4096")
        return 1000 * min(
            (r["time_s"] for r in rows if r["method"] == op[5:]),
            key=lambda t: abs(t - other),
        )
    if op == "late_pole":
        return data["pole"] * 1000
    if op == "stop":
        return max(data["t"]) * 1000
    if op == "included":
        return len(data["t"])
    residuals = [p - v for p, v in zip(data["prediction"], data["truth"], strict=True)]
    norm = math.hypot(*residuals)
    if op in ("late_short", "late_long", "late_full", "truncated") or op.startswith(
        "spike_"
    ):
        value = norm / math.hypot(*data["truth"])
        return value if op.startswith("spike_") else value * 100
    if op == "late_training_max":
        return max(map(abs, residuals))
    if op.startswith(("matched_", "late_")):
        pole = data["pole"]
        i = min(range(len(residuals)), key=lambda i: abs(data["t"][i] - pole))
    else:
        i = max(range(len(residuals)), key=lambda i: abs(residuals[i]))
        pole = min(data["roots"], key=lambda t: abs(t - data["t"][i]))
    delta = data["t"][i] - pole
    return {
        "index": i + 1,
        "prediction": data["prediction"][i],
        "value": data["prediction"][i],
        "truth": data["truth"][i],
        "share": 100 * (residuals[i] / norm) ** 2,
        "offset": delta,
        "pole": 1000 * pole,
        "ns": abs(delta) * 1e9,
    }[op.split("_")[-1]]


def add(book, recipes):
    uses = {r["use_id"]: r for r in book.datasets["uses"]}
    formulas = {r["package_id"]: r for r in book.datasets["formulas"]}
    roots = book.datasets["example_roots"]

    def emit(op, rows, key=None):
        key = key or "example." + op
        if key in recipes:
            return
        metric = book.metrics[key]
        recipe = {
            "engine": "example",
            "series": "matrix",
            "operation": op,
            "rows": rows,
            "rows_sha256": stamp(rows),
            "planned": len(rows),
            "function": "thesis_export.example_checks.replay",
            "rule": metric["rule"],
            "level": "Originalkonstanten, Polnachweise und unveränderte Prüfwerte",
            "check": "Direkte Rechnung mit math.hypot bzw. Baumkonstanten. Rechnerische Gegenprobe innerhalb 256 × ulp(1) × max(1, |a|, |b|). Für die Darstellung zählt der unveränderte Exportwert.",
        }
        direct = replay(recipe)
        if isinstance(metric["value"], int) and direct != metric["value"]:
            raise ValueError(key)
        Comparisons()(key, direct, metric["value"])
        recipes[key] = dict(recipe, result=metric["value"], direct=direct)

    def uid(cid, arm):
        return (
            f"window.{cid}.long"
            if arm == "K50"
            else f"matrix.{cid}.reference.estimated_{arm[1:]}s"
        )

    def identity(code):
        r = uses[code]
        return {k: r[k] for k in ("use_id", "package_id", "source_path", "points")}

    cache = {}

    def values(code, grids, **kw):
        ident = identity(code)
        if code not in cache:
            path = book.root / ident["points"]
            with (gzip.open if path.suffix == ".gz" else open)(path, "rt") as f:
                cache[code] = list(csv.DictReader(f))
        raw = [p for p in cache[code] if p["grid"] in grids]
        return dict(
            **ident,
            grids=grids,
            **kw,
            **{
                k: [float(r[x]) for r in raw]
                for k, x in [
                    ("t", "time_s"),
                    ("truth", "truth"),
                    ("prediction", "prediction"),
                ]
            },
        )

    for key in book.metrics:
        if not key.startswith("example.constant."):
            continue
        _, _, cid, arm, pos = key.split(".")
        row = identity(uid(cid, arm))
        sign = (
            -1
            if (cid, arm, int(pos))
            in [
                (cases._ALIAS, "E4096", 2),
                (cases._POLES, "E64", 5),
                (cases._LATE, "K50", 1),
            ]
            else 1
        )
        val = list(_leaves(formulas[row["package_id"]]["tree"]))[int(pos) - 1]
        emit("constant", [dict(row, position=int(pos), hex=val, factor=sign)], key)
    row = identity(uid(cases._ALIAS, "E4096"))
    coeff = list(_leaves(formulas[row["package_id"]]["tree"]))
    for op in ("frequency", "alias", "alias_training", "alias_main"):
        sample = values(row["use_id"], [op.split("_")[-1]]) if "_" in op else row
        emit(op, [dict(sample, constants=coeff, fs=book.metrics["setup.hz"]["value"])])
    rows = [
        dict(r, **identity(uid(cases._POLES, r["method"])))
        for r in roots
        if r["method"] in ("E64", "E4096")
    ]
    for arm in ("E64", "E4096"):
        emit("poles_" + arm, [r for r in rows if r["method"] == arm])
        emit("near_" + arm, rows)
    code = uid(cases._POLES, "E64")
    poles = [r["time_s"] for r in roots if r["method"] == "E64"]
    for grid in ("main", "support"):
        data = values(code, [grid], roots=poles)
        for k in ("share", "prediction", "truth", "index", "pole", "offset"):
            emit(grid + "_" + k, [data])
    main = values(code, ["main"], roots=poles)
    emit("peak_ns", [main])
    stop = values(code, ["training"])
    emit("stop", [stop])
    limit = sum(t <= max(stop["t"]) for t in main["t"])
    for k in ("included", "truncated"):
        emit(
            k,
            [
                {
                    **main,
                    **{key: main[key][:limit] for key in ("t", "prediction", "truth")},
                }
            ],
        )
    for k in ("offset", "share"):
        emit(
            "matched_" + k,
            [
                values(
                    code, ["support"], pole=replay(recipes["example.near_E64"]) / 1000
                )
            ],
        )
    late = uid(cases._LATE, "K50")
    (pole,) = (r["time_s"] for r in roots if r["method"] == "50")
    for k in (
        "value",
        "offset",
        "truth",
        "late_share",
        "share",
        "full",
        "long",
        "short",
        "training_max",
        "pole",
    ):
        grid = {
            "share": ["main", "extra"],
            "full": ["main", "extra"],
            "short": ["main"],
            "long": ["main"],
            "training_max": ["training"],
        }.get(k, ["extra"])
        data = values(
            late if k != "short" else f"window.{cases._LATE}.short", grid, pole=pole
        )
        if k == "training_max":
            for col in ("t", "truth", "prediction"):
                data[col] = data[col][103:]
        emit("late_" + k, [data])
    for grid in ("training", "main", "support"):
        emit("spike_" + grid, [values(f"main.{cases._SPIKE}.estimated_4096s", [grid])])
