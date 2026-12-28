"""Revision-bound, local evidence ledger. A token match never establishes meaning."""

import hashlib
import json
import re
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation, localcontext

from .book import native

FORMAT = "ringdown-sr-thesis-2"
WORDS = [
    "null",
    "eins",
    "zwei",
    "drei",
    "vier",
    "fünf",
    "sechs",
    "sieben",
    "acht",
    "neun",
    "zehn",
    "elf",
    "zwölf",
    "dreizehn",
    "vierzehn",
    "fünfzehn",
    "sechzehn",
    "siebzehn",
    "achtzehn",
    "neunzehn",
    "zwanzig",
]
TRANSLATE = str.maketrans("−⁻⁺⁰¹²³⁴⁵⁶⁷⁸⁹", "--+0123456789")
NUM = re.compile(r"([+-]?\d+(?:[.,]\d+)?)(?:(?:[×*·⋅]10\^?|[eE])([+-]?\d+))?")
PASS = {"gleich", "Rundung", "entfällt"}
TYPES = ("Text", "Tabellen", "Abbildungen", "Anhang")


def stamp(obj):
    raw = json.dumps(
        obj, sort_keys=True, ensure_ascii=False, allow_nan=False, default=native
    )
    return hashlib.sha256(raw.encode()).hexdigest()


def anchor(item):
    # Exclude layout-only PDF fields. A new DOCX always requires a new map.
    return stamp(
        {
            k: item.get(k)
            for k in (
                "kind",
                "section",
                "text",
                "printed",
                "caption",
                "headers",
                "stub",
                "row_values",
                "row",
                "col",
                "span",
                "paragraph",
                "start",
                "unit",
                "image_sha256",
                "vector_sha256",
                "part",
                "figure",
                "table",
            )
        }
    )


def index(items, key="id"):
    result = {x[key]: x for x in items}
    if len(result) != len(items) or "" in result:
        raise ValueError(f"Doppelte oder leere Kennung {key}")
    return result


def normalized(s):
    s = re.sub(r"^10([⁻⁺⁰¹²³⁴⁵⁶⁷⁸⁹]+)$", r"1e\1", str(s).strip().lower()).translate(
        TRANSLATE
    )
    s = re.sub(r"\bein(?:e|en|em|er|es)?\b", "1", s)
    s = re.sub(r"\bbeid(?:e|en|er)\b", "2", s)
    s = re.sub(r"\s+von\s+", "/", s)
    for n, word in enumerate(WORDS):
        s = re.sub(rf"\b{word}\b", str(n), s)
    return "".join(s.split())


def printed_value(item, binding):
    s = item["printed"]
    transform = binding.get("transform", "")
    if transform in ("left", "right"):
        parts = s.split("/")
        if len(parts) != 2:
            raise ValueError("Kombinationszelle nicht eindeutig")
        s = parts[int(transform == "right")].strip()
    elif transform == "footnote":
        s = re.sub("[⁰¹²³⁴⁵⁶⁷⁸⁹]+$", "", s)
    elif transform == "minus":
        if not binding.get("note") or not s.startswith(("−", "-")):
            raise ValueError("Subtraktion ohne Begründung oder Minuszeichen")
        s = s[1:]
    elif transform:
        raise ValueError(f"Unbekannte Leseregel {transform}")
    return s


