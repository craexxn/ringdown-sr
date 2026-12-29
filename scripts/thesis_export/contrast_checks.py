"""Reconcile prose contrasts with block operands, independently of paired._text."""

import csv
import gzip
import math
from collections import defaultdict
from fractions import Fraction
from statistics import median

from verify_window_metrics import Comparisons

from .ledger import stamp
from .operands import GROUP, POINTS, Registry

REF, HIGH = "reference", "higher_noise"
DURATIONS = (64, 512, 4096)


def replay(recipe):
    rows = recipe["rows"]
    if (
        not rows
        or len(rows) != recipe["planned"]
        or stamp(rows) != recipe["rows_sha256"]
    ):
        raise ValueError("Incomplete contrast")
    for row in rows:
        if "I" in row:
            differences = []
            for level in (REF, HIGH):
                large, small = (row[f"{level}_E{s}"] for s in (4096, 64))
                differences.append(None if None in (large, small) else large - small)
            ref, high = differences
            delta = None if None in differences else high - ref
            if (ref, high, delta) != (row[REF], row[HIGH], row["I"]):
                raise ValueError("Reversed duration or level")
        if "delta" in row:
            x, y = row["left"], row["right"]
            if row["delta"] != (None if None in (x, y) else x - y):
                raise ValueError("Reversed comparison")
    vals = [r["value"] for r in rows if r["value"] is not None]
    op = recipe["operation"]
    if op.startswith("tree."):
        [r] = rows
        field = op.removeprefix("tree.")
        tree = r["tree"]
        if field in ("frequency", "alias"):
            freq = _frequency(tree)
            fs = r["sampling_hz"]
            return freq if field == "frequency" else abs(freq - fs * round(freq / fs))
        if field in ("root", "delay"):
            root = _root(tree)
            if r["next_time"] <= root:
                raise ValueError("Time not after singularity")
            return root * 1000 if field == "root" else r["next_time"] - root
        if tree["operator"] != "/":
            raise ValueError("Expected division")
        return {
            "numerator": _scalar(tree["children"][0], r["time_s"]),
            "denominator": _scalar(tree["children"][1], r["time_s"]),
            "share": 100 * (r["error"] / r["error_norm"]) ** 2,
            "time": 1000 * r["time_s"],
        }[field]
    if op == "sum":
        return (
            float(sum(map(Fraction, vals)))
            if any(isinstance(v, float) for v in vals)
            else sum(vals)
        )
    if op == "one" and len(rows) == len(vals) == 1:
        return vals[0]
    if op == "fraction":
        return f"{sum(vals)}/{len(vals)}"
    if op == "mean":
        return float(sum(map(Fraction, vals)) / len(vals))
    if op == "median":
        return median(vals)
    if op == "percent":
        return median(vals) * 100
    if op == "max":
        return max(vals)
    if op == "min":
        return min(vals)
    if op == "norm":
        [r] = rows
        direct = math.sqrt(r["sum_scaled"] / r["truth_sum"]) * r["scale"]
        Comparisons()(r["grid"], direct, r["archived"])
        return r["archived"] * r["multiplier"]
    raise ValueError(op)


def _entry(book, recipes, key, rows, op="sum", level=POINTS):
    if key in recipes:
        raise ValueError("Overlapping contrast " + key)
    metric = book.metrics[key]
    recipe = {
        "rows": rows,
        "planned": len(rows),
        "operation": op,
        "series": "window" if key.startswith("window_") else "matrix",
        "engine": "contrast",
        "rows_sha256": stamp(rows),
        "level": level,
        "rule": metric["rule"],
        "function": "thesis_export.contrast_checks.replay",
        "check": (
            "Skalierte Quadratsummen aus der verlinkten Punktdatei. Kontrolle gegen den Archivwert mit 256 × ulp(1) × max(1, |a|, |b|). Für die Darstellung den unveränderten Archivwert skalieren."
            if op == "norm"
            else "Einzelzeilen mit Originalwerten, getrennt nach Block. Leerer Wert geht nicht in den Nenner ein. Rechenregel in contrast_checks.py. Exakter Abgleich des Ergebnisses."
        ),
    }
    recipe["result"] = replay(recipe)
    if op.startswith("tree.") and rows[0]["value"] != recipe["result"]:
        raise ValueError("Wrong single-point example")
    if recipe["result"] != metric["value"]:
        raise ValueError(f"{key} · {recipe['result']} vs {metric['value']}")
    recipes[key] = recipe


