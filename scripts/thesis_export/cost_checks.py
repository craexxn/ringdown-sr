"""Cross-check per-use costs against their first executions and retain failed slots."""

from collections import defaultdict
from fractions import Fraction

from .ledger import stamp
from .operands import GROUP, Registry

SPECIAL = "250 Hz · σ = 0,05"
ACCOUNTING = (
    "Pro Vergleichsgruppe je Paket eine Zeile, einschließlich Ausfällen. Kosten aus der erstmaligen Ausführung. "
    "Übernahmen tragen zur jeweiligen Verwendung bei, in der Gesamtbilanz nur zum Ursprung. "
    "Zeitwerte als exakte Binärbrüche addieren, dann auf Float64 runden und durch 3.600 teilen."
)
FIELDS = (
    "case_id",
    "level",
    "method",
    "noise",
    "hz",
    "ms",
    "block",
    "sigma",
    "status",
    "reason",
    "search_calls",
    "worker_wall_seconds",
    "cpu_user_seconds",
    "cpu_system_seconds",
    "callback_calls_during_fit",
    "package_sha256",
    "L25",
)


def _executions(reg):
    seen = set()
    for u in reg.uses.values():
        uid, pid = u["use_id"], u["package_id"]
        original = reg.uses[pid]
        slot = (u["series"], pid)
        if (
            slot in seen
            or original["reused"]
            or original["package_id"] != pid
            or u["reused"] != (uid != pid)
            or any(u[k] != original[k] for k in FIELDS)
            or (original["status"] == "success") != (not original["reason"])
            or (original["L25"] is None) != bool(original["reason"])
            or (
                u["series"] != "h1"
                and int(u["case_id"].rsplit("-", 1)[-1]) != u["block"]
            )
        ):
            raise ValueError("Inconsistent original package " + uid)
        seen.add(slot)
        yield dict(
            series=u["series"],
            use_id=uid,
            package_id=pid,
            reused=u["reused"],
            source_path=original["source_path"],
            **{k: original[k] for k in FIELDS},
        )


def _sum(vals):
    return float(sum(map(Fraction, vals)))


def _hours(rows):
    return _sum(r["worker_wall_seconds"] for r in rows) / 3600


def _window(rows, op):
    if op == "long_only":
        return sum(r["short"] is None and r["long"] is not None for r in rows)
    if op == "complete":
        return sum(None not in (r["short"], r["long"]) for r in rows)
    if op == "available_long":
        return sum(r["full"] is not None for r in rows)
    if op.startswith("above_"):
        field = op.removeprefix("above_")
        return sum(r[field] is not None and r[field] > 1 for r in rows)
    if op.startswith("flip_"):
        total = 0
        for r in rows:
            if None in (r["short"], r["long"], r["main_short"], r["main_long"]):
                continue
            a = r["main_long"] - r["main_short"]
            b = r["long"] - r["short"]
            total += int(min(a, b) < 0 < max(a, b))
        return total
    if op == "two_share":
        deltas = {r["block"]: r["long"] - r["short"] for r in rows}
        return 100 * _sum(deltas[b] for b in (19, 25)) / _sum(deltas.values())
    if op.startswith("delta_points_"):
        [r] = rows
        return 100 * (r["long"] - r["short"])
    if op.startswith("peak_"):
        if [r["index_zero_based"] for r in rows] != list(range(1024)):
            raise ValueError("Incomplete peak raster")
        squared = []
        for r in rows:
            error = r["prediction"] - r["truth"]
            squared.append(error * error)
        i = squared.index(max(squared))
        return (
            1000 * rows[i]["time_s"]
            if op == "peak_time"
            else 100 * squared[i] / _sum(squared)
        )
    raise ValueError(op)


