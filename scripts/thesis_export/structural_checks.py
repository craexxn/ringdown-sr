"""Rebind window-domain counts, matching ordered trees and selected N103 grids."""

import csv
import gzip
import json
import math
from collections import Counter, defaultdict
from fractions import Fraction

from verify_hanford_metrics import axes
from verify_window_rank import ref_bounds

from ringdown_sr import assessment_sources as sources

from .ledger import index, stamp

_GRID = {"training": "L_train", "main": "L25", "support": "L_support"}
_DOMAIN = {
    "defined": "defined_everywhere",
    "nonremovable": "nonremovable_singularities",
    "open": "unresolved",
}
_PATTERN = "Digitaler Beleg in digital/pattern_check.csv. Zahlen im Originalbaum ersetzen, Reihenfolge und Operatoren erhalten. Wiederholte Bäume nach erster use_id sortieren, dann Vorkommen nummerieren. "
_NORM = "Je Raster den euklidischen Betrag von prediction − truth durch den Betrag von truth teilen, zuletzt mit 100 multiplizieren. Die verknüpfte Punktdatei enthält jede Zeit in Sekunden. Summen der Quadrate zur Handkontrolle, Normen mit math.hypot."


def _witness(w, end_ms):
    if w["status"] == "unresolved":
        return False
    if w["status"] != "proven_zero":
        raise ValueError("Unbekannter Nennerbefund")
    a, b = ref_bounds(w["time_s"])
    l1, l2 = ref_bounds(w["left"])
    r1, r2 = ref_bounds(w["right"])
    if not (
        0 <= a < b <= Fraction(end_ms, 1000)
        and l1 <= l2
        and r1 <= r2
        and (l2 < 0 < r1 or r2 < 0 < l1)
    ):
        raise ValueError("Kein belegter Vorzeichenwechsel im Prüfbereich")
    return True


def _indicator(r, op):
    if r["reason"]:
        if r["domain"] is not None or r["witness"] is not None:
            raise ValueError("Nachweis ohne Auswahl")
        return None
    state = r["domain"]
    if state not in _DOMAIN.values():
        raise ValueError("Unbekannter Definitionsbereich")
    proved = _witness(r["witness"], r["end_ms"])
    if op == "confirmed":
        return int(state == "unresolved" and proved)
    return int(op == "n" or state == _DOMAIN[op])


def replay(recipe):
    rows = recipe["rows"]
    if (
        not rows
        or len(rows) != recipe["planned"]
        or stamp(rows) != recipe["rows_sha256"]
    ):
        raise ValueError("Fehlende oder geänderte Fallbelege")
    index(rows, "use_id")
    op = recipe["operation"]
    if op.startswith("count."):
        return _aggregate(rows, op[6:])
    if op.startswith("domain."):
        counts = [_indicator(r, op.split(".")[1]) for r in rows]
        return sum(x for x in counts if x is not None)
    if op == "relative_pct":
        (row,) = rows
        return 100 * (row["error_norm"] / row["truth_norm"])
    if op.startswith("field."):
        (row,) = rows
        return row[op.split(".")[1]]
    raise ValueError(op)


def _put(book, recipes, key, op, rows, rule, level):
    rec = {
        "engine": "structural",
        "operation": op,
        "series": "window" if op.startswith("domain.") else "matrix",
        "function": "thesis_export.structural_checks.replay",
        "rule": rule,
        "level": level,
        "rows": rows,
        "planned": len(rows),
        "rows_sha256": stamp(rows),
        "check": "Fallkennungen und Belege in digital/uses.csv über use_id, Originalbäume in digital/formulas.json über package_id.",
    }
    rec["result"] = replay(rec)
    if key in recipes or rec["result"] != book.metrics[key]["value"]:
        raise ValueError("Doppelter oder widersprüchlicher Kontrollwert " + key)
    recipes[key] = rec


def _identity(u):
    return {
        k: u[k]
        for k in (
            "use_id",
            "package_id",
            "source_path",
            "case_id",
            "tree_sha256",
            "reason",
        )
    }