def _joint(methods, condition):
    if None in methods.values():
        return None
    d = [methods[k] - methods["O"] for k in ("E64", "E512", "E4096")]
    if condition == "all":
        return int(max(d) < 0)
    if condition == "some":
        return int(1 <= sum(v < 0 for v in d) <= 2)
    if condition == "none":
        return int(min(d) > 0)
    raise ValueError(condition)


def _text(reg, emit):
    groups = defaultdict(dict)
    for u in reg.uses.values():
        if u["series"] == "matrix":
            group = groups[u["hz"], u["noise"], u["block"]]
            slot = u["level"], u["method"]
            if slot in group:
                raise ValueError("Repeated block arm")
            group[slot] = u

    def select(hz, noise, *slots):
        for (f, n, b), group in groups.items():
            if (f, n) != (hz, noise):
                continue
            entries = [group[s] for s in slots]
            if len({u["case_id"] for u in entries}) != 1 or len(
                {u["package_id"] for u in entries}
            ) != len(slots):
                raise ValueError("Mismatched block or repeated package")
            yield (
                dict(
                    case_id=entries[0]["case_id"],
                    block=b,
                    reason=[r["reason"] for r in entries if r["reason"]],
                    **reg.link(*(r["use_id"] for r in entries)),
                ),
                [r["L25"] for r in entries],
            )

    def syn(k, rows, op):
        emit("synthetic." + k, rows, op)

    for hz, noise in [(200, "ar1"), (250, "ar1"), (250, "white")]:
        rows = []
        for r, (a, b, c, d) in select(
            hz, noise, (REF, "E4096"), (REF, "E64"), (HIGH, "E4096"), (HIGH, "E64")
        ):
            ref = a - b if None not in (a, b) else None
            high = c - d if None not in (c, d) else None
            inter = high - ref if None not in (ref, high) else None
            rows.append(
                dict(
                    r,
                    reference_E4096=a,
                    reference_E64=b,
                    higher_noise_E4096=c,
                    higher_noise_E64=d,
                    reference=ref,
                    higher_noise=high,
                    I=inter,
                )
            )
        for r in rows:
            prefix = f"shift.{hz}.{noise}.{r['block']}."
            for field in (REF, HIGH, "I"):
                if "synthetic." + prefix + field in reg.book.metrics:
                    syn(prefix + field, [dict(r, value=r[field])], "one")
        if noise == "white":
            continue
        for lev in (REF, HIGH):
            prefix = f"intersection.{hz}.{lev}."
            if hz == 200:
                syn(
                    prefix + "mean",
                    [
                        dict(r, value=r[lev] if r["I"] is not None else None)
                        for r in rows
                    ],
                    "mean",
                )
            syn(
                prefix + "negative",
                [
                    dict(r, value=int(r[lev] < 0) if r["I"] is not None else None)
                    for r in rows
                ],
                "fraction",
            )
            arms = ("O", "E64", "E512", "E4096")
            for condition in ("all", "none", "some"):
                k = f"joint.{hz}.{lev}.{condition}"
                if "synthetic." + k not in reg.book.metrics:
                    continue
                data = []
                for r, vals in select(hz, noise, *[(lev, arm) for arm in arms]):
                    methods = dict(zip(arms, vals, strict=True))
                    data.append(dict(r, **methods, value=_joint(methods, condition)))
                syn(k, data, "fraction")
        for code, fn in [
            ("new", lambda a, b: a >= 0 > b),
            ("never", lambda a, b: min(a, b) > 0),
            ("both", lambda a, b: max(a, b) < 0),
        ]:
            syn(
                f"shift.{hz}.{code}",
                [
                    dict(
                        r,
                        value=int(fn(r[REF], r[HIGH]))
                        if r["I"] is not None and r["I"] < 0
                        else None,
                    )
                    for r in rows
                ],
                "fraction",
            )
    for arm in ("K", "O"):
        syn(
            "ref_median." + arm,
            [dict(r, value=v) for r, (v,) in select(200, "ar1", (REF, arm))],
            "percent",
        )
    for hz, noise, lev, a, b in [
        (200, "ar1", REF, "K", "O"),
        (200, "white", REF, "K", "O"),
        (250, "white", REF, "K", "O"),
        (250, "ar1", HIGH, "E4096", "K"),
        (250, "ar1", REF, "E4096", "O"),
    ]:
        rows = [
            dict(r, left=x, right=y, delta=x - y if None not in (x, y) else None)
            for r, (x, y) in select(hz, noise, (lev, a), (lev, b))
        ]
        if hz == 200 and noise == "ar1":
            for k, fn in [("positive", lambda d: d > 0), ("equal", lambda d: d == 0)]:
                syn(
                    "ref_known." + k,
                    [
                        dict(
                            r,
                            value=int(fn(r["delta"]))
                            if r["delta"] is not None
                            else None,
                        )
                        for r in rows
                    ],
                    "sum",
                )
        elif noise == "white" or lev == HIGH:
            syn(
                f"reference.{hz}.{lev}.{a}-{b}",
                [dict(r, value=r["delta"]) for r in rows],
                "median" if noise == "white" else "mean",
            )
            if lev == HIGH:
                syn(
                    "extreme_k",
                    [dict(r, value=r["delta"]) for r in rows if r["block"] == 22],
                    "one",
                )
        else:
            for k in ("above", "remaining"):
                syn(
                    "sum." + k,
                    [
                        dict(
                            r,
                            value=r["delta"]
                            if r["delta"] is not None
                            and (r["delta"] > 1.24) == (k == "above")
                            else None,
                        )
                        for r in rows
                    ],
                    "sum",
                )