def replay(recipe):
    op, rows = recipe["operation"], recipe["rows"]
    if (
        not rows
        or len(rows) != recipe["planned"]
        or stamp(rows) != recipe["rows_sha256"]
    ):
        raise ValueError("Incomplete cost records")
    if op.startswith("window_"):
        return _window(rows, op.removeprefix("window_"))
    if op in ("abort_s", "abort_min"):
        [r] = rows
        minutes, seconds = divmod(round(r["wall_seconds"]), 60)
        return seconds if op == "abort_s" else minutes
    if op == "duration_white":
        return f"{sum(r['reason_1'] is None and r['reason_2'] is None for r in rows)}/{len(rows)}"
    if op == "zoom":
        vals = []
        for r in rows:
            a, b, c, d = (r[f"term{i}"] for i in range(1, 5))
            if None not in (a, b, c, d):
                vals.append(abs((a - b) - (c - d)) <= 0.25)
        return f"{sum(vals)}/{len(vals)}"
    if len({r["package_id"] for r in rows}) != len(rows):
        raise ValueError("Repeated execution in cost group")
    selected = sum(r["reason"] is None for r in rows)
    if op == "selected":
        return selected
    if op == "planned":
        return len(rows)
    if op == "ratio":
        return f"{selected}/{len(rows)}"
    if op == "failed":
        return len(rows) - selected
    if op == "starts":
        return sum(r["search_calls"] for r in rows)
    if op == "worker_h":
        return _hours(rows)
    if op == "cpu_h":
        return (
            _sum(r[k] for r in rows for k in ("cpu_user_seconds", "cpu_system_seconds"))
            / 3600
        )
    if op == "calls":
        return sum(r["callback_calls_during_fit"] for r in rows) / 1e9
    if op == "change":
        short, long = ([r for r in rows if r["ms"] == ms] for ms in (25, 50))
        if {r["case_id"] for r in short} != {r["case_id"] for r in long}:
            raise ValueError("Missing window partner")
        return 100 * (_hours(long) / _hours(short) - 1)
    if op == "missing":
        [r] = rows
        if not r["reason"]:
            raise ValueError("Expected failed selection")
        return r["block"]
    raise ValueError(op)


def _window_metrics(reg, record):
    data = reg.book.datasets
    main = {r["case_id"]: r for r in data["window_blocks"] if r["grid"] == "main"}
    for grid in ("main", "training", "support", "endpoints"):
        rows = []
        for r in data["window_blocks"]:
            if r["grid"] != grid:
                continue
            ref = main[r["case_id"]]
            short, long = r["short_use"], r["long_use"]
            if (reg.uses[short]["L25"], reg.uses[long]["L25"]) != (
                ref["short"],
                ref["long"],
            ):
                raise ValueError("Mismatched window pair")
            rows.append(
                dict(
                    r,
                    main_short=ref["short"],
                    main_long=ref["long"],
                    **reg.link(short, long),
                )
            )
        if grid != "main":
            record("window_flip_" + grid, rows)
        else:
            record("window_complete", rows)
            record("window_long_only", rows)
            record("window_two_share", [r for r in rows if r["group"] == "200.AR1"])
            for i in (15, 16):
                record(
                    f"window_delta_points_{i}",
                    [r for r in rows if r["group"] == "250.AR1" and r["block"] == i],
                )
    extended = [
        dict(r, **reg.link(main[r["case_id"]]["long_use"]))
        for r in data["window_extended"]
    ]
    for k in ("available_long", "above_max_late", "above_max_measured"):
        record("window_" + k, extended)
    for ms in (25, 50):
        slot = "short_use" if ms == 25 else "long_use"
        rows = [
            dict(r, **reg.link(main[r["case_id"]][slot]))
            for r in data["window_peak"]
            if r["search_ms"] == ms
        ]
        record(f"window_peak_share_{ms}", rows)
        if ms == 25:
            record("window_peak_time", rows)