def compare(value, printed, unit="", *, applicable=True):
    """Return display check and decimal difference (printed minus unrounded).

    Raw reports use decimal round-trip serialization. A unit conversion must
    be explicit in the metric, never inferred from numerical proximity.
    """
    s = normalized(printed)
    if value is None:
        return (
            "entfällt" if not applicable and s in ("–", "—", "-") else "Beleg fehlt"
        ), None
    if isinstance(value, str):
        a, b = normalized(value), s
        if re.fullmatch(r"\d+/\d+", a) and re.fullmatch(r"\d+/\d+", b):
            return (
                "gleich"
                if tuple(map(int, a.split("/"))) == tuple(map(int, b.split("/")))
                else "abweichend"
            ), None
        return (
            "gleich" if str(value).strip() == str(printed).strip() else "abweichend"
        ), None
    if isinstance(value, bool):
        raise TypeError("Bool ist kein Messwert")
    if s.endswith(("prozentpunkte", "pp", "prozentpunkten")):
        if unit not in ("pp", "Prozentpunkte", "Prozentpunkten"):
            return "Einheit prüfen", None
        s = re.sub(r"(prozentpunkten?|pp)$", "", s)
    elif s.endswith(("%", "prozent")):
        if unit not in ("%", "Prozent"):
            return "Einheit prüfen", None
        s = s.removesuffix("%").removesuffix("prozent")
    elif unit and s.endswith(unit.lower()):
        s = s[: -len(unit)]
    ratio = re.fullmatch(r"([+-]?\d+)/(\d+)", s)
    if ratio and isinstance(value, float):
        a, b = map(int, ratio.groups())
        if b == 0:
            return "abweichend", None
        return ("gleich" if a / b == value else "abweichend"), str(a / b - value)
    m = NUM.fullmatch(s)
    if not m or abs(int(m[2] or 0)) > 400:
        return "Lesart prüfen", None
    with localcontext() as ctx:
        ctx.prec = 800
        try:
            expected = Decimal(m[1].replace(",", ".")).scaleb(int(m[2] or 0))
            actual = Decimal(str(value))
            diff = str(expected - actual)
            if actual == expected:
                return "gleich", diff
            if (
                not isinstance(value, int)
                and expected != 0
                and Decimal(str(round(float(value), -expected.as_tuple().exponent)))
                == expected
            ):
                return "Rundung", diff
            return "abweichend", diff
        except InvalidOperation:
            return "Lesart prüfen", None


def area(item):
    if re.search(r"\banhang|appendix", item["section"], re.IGNORECASE):
        return "Anhang"
    if item["kind"] in ("cell", "header"):
        return "Tabellen"
    if item["kind"] in ("figure", "illustration"):
        return "Abbildungen"
    return "Text"


def category(item):
    if item.get("category"):
        return item["category"]
    if item["kind"] in {"heading", "reference", "header"}:
        return "Redaktion / Verweis"
    if item["kind"] in {"figure", "illustration"}:
        return "Bild / Rechte"
    if item["kind"] == "formula":
        return "Mathematik"
    if item.get("token") == "claim":
        return "Aussage / Interpretation"
    if re.search(
        r"et al\.|doi\.org|Literaturverzeichnis|(?:19|20)\d{2}, S\.",
        item["text"],
        re.IGNORECASE,
    ):
        return "Literatur prüfen"
    if re.search(
        r"\b(?:worker|cpu|julia|python|tests|stunden)\b", item["text"], re.IGNORECASE
    ):
        return "Software / Aufwand prüfen"
    return "Einordnung offen"


def consistent(item, entry, metrics=None):
    """Check semantic IDs independently of the observed numerical value."""
    key = entry.get("key", "")
    if entry.get("na") and not re.fullmatch(
        r"(?:(?:estimated_known|white_ordinary)\.250\.σ0,05\.(?:median|decrease)_e512|h1_shapes\.(?:200|250)\.25\.(?:O|E64)\.gap50)",
        key,
    ):
        return False
    if item["kind"] == "cell" and key.startswith("white_ordinary."):
        headers = item.get("headers", "").replace("−", "-").replace(" ", "")
        m = re.fullmatch(r"(K|E64|E512|E4096)-O\|(Median|<0)", headers)
        vals = item.get("row_values", [])
        if not m or len(vals) < 2:
            return False
        signal = vals[0].replace(" ", "").removesuffix("Hz")
        level = {"Rref": "Ref", "Rref/4": "Ref/4"}.get(vals[1])
        if not level and re.fullmatch(r"\d+,\d+[¹²³]?", vals[1]) and signal == "250":
            ratio = (
                (metrics or {})
                .get("signal_levels.signal_250_6ms.ratio", {})
                .get("value")
            )
            if ratio is None or compare(ratio, vals[1].rstrip("¹²³"))[0] not in PASS:
                return False
            level = "σ0,05"
        stat = "median" if m[2] == "Median" else "decrease"
        return level and key == f"white_ordinary.{signal}.{level}.{stat}_{m[1].lower()}"
    return True