def _covariance(reg, emit):
    uses = {
        (r["case_id"], r["level"], r["method"]): r
        for r in reg.uses.values()
        if r["series"] == "matrix"
    }
    grouped = defaultdict(dict)
    source = []
    for r in reg.book.datasets["covariance_checks"]:
        if r["series"] != "matrix":
            continue
        cid, lev, s = r["case_id"], r["level"], r["duration_s"]
        u = uses[cid, lev, f"E{s}"]
        if u["package_sha256"] != r["package_sha256"] or (lev, s) in grouped[cid]:
            raise ValueError("Mismatched covariance arm")
        source.append(
            dict(
                case_id=cid,
                duration_s=s,
                level=lev,
                status=r["package_status"],
                **reg.link(u["use_id"]),
            )
        )
        grouped[cid][lev, s] = dict(r, uid=u["use_id"])

    def cov(k, rows, op="sum"):
        emit("covariance." + k, rows, op, GROUP)

    cov("all", [dict(r, value=1) for r in source])
    cov("failed", [dict(r, value=int(r["status"] != "success")) for r in source])
    rows = []
    for cid, g in grouped.items():
        row = dict(
            case_id=cid,
            model=g[REF, 64]["model"],
            hz=g[REF, 64]["hz"],
            block=g[REF, 64]["block"],
            **reg.link(
                *(g[level, s]["uid"] for level in (REF, HIGH) for s in DURATIONS)
            ),
        )
        for s in DURATIONS:
            for field in ("alpha", "relative_frobenius", "control_score"):
                row[f"{field}_{s}"] = g[REF, s][field]
            for field in ("alpha", "relative_frobenius"):
                row[f"high_{field}_{s}"] = g[HIGH, s][field]
        rows.append(row)
    cov(
        "matching",
        [
            dict(
                r,
                value=sum(
                    all(
                        r[f"{k}_{s}"] == r[f"high_{k}_{s}"]
                        for k in ("alpha", "relative_frobenius")
                    )
                    for s in DURATIONS
                ),
            )
            for r in rows
        ],
    )
    for model, label in [("ar1", "AR(1)"), ("white", "Weiß")]:
        data = [r for r in rows if r["model"] == model]

        def vals(r):
            return [r[f"relative_frobenius_{s}"] for s in DURATIONS]

        for hz in ("all", 200, 250):
            cov(
                f"{model}.{hz}.decreasing",
                [
                    dict(r, value=int(x > y > z))
                    for r in data
                    if hz in ("all", r["hz"])
                    for x, y, z in [vals(r)]
                ],
            )
        for a, b in [(64, 512), (512, 4096), (64, 4096)]:
            for field in ("relative_frobenius", "control_score", "alpha", "same_alpha"):
                k = f"check.{label}.{a}→{b}.{field}"
                if "covariance." + k not in reg.book.metrics:
                    continue
                col = field.removeprefix("same_")
                cov(
                    k,
                    [
                        dict(r, value=int(x == y if field == "same_alpha" else y < x))
                        for r in data
                        for x, y in [(r[f"{col}_{a}"], r[f"{col}_{b}"])]
                    ],
                )
        if model == "ar1":
            for s in DURATIONS:
                for op in ("min", "max"):
                    cov(
                        f"ar1.{s}.{op}",
                        [
                            dict(r, value=100 * r[f"relative_frobenius_{s}"])
                            for r in data
                        ],
                        op,
                    )
            continue
        for s in DURATIONS:
            for f, mul in [("relative_frobenius", 100), ("alpha", 1)]:
                cov(
                    f"white.example.{s}.{f}",
                    [
                        dict(r, value=mul * r[f"{f}_{s}"])
                        for r in data
                        if r["hz"] == 200 and r["block"] == 1
                    ],
                    "one",
                )
        cov(
            "white.reversal",
            [
                dict(r, value=int(x > z and (y > x or z > y)))
                for r in data
                for x, y, z in [vals(r)]
            ],
        )
        for k, fn in [("one", lambda a: a == 1), ("less", lambda a: a < 1)]:
            cov(
                "white." + k,
                [
                    dict(r, value=sum(fn(r[f"alpha_{s}"]) for s in DURATIONS))
                    for r in data
                ],
            )
        for k, fn in [
            ("all", lambda a, b: True),
            ("switched", lambda a, b: a == 1 > b),
            ("same", lambda a, b: a == b == 1),
        ]:
            cov(
                "white.increase." + k,
                [
                    dict(
                        r,
                        value=sum(
                            r[f"relative_frobenius_{x}"] < r[f"relative_frobenius_{y}"]
                            and fn(r[f"alpha_{x}"], r[f"alpha_{y}"])
                            for x, y in ((64, 512), (512, 4096))
                        ),
                    )
                    for r in data
                ],
            )