def add(book, recipes):
    reg = Registry(book)

    def record(key, rows, op=None):
        if key in recipes:
            raise ValueError("Duplicate cost control " + key)
        m = book.metrics[key]
        if "reused" in rows[0]:
            fields = (
                "use_id",
                "package_id",
                "source_path",
                "case_id",
                "level",
                "method",
                "ms",
                "block",
                "reused",
                "reason",
                "series",
            )
            columns = fields + {
                "worker_h": ("worker_wall_seconds",),
                "change": ("worker_wall_seconds",),
                "cpu_h": ("cpu_user_seconds", "cpu_system_seconds"),
                "calls": ("callback_calls_during_fit",),
                "starts": ("search_calls",),
                "missing": ("status", "package_sha256"),
            }.get(op, ("status",))
            rows = [{k: r[k] for k in columns} for r in rows]
        recipe = {
            "rows": rows,
            "planned": len(rows),
            "rows_sha256": stamp(rows),
            "engine": "cost",
            "operation": op or key,
            "function": "thesis_export.cost_checks.replay",
            "rule": m["rule"],
            "level": GROUP,
            "series": "window"
            if key.startswith("window_")
            else rows[0].get("series", "main"),
            "check": ACCOUNTING
            if op in ("worker_h", "cpu_h", "change", "calls", "starts")
            else "Aus den verknüpften Einzelzeilen getrennt auszählen oder nachrechnen. Die Ausfallursache bleibt beim Ursprungspaket. Keine Hochrechnung.",
        }
        recipe["result"] = replay(recipe)
        if recipe["result"] != m["value"]:
            raise ValueError(f"{key} · {recipe['result']} vs {m['value']}")
        recipes[key] = recipe

    groups = defaultdict(list)
    for r in _executions(reg):
        series = r["series"]
        if series == "window":
            ms = r["ms"]
            groups["window"].append(r)
            groups[ms].append(r)
            if r["reason"]:
                record(f"window_missing_{ms}_{r['block']}", [r], "missing")
        if series not in ("matrix", "main"):
            continue
        k = "crosscheck.missing." + r["use_id"]
        if r["reason"] and k in book.metrics:
            record(k, [r], "missing")
        if series == "main" and r["hz"] != 250:
            continue
        name = SPECIAL if series == "main" else series
        if name == SPECIAL and r["sigma"] != 0.05:
            raise ValueError("Wrong special level")
        groups[name].append(r)
        if r["reason"]:
            groups[name + " · Ausfälle"].append(r)
        groups[name, r["noise"]].append(r)
        groups[f"{name} · {r['method']} · {r['ms']} ms"].append(r)
    for name, prefix in [("matrix", "matrix"), (SPECIAL, "separate")]:
        for model in ("ar1", "white"):
            record(f"{prefix}.{model}.selected", groups[name, model], "ratio")
        for col in ("planned", "selected", "failed", "worker_h", "cpu_h", "starts"):
            if name == SPECIAL and col == "starts":
                continue
            record(f"effort.{name}.{col}", groups[name], col)
        for col in ("worker_h", "cpu_h"):
            group = name + " · Ausfälle"
            record(f"effort.{group}.{col}", groups[group], col)
    for arm in ("K", "O", "E64", "E512", "E4096"):
        name = f"matrix · {arm} · 25 ms"
        record(f"effort.{name}.failed", groups[name], "failed")
        if arm in ("O", "E64", "E4096"):
            record(f"effort.{name}.worker_h", groups[name], "worker_h")
    for ms in (25, 50):
        for k, op in [
            ("starts", "starts"),
            ("wall", "worker_h"),
            ("cpu", "cpu_h"),
            ("calls", "calls"),
        ]:
            record(f"window_{k}_{ms}", groups[ms], op)
    record("window_wall_change", groups["window"], "change")
    for unit in ("s", "min"):
        record(
            "crosscheck.abort_" + unit,
            [
                r
                for r in book.datasets["timings"]
                if r["event"] == "original_aborted_case_call" and r["run"] == "main"
            ],
            "abort_" + unit,
        )
    white = []
    zoom = []
    for r in book.datasets["synthetic_pairs"]:
        if r["hz"] != 250:
            continue
        if (r["model"], r["level"], r["contrast"]) == ("white", "sigma", "E4096-E64"):
            ids = (r["use_id_1"], r["use_id_2"])
            white.append(
                dict(
                    r,
                    **reg.link(*ids),
                    reason_1=reg.uses[ids[0]]["reason"],
                    reason_2=reg.uses[ids[1]]["reason"],
                )
            )
        if (r["model"], r["level"], r["contrast"]) == ("ar1", "both", "I"):
            zoom.append(dict(r, **reg.link(*(r[f"use_id_{i}"] for i in range(1, 5)))))
    record("crosscheck.duration_white", white, "duration_white")
    record("crosscheck.zoom_250", zoom, "zoom")
    _window_metrics(reg, record)