def read_bindings(inv, mapping, metrics=None):
    items = index(inv["items"])
    bound = defaultdict(list)
    if not mapping:
        return bound, []
    sources = inv["sources"]
    primary = "docx" if "docx" in sources else "pdf"
    if (
        primary not in sources
        or mapping.get(primary) != sources[primary]["sha256"]
        or any(k in mapping and mapping[k] != v["sha256"] for k, v in sources.items())
    ):
        return bound, [
            "Zuordnungen einer anderen Fassung verworfen. Fundstellen neu prüfen."
        ]
    stale = []
    for entry in mapping.get("bindings", []):
        uid = entry["id"]
        if uid not in items or entry.get("anchor") != anchor(items[uid]):
            stale.append(uid + " · Kontext geändert")
            continue
        if not consistent(items[uid], entry, metrics):
            stale.append(uid + " · Spalte, Zeile oder Versuchsplan widersprüchlich")
            continue
        if any(
            x.get("transform", "") == entry.get("transform", "") for x in bound[uid]
        ):
            raise ValueError("Doppelte Zuordnung " + uid)
        bound[uid].append(entry)
    return bound, stale


def manual_entries(reviews, scope, allowed):
    decisions = {}
    stale = []
    for rec in reviews:
        uid = rec["id"]
        if uid not in allowed or rec.get("scope") != scope:
            stale.append(uid)
            continue
        if not all(
            isinstance(rec.get(k), str) and rec[k].strip()
            for k in ("person", "date", "reason", "evidence")
        ):
            raise ValueError("Unvollständiger Prüfvermerk " + uid)
        date.fromisoformat(rec["date"])
        if rec["decision"] not in allowed[uid] or uid in decisions:
            raise ValueError("Unzulässiger oder doppelter Prüfvermerk " + uid)
        decisions[uid] = rec
    return decisions, stale


def unit_id(name):
    unit = name.lower()
    return {
        "prozent": "%",
        "prozentpunkte": "pp",
        "prozentpunkten": "pp",
        "gps s": "s",
    }.get(unit, unit)


def evaluate(item, b, m, recipe):
    val = m["value"]
    printed = printed_value(item, b)
    if b.get("part") and val is not None:
        if b["part"] not in ("numerator", "denominator") or not re.fullmatch(
            r"\d+/\d+", str(val)
        ):
            raise ValueError("Kein Zähler/Nenner für " + b["key"])
        val = int(val.split("/")[int(b["part"] == "denominator")])
    unit = b.get("unit", m["unit"])
    state, diff = compare(val, printed, unit, applicable=not b.get("na", False))
    if b.get("condition") and val is not None and state != "Einheit prüfen":
        # Explicit relations express bounds, not a licence to ignore a mismatch.
        if b.get("relation") == "gt":
            state = (
                "Aussage prüfen"
                if diff is not None and Decimal(diff) < 0
                else "abweichend"
            )
        elif (
            item.get("token") == "claim"
            or state in PASS
            or (
                b.get("relation") == "contains_zero"
                and val == "ja"
                and normalized(printed) == "0"
            )
        ):
            state = "Aussage prüfen"
    if len({unit_id(u) for u in (item.get("unit"), unit, m["unit"]) if u}) > 1:
        state = "Einheit prüfen"
    if item.get("pdf_state") == "conflict":
        state = "PDF-Konflikt"
    return {
        "key": m["key"],
        "printed": printed,
        "value": val,
        "display": str(val) if b.get("part") and val is not None else m["display"],
        "comparison": state,
        "difference": diff,
        "unit": unit,
        "kind": m["kind"],
        "source": m["source"],
        "rule": m["rule"],
        "target": m["target"],
        "evidence": m["evidence"],
        "note": b.get("note", ""),
        "condition": b.get("condition", ""),
        "level": recipe["level"]
        if recipe
        else (
            "Beleg fehlt" if val is None else "Kennzahl aus Export · Einzelweg offen"
        ),
        "replay": bool(recipe and recipe.get("verified", True)),
        "transform": b.get("transform", ""),
        "part": b.get("part", ""),
    }