def _samples(path, grid):
    opener = gzip.open if path.suffix == ".gz" else open
    values = []
    with opener(path, "rt", encoding="utf-8") as fh:
        for record in csv.DictReader(fh):
            if record["grid"] != grid:
                continue
            if int(record["index_zero_based"]) != len(values):
                raise ValueError("Unordered grid")
            t = float(record["time_s"])
            truth = float(record["truth"])
            values.append((t, truth, float(record["prediction"]) - truth))
    if len(values) != (103 if grid == "training" else 1024):
        raise ValueError("Incomplete example")
    return tuple(zip(*values, strict=True))


def _frequency(tree):
    pending = [tree]
    while pending:
        node = pending.pop()
        pending.extend(reversed(node.get("children", [])))
        if node.get("operator") != "cos":
            continue
        phase = node["children"][0]
        if phase.get("operator") == "-" and phase["children"][1]["kind"] == "constant":
            phase = phase["children"][0]
        if phase.get("operator") == "*":
            left, right = phase["children"]
            if left["kind"] == "variable" and right["kind"] == "constant":
                return abs(float.fromhex(right["value_hex"])) / (2 * math.pi)
    raise ValueError("Missing angular frequency")


def _scalar(node, t):
    if node["kind"] == "variable":
        return t
    if node["kind"] == "constant":
        return float.fromhex(node["value_hex"])
    from operator import add, mul, sub, truediv

    f = {
        "+": add,
        "-": sub,
        "*": mul,
        "/": truediv,
        "cos": math.cos,
        "sin": math.sin,
        "exp": math.exp,
    }[node["operator"]]
    return f(*[_scalar(c, t) for c in node["children"]])