def _windows(book, recipes, uses, structure):
    proofs = book.datasets["window_proofs"]
    pairs = {(r["case_id"], r["search_ms"], r["end_ms"]): r for r in proofs}
    if len(pairs) != len(proofs):
        raise ValueError("Doppelter Bereichsnachweis")
    for ms, end in ((25, 25), (50, 25), (50, 50)):
        rows = []
        for u in uses:
            if u["series"] != "window" or u["ms"] != ms:
                continue
            row = {
                **_identity(u),
                "search_ms": ms,
                "end_ms": end,
                "domain": None,
                "witness": None,
                "evidence": "digital/window_proofs.csv",
            }
            if not u["reason"]:
                p = pairs.pop((u["case_id"], ms, end), None)
                if p is None:
                    raise ValueError("Fehlender Bereichsnachweis " + u["use_id"])
                old = structure[u["use_id"]][
                    "original_domain" if end == 25 else "original_domain_full"
                ]
                w = json.loads(p["denominator_witness"])
                if (old, u["tree_sha256"], w["status"]) != (
                    p["original_domain"],
                    p["tree_sha256"],
                    p["denominator"],
                ):
                    raise ValueError("Bereichsnachweis falsch zugeordnet")
                row.update(domain=old, witness=w)
            rows.append(row)
        for col in ("n", *_DOMAIN, "confirmed"):
            key = f"window_domain.{ms} / 0–{end}.{col}"
            terms = [dict(r, value=_indicator(r, col)) for r in rows]
            _put(
                book,
                recipes,
                key,
                "domain." + col,
                terms,
                book.metrics[key]["rule"]
                + " Spalte value summieren. Ohne Formelauswahl bleibt der Beitrag leer. Prüfgrenzen in s als exakte Brüche.",
                "Neu gezählt aus Einzelbefunden mit Kontrolle der Intervallgrenzen und Vorzeichen",
            )
    if pairs:
        raise ValueError("Überzählige Bereichsnachweise")


def _mask(node):
    if node["kind"] == "constant":
        return {"kind": "constant", "value": "*"}
    if node["kind"] == "variable":
        return node
    return dict(node, children=[_mask(child) for child in node["children"]])


def _patterns(book, matrix, structure):
    formulas = index(book.datasets["formulas"], "package_id")
    rows = []
    groups = defaultdict(list)
    for u in sorted(matrix, key=lambda u: u["use_id"]):
        formula = formulas[u["package_id"]]
        tree = formula["tree"]
        schema = structure[u["use_id"]]["descriptor"]
        row = {**_identity(u), "pattern": None, "occurrences": 0, "match": None}
        rows.append(row)
        if tree is None and schema is None and u["reason"]:
            continue
        if tree is None or schema is None or u["reason"]:
            raise ValueError("Fehlender oder überzähliger Strukturbeleg")
        shape = _mask(tree)
        sha = sources.sha256(sources.json_bytes(tree))
        if sha != u["tree_sha256"] or shape != json.loads(schema):
            raise ValueError("Struktur weicht vom Originalbaum ab")
        row["pattern"] = stamp(shape)
        groups[json.dumps(shape, sort_keys=True)].append(row)
    next_letter = 0
    for group in groups.values():
        for j, r in enumerate(group, 1):
            r["occurrences"] = len(group)
            if len(group) > 1:
                r["match"] = f"{chr(65 + next_letter)}.{j}"
        next_letter += int(len(group) > 1)
    book.data(
        "pattern_check",
        rows,
        _PATTERN
        + " Musterkennung aus dem normalisierten Baum mit ledger.stamp. Ohne Auswahl keine Gruppenzuordnung.",
    )
    return [r for r in rows if r["match"]]


def _norms(root, u):
    times = axes(103)
    grids = {g: [] for g in _GRID}
    with gzip.open(root / u["points"], "rt", encoding="utf-8", newline="") as stream:
        for r in csv.DictReader(stream):
            grid = r["grid"]
            if grid == "endpoints":
                continue
            points = grids[grid]
            i = len(points)
            if (
                r["package_sha256"] != u["package_sha256"]
                or i >= len(times[grid])
                or int(r["index_zero_based"]) != i
                or float(r["time_s"]) != times[grid][i]
            ):
                raise ValueError("Fall oder Zeitraster der Punktdatei abweichend")
            points.append((float(r["prediction"]), float(r["truth"])))
    norms = {}
    for grid, points in grids.items():
        if len(points) != len(times[grid]):
            raise ValueError("Unvollständiges Prüfraster")
        errors = [p - y for p, y in points]
        truth = [y for _, y in points]
        a, b = math.hypot(*errors), math.hypot(*truth)
        if a / b != u[_GRID[grid]]:
            raise ValueError("Rasterfehler abweichend " + u["use_id"])
        norms[grid] = {
            "points": u["points"],
            "n": len(points),
            "grid": grid,
            "sum_error_squared": math.fsum(e * e for e in errors),
            "sum_truth_squared": math.fsum(y * y for y in truth),
            "error_norm": a,
            "truth_norm": b,
            "value": 100 * (a / b),
        }
    return norms