def line(item, bindings, metrics, figures, recipes, decision):
    row = {
        "id": item["id"],
        "section": item["section"],
        "kind": item["kind"],
        "area": area(item),
        "page": item.get("page"),
        "category": category(item),
        "printed": item["printed"],
        "text": item["text"],
        "table": item.get("table"),
        "row": item.get("row"),
        "col": item.get("col"),
        "figure": item.get("figure"),
        "pdf_state": item.get("pdf_state", "missing"),
        "anchor": anchor(item),
        "checks": [],
        "plot": "",
        "decision": decision,
    }
    flags = []
    for b in bindings:
        if b.get("plot"):
            if (
                item["kind"] != "figure"
                or b["plot"] not in figures
                or b.get("image_sha256") != item.get("image_sha256")
                or not b.get("image_sha256")
            ):
                flags.append("Bildzuordnung offen")
            else:
                row.update(plot=b["plot"], panels=b.get("panels", ""))
        elif b.get("key") in metrics:
            key = b["key"]
            row["checks"].append(evaluate(item, b, metrics[key], recipes.get(key)))
        else:
            flags.append("Beleg fehlt")
    if row["checks"]:
        row["category"] = " · ".join(sorted({x["kind"] for x in row["checks"]}))
        flags.extend(
            x["comparison"] for x in row["checks"] if x["comparison"] not in PASS
        )
        if len(row["checks"]) > 1 and {c["transform"] for c in row["checks"]} != {
            "left",
            "right",
        }:
            flags.append("Mehrdeutig")
        if len(row["checks"]) == 1 and row["checks"][0]["transform"] in (
            "left",
            "right",
        ):
            flags.append("Teilzelle")
    controlled = bool(row["checks"]) and all(
        c["replay"] or c["comparison"] == "entfällt" for c in row["checks"]
    )
    action = decision.get("decision") if decision else ""
    if (
        flags
        and set(flags) == {"Aussage prüfen"}
        and action == "confirmed"
        and controlled
    ):
        status = "Aussage belegt"
    elif flags:
        status = " · ".join(sorted(set(flags)))
    elif controlled:
        status = "nachgerechnet"
    elif row["checks"] and action == "recalculated":
        status = "extern nachgerechnet"
    elif row["checks"]:
        status = "Vergleich · Rechentiefe offen"
    elif row["plot"]:
        status = "Bild geprüft" if action == "visual" else "Bildsichtung offen"
    elif action == "exclude":
        status = "begründet ausgenommen"
    else:
        status = "Zuordnung offen"
    row.update(
        status=status,
        closed=status
        in {
            "nachgerechnet",
            "extern nachgerechnet",
            "Aussage belegt",
            "begründet ausgenommen",
            "Bild geprüft",
        },
        discrepancy=bool(set(flags) & {"abweichend", "PDF-Konflikt"}),
    )
    return row