def _root(tree):
    node = tree
    for op, i in [("*", 0), ("exp", 0), ("-", 1), ("/", 1)]:
        if node["operator"] != op:
            raise ValueError("Unexpected denominator path")
        node = node["children"][i]
    slope, term = node["children"]
    if (
        node["operator"] != "*"
        or not float.fromhex(slope["value_hex"])
        or term["operator"] != "-"
        or term["children"][1]["kind"] != "variable"
    ):
        raise ValueError("Degenerate denominator")
    return float.fromhex(term["children"][0]["value_hex"])


def _details(reg, emit):
    trees = {r["package_id"]: r["tree"] for r in reg.book.datasets["formulas"]}
    windows = {
        (u["hz"], u["block"], u["noise"], u["ms"]): u
        for u in reg.uses.values()
        if u["series"] == "window"
    }
    for key, m in reg.book.metrics.items():
        if key.startswith("synthetic.detail."):
            name, field = key.removeprefix("synthetic.detail.").rsplit(".", 1)
            u = reg.uses["matrix." + name]
        elif key.startswith("window_single_"):
            _, _, hz, b, field, ms = key.split("_")
            noise = "ar1" if int(b) == 19 else "white"
            u = windows[int(hz), int(b), noise, int(ms)]
        else:
            continue
        grid = field if field in ("main", "training", "support") else "main"
        t, truth, err = _samples(reg.book.root / u["points"], grid)
        row = dict(
            **reg.link(u["use_id"]),
            points=u["points"],
            grid=grid,
            n=len(t),
            tree_sha256=u["tree_sha256"],
        )
        tree = trees[u["package_id"]]
        if field in ("main", "training", "support"):
            archived = u[
                {"main": "L25", "training": "L_train", "support": "L_support"}[grid]
            ]
            scale = max(map(abs, err)) or 1
            row.update(
                scale=scale,
                sum_scaled=math.fsum((v / scale) ** 2 for v in err),
                truth_sum=math.fsum(v * v for v in truth),
                archived=archived,
                multiplier=100 if m["unit"] == "%" else 1,
                value=archived,
            )
            emit(key, [row], "norm")
            continue
        row.update(tree=tree)
        if field in ("frequency", "alias"):
            freq = _frequency(tree)
            row.update(
                frequency=freq,
                sampling_hz=4096,
                value=freq
                if field == "frequency"
                else abs(freq - 4096 * round(freq / 4096)),
            )
        elif field in ("root", "delay"):
            root = _root(tree)
            after = min(x for x in t if x > root)
            row.update(
                root=root,
                next_time=after,
                value=root * 1000 if field == "root" else after - root,
            )
        else:
            i = max(range(len(t)), key=lambda j: abs(err[j]))
            a, b = [_scalar(c, t[i]) for c in tree["children"]]
            norm = math.hypot(*err)
            values = {
                "time": 1000 * t[i],
                "numerator": a,
                "denominator": b,
                "share": 100 * (err[i] / norm) ** 2,
            }
            row.update(
                index_zero_based=i,
                time_s=t[i],
                numerator=a,
                denominator=b,
                error=err[i],
                error_norm=norm,
                value=values[field],
            )
        emit(
            key,
            [row],
            "tree." + field,
            "Originalbaum und verknüpfte Punktdatei · Einzelrechnung",
        )


def add(book, recipes):
    registry = Registry(book)

    def emit(key, rows, op="sum", level=POINTS):
        _entry(book, recipes, key, rows, op, level)

    _text(registry, emit)
    _covariance(registry, emit)
    _details(registry, emit)