def _grids(book, recipes, use, base, fields, rule):
    norms = _norms(book.root, use)
    for col, grid in fields.items():
        key = base + "." + col
        _put(
            book,
            recipes,
            key,
            "relative_pct",
            [{**_identity(use), **norms[grid]}],
            rule + _NORM,
            "Grundgröße aus Vorhersagen und Referenzen",
        )


def add(book, recipes):
    uses = index(book.datasets["uses"], "use_id")
    structure = index(book.datasets["structure"], "use_id")
    _windows(book, recipes, uses.values(), structure)
    matrix = [u for u in uses.values() if u["series"] == "matrix"]
    _summaries(book, recipes, uses, structure)
    for row in _patterns(book, matrix, structure):
        u = uses[row["use_id"]]
        base = "shared_patterns." + row["match"]
        fields = {
            "block": u["block"],
            "hz": u["hz"],
            "arm": u["method"],
            "noise": {"ar1": "AR(1)", "white": "Weiß"}[u["noise"]],
            "level": {"reference": "Rref", "higher_noise": "Rref/4"}[u["level"]],
        }
        for k, v in fields.items():
            _put(
                book,
                recipes,
                base + "." + k,
                "field." + k,
                [dict(row, **fields, value=v)],
                _PATTERN + " Versuchsparameter über use_id zuordnen.",
                "Geordnete Struktur direkt aus dem Originalbaum neu ermittelt",
            )
        _grids(
            book,
            recipes,
            u,
            base,
            {"measurement_pct": "training", "grid_pct": "main"},
            _PATTERN,
        )
    paired = defaultdict(dict)
    for u in matrix:
        if (u["hz"], u["noise"], u["level"]) == (200, "ar1", "reference") and u[
            "method"
        ] in {"E64", "E4096"}:
            slot = paired[u["case_id"]]
            if u["method"] in slot:
                raise ValueError("Doppelter Paarbeleg")
            slot[u["method"]] = u
    if any(len(p) != 2 for p in paired.values()):
        raise ValueError("Unvollständiger Paarplan")
    diffs = {
        k: p["E4096"]["L25"] - p["E64"]["L25"]
        for k, p in paired.items()
        if len(p) == 2 and all(u["L25"] is not None for u in p.values())
    }
    for select in (min, max):
        for u in paired[select(diffs, key=diffs.get)].values():
            base = f"example_grids.{u['block']}.{u['method']}"
            _grids(
                book,
                recipes,
                u,
                base,
                {g: g for g in _GRID},
                "Nachträglich ausgewähltes Extrem der Differenz E4096 − E64 auf main bei 200 Hz, AR(1) und Referenzpegel. ",
            )
    for key, m in book.metrics.items():
        if (
            m["table"] in {"shared_patterns", "example_grids", "window_domain"}
            and key not in recipes
        ):
            raise ValueError("Fehlender Kontrollwert " + key)


def _aggregate(rows, op):
    if op == "sum":
        return sum(r["value"] for r in rows)
    counts = Counter(r["pattern"] for r in rows if r["pattern"])
    if op == "distinct":
        return len(counts)
    if op == "twice":
        return sum(n == 2 for n in counts.values())
    if op == "additional":
        common = {r["pattern"] for r in rows if r["group"].startswith("Erg.")}
        return len(counts.keys() - common)
    if op == "pct":
        return 100 * max(counts.values()) / len(rows) if counts else None
    groups = defaultdict(list)
    for r in rows:
        groups[r["group"]].append(r["pattern"])
    if op == "unique":
        return sum(
            len(set(g) - {None}) == len(g) - g.count(None) for g in groups.values()
        )
    if op.startswith("groups_"):
        return sum(len(set(g) - {None}) == int(op[7:]) for g in groups.values())
    raise ValueError(op)