def compile_ledger(bundle, metrics, figures, recipes, inputs, code, issues):
    inv = bundle["inventory"]
    items = index(inv["items"])
    bindings, invalid = read_bindings(inv, bundle["mapping"], metrics)
    scope = stamp(
        [
            inv,
            bundle["mapping"],
            inputs,
            code,
            bundle.get("evidence", {}),
            metrics,
            recipes,
            figures,
            issues,
            bundle.get("assets", {}),
        ]
    )
    sections = inv["sections"]
    allowed = {}
    for uid, item in items.items():
        links = bindings.get(uid, [])
        if not links:
            allowed[uid] = {"exclude"}
        elif item["kind"] == "figure":
            allowed[uid] = {"visual"}
        else:
            allowed[uid] = (
                {"confirmed"}
                if any(b.get("condition") for b in links)
                else {"recalculated"}
            )
    for section in sections:
        allowed["section:" + section] = {"checked"}
    for warning in inv["warnings"]:
        allowed["warning:" + stamp(warning)] = {"checked"}
    for issue in issues:
        if issue["key"] == "aborted_001" and not any(
            b.get("key", "").startswith("crosscheck.aborted001_")
            for links in bindings.values()
            for b in links
        ):
            allowed["issue:aborted_001"] = {"unused"}
        if issue["key"] in ("methods_sources", "manual_pdf"):
            allowed["issue:" + issue["key"]] = {"checked"}
    allowed["final"] = {"final"}
    allowed["backup"] = {"backup"}
    decisions, stale = manual_entries(bundle.get("reviews", []), scope, allowed)
    rows = [
        line(i, bindings.get(uid, []), metrics, figures, recipes, decisions.get(uid))
        for uid, i in items.items()
    ]
    for row in rows:
        rec = row["decision"] or {}
        if rec.get("decision") == "recalculated" and (
            not rec.get("operands")
            or not rec.get("method")
            or rec.get("results")
            != {c["key"]: metrics[c["key"]]["value"] for c in row["checks"]}
        ):
            raise ValueError("Externe Gegenrechnung unvollständig " + row["id"])
        if rec.get("decision") == "confirmed" and not all(
            rec.get(k) for k in ("population", "counterexamples", "limitations")
        ):
            raise ValueError("Aussageprüfung unvollständig " + row["id"])
    grouped = defaultdict(list)
    for r in rows:
        grouped[r["section"]].append(r)
    if set(grouped) - set(sections):
        raise ValueError("Fundstellen ohne Abschnitt")

    def summary(part):
        return {
            "total": len(part),
            "assigned": sum(bool(r["checks"] or r["plot"]) for r in part),
            "different": sum(r["discrepancy"] for r in part),
            "closed": sum(r["closed"] for r in part),
            "open": sum(not r["closed"] for r in part),
            "excluded": sum(r["status"] == "begründet ausgenommen" for r in part),
            "unassigned": sum(r["status"] == "Zuordnung offen" for r in part),
            "no_evidence": sum("Beleg fehlt" in r["status"] for r in part),
            "ambiguous": sum("Mehrdeutig" in r["status"] for r in part),
            "visual": sum(
                r["status"] in ("Bildsichtung offen", "Aussage prüfen") for r in part
            ),
            "distinct": len({c["key"] for r in part for c in r["checks"]}),
            "states": dict(Counter(r["status"] for r in part)),
        }

    checklist = [
        dict(
            section=s,
            reviewed="section:" + s in decisions,
            empty=not any(r["kind"] != "heading" for r in grouped[s]),
            **summary(grouped[s]),
        )
        for s in sections
    ]
    required = [
        i["key"]
        for i in issues
        if i["blocking"] and "issue:" + i["key"] not in decisions
    ]
    warnings = [x for x in inv["warnings"] if "warning:" + stamp(x) not in decisions]
    checks = [c for r in rows for c in r["checks"]]
    state = summary(rows)
    full = bool(
        inv["match"] == "paired"
        and {"docx", "pdf"} <= inv["sources"].keys()
        and rows
        and checks
        and inputs
        and all(r.get("bytes") for r in inputs if r.get("series") != "optional")
        and checklist
        and not state["open"]
        and not any((warnings, required, stale, invalid))
        and all(r["reviewed"] for r in checklist)
        and "final" in decisions
    )
    status = {
        "format": FORMAT,
        "scope": scope,
        "state": "complete" if full else "partial",
        "complete": full,
        "revision": "Schlussfassung" if "final" in decisions else "Entwurf",
        "sources": inv["sources"],
        "match": inv["match"],
        "technical": "--verify prüft Integrität und leitet den Status erneut ab",
        "archive_copies": "separat dokumentiert"
        if "backup" in decisions
        else "nicht bestätigt",
        "coverage": {a: summary([r for r in rows if r["area"] == a]) for a in TYPES},
        "total": state,
        "results": len({c["key"] for c in checks}),
        "checks": len(checks),
        "comparisons": dict(Counter(c["comparison"] for c in checks)),
        "depth": dict(Counter(c["level"] for c in checks)),
        "sources_available": sum(bool(i["bytes"]) for i in inputs),
        "sources_total": len(inputs),
        "visual_open": sum(not r["reviewed"] for r in checklist),
        "sections": len(checklist),
        "empty_sections": [r["section"] for r in checklist if r["empty"]],
        "warning_ids": {"warning:" + stamp(w): w for w in inv["warnings"]},
        "unresolved_issues": required,
        "warnings": warnings,
        "invalid_bindings": invalid,
        "stale_reviews": stale,
        "issues": issues,
        "code": code,
    }
    return rows, checklist, status


def changes(previous, current):
    """Compare context and results separately. Never migrate approvals."""
    left, right = index(previous), index(current)
    diff = []
    for uid in sorted(left.keys() | right.keys()):
        old, new = left.get(uid), right.get(uid)
        if old is None:
            what = "neu"
        elif new is None:
            what = "entfallen"
        elif old["anchor"] != new["anchor"]:
            what = "geändert"
        elif old["page"] != new["page"] or old["section"] != new["section"]:
            what = "verschoben"
        else:
            what = "unverändert"
        result = "offen"
        if (
            old
            and new
            and old["discrepancy"]
            and new["closed"]
            and old["checks"]
            and [x["key"] for x in old["checks"]] == [x["key"] for x in new["checks"]]
        ):
            result = "behoben"
        elif new and new["discrepancy"]:
            result = (
                "weiter abweichend" if old and old["discrepancy"] else "neue Abweichung"
            )
        elif new and new["closed"]:
            result = "abgedeckt"
        diff.append(
            {
                "id": uid,
                "change": what,
                "result": result,
                "before": old and old["printed"],
                "after": new and new["printed"],
                "old_page": old and old["page"],
                "new_page": new and new["page"],
            }
        )
    return diff