def _summaries(book, recipes, uses, structure):
    def register(key, rows, op="sum"):
        rule = book.metrics[key]["rule"]
        if op == "sum":
            rule += " Die Beiträge in value summieren. Einzelfunde über use_id in digital/structure.csv prüfen."
        else:
            rule += " Leere Muster ausschließen. Bei Anteilen alle geplanten Fälle im Nenner belassen. Musterkennung aus dem geordneten Baum mit Konstantenplatzhaltern."
        _put(
            book,
            recipes,
            key,
            "count." + op,
            rows,
            rule,
            "Neu aggregiert aus Einzelbefunden",
        )
        if all(r["use_id"].startswith("main.") for r in rows):
            recipes[key]["series"] = "main"

    formulas = index(book.datasets["formulas"], "package_id")
    patterns = defaultdict(list)
    groups = defaultdict(list)
    ranks = defaultdict(list)
    for uid, u in uses.items():
        common = u["series"] == "matrix"
        if not common and not (u["series"] == "main" and u["hz"] == 250):
            continue
        s = structure[uid]
        code = "Erg" if common else "002"
        noise = {"ar1": "AR(1)", "white": "weiß"}[u["noise"]]
        gid = f"{u['hz']}.{noise}.{s['level']}.{u['method']}"
        name = f"{code}.{gid}.{u['ms']}"
        tree = formulas[u["package_id"]]["tree"]
        shape = _mask(tree) if tree else None
        if shape != (json.loads(s["descriptor"]) if s["descriptor"] else None):
            raise ValueError("Musterbeleg abweichend " + uid)
        patterns[code].append(
            {"use_id": uid, "group": name, "pattern": stamp(shape) if shape else None}
        )
        excluded = False
        if s["determinant_256"]:
            lo, hi = ref_bounds(json.loads(s["determinant_256"]))
            excluded = lo <= hi and (hi < 0 or lo > 0)
        if excluded != (s["posthoc_rank"] == "excluded"):
            raise ValueError("Determinantenintervall abweichend " + uid)
        ranks[code].append(
            {
                "use_id": uid,
                "available": bool(tree),
                "excluded": excluded,
                "family": s["original_family"],
                "reason": s["original_reason"],
            }
        )
        if common:
            groups[gid].append({"use_id": uid, "domain": s["original_domain"]})

    for code, sub in patterns.items():
        split = defaultdict(list)
        for row in sub:
            split[row["group"]].append(row)
        for name, rows in split.items():
            for col in ("distinct", "pct"):
                register(f"patterns.{name}.{col}", rows, col)
        suffix = "matrix" if code == "Erg" else "special"
        register("patterns_unique_" + suffix, sub, "unique")
        label = "Gemeinsame Pegel" if code == "Erg" else "Gesonderter Pegel"
        for col in ("available", "excluded", "initially_open"):
            values = [
                dict(
                    r,
                    value=int(
                        r[col]
                        if col != "initially_open"
                        else r["family"] == "unresolved" and r["excluded"]
                    ),
                )
                for r in ranks[code]
            ]
            register(f"family_rank.{label}.{col}", values)
    for op in ("distinct", "twice", "groups_10", "groups_28", "groups_29", "groups_30"):
        register("patterns_" + op, patterns["Erg"], op)
    register("patterns_additional", patterns["Erg"] + patterns["002"], "additional")
    for gid, rows in groups.items():
        for col in ("valid", "planned"):
            register(
                f"group_domains.{gid}.{col}",
                [
                    dict(
                        r,
                        value=int(
                            col == "planned" or r["domain"] == "defined_everywhere"
                        ),
                    )
                    for r in rows
                ],
            )
    register(
        "domain_unresolved",
        [
            dict(r, value=int(r["domain"] == "unresolved"))
            for rows in groups.values()
            for r in rows
        ],
    )
    for reason in ("nonaffine_argument", "trigonometric_product_not_supported"):
        register(
            "family_" + reason,
            [
                dict(
                    r, value=int(r["family"] == "unresolved" and r["reason"] == reason)
                )
                for r in ranks["Erg"]
            ],
        )
    register(
        "direct_term_count",
        [
            {
                "use_id": r["use_id"],
                "terms": r["direct_terms"],
                "value": int(bool(r["direct_terms"])),
            }
            for r in structure.values()
            if r["series"] == "matrix"
        ],
    )
