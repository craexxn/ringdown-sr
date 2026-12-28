"""Enumerate original block contrasts separately from their presentation in tables."""

from collections import defaultdict
from itertools import product

from .operands import GROUP, _difference, statistic
from .paired import ARMS, ESTIMATES, FREQUENCIES, HIGH, LEVEL_LABELS, REF, SIGMA

MODELS = {"white": "weiß", "ar1": "AR1"}
PLANNED = {"white": 10, "ar1": 30}
SPREAD = {k: k for k in ("pairs", "negative", "mean", "median", "minimum", "maximum")}


def _uid(case, level, arm):
    if level == SIGMA:
        return f"main.{case}.{ARMS[arm]}"
    return f"matrix.{case}.{level}.{ARMS[arm]}"


def _check_group(group, rows):
    """Derive inference eligibility from design, not from printed statistics."""
    model, contrast, level = group["model"], group["contrast"], group["level"]
    n = PLANNED[model]
    if [r["block"] for r in rows] != list(range(1, n + 1)):
        raise ValueError("Missing or repeated synthetic block")
    primary = model == "ar1" and (
        contrast == "I" or (level == SIGMA and contrast == "E4096-E64")
    )
    additional = level in (REF, HIGH) and contrast.endswith(("-K", "-O"))
    confidence = None if additional else (0.975 if primary else 0.95)
    role = "ergänzend" if additional else "primär" if primary else "sekundär/Kontrolle"
    if group["role"] != role:
        raise ValueError("Unexpected inference role")
    for field in (
        "negative",
        "positive",
        "equal",
        "planned",
        "available",
        "mean",
        "minimum",
        "maximum",
        "median",
        "sample_sd",
        "mcse",
        "lower",
        "upper",
        "confidence",
    ):
        v = statistic(field, rows, confidence=confidence)
        actual = group[field]
        if field == "confidence" and actual is not None:
            actual *= 100
        if actual != v:
            raise ValueError(f"Synthetic control {field} {actual} vs {v}")
    return confidence


def _rows(reg, raw):
    result = []
    for r in raw:
        contrast, level, case = r["contrast"], r["level"], r["case_id"]
        if contrast == "I":
            terms = list(product((HIGH, REF), ("E4096", "E64")))
        elif level == "both":
            terms = [(HIGH, contrast), (REF, contrast)]
        else:
            terms = [(level, a) for a in contrast.split("-")]
        ids = [_uid(case, *term) for term in terms]
        for j, uid in enumerate(ids, 1):
            u = reg.uses[uid]
            if (
                uid != r[f"use_id_{j}"]
                or u["L25"] != r[f"term{j}"]
                or (u["hz"], u["noise"], u["block"])
                != (r["hz"], r["model"], r["block"])
            ):
                raise ValueError(f"Unpaired arm {uid}")
        row = {
            k: r[k]
            for k in (
                "block",
                "case_id",
                "level",
                "contrast",
                "left",
                "right",
                "value",
                "reason",
            )
        }
        if len(terms) == 2 and (row["left"], row["right"]) != (r["term1"], r["term2"]):
            raise ValueError(f"Unpaired arm operands {case}")
        if len(terms) == 4:
            row.update({f"term{j}": r[f"term{j}"] for j in range(1, 5)})
        row.update(reg.link(*ids))
        result.append(row)
    return result


def _paired(reg):
    data = reg.book.datasets

    def group_key(r):
        return r["hz"], r["model"], r["level"], r["contrast"]

    raw = defaultdict(list)
    for row in data["synthetic_pairs"]:
        raw[group_key(row)].append(row)
    groups = {}
    controls = []
    for entry in data["synthetic_contrasts"]:
        hz, model, level, contrast = group_key(entry)
        rows = _rows(reg, raw.pop(group_key(entry)))
        groups[group_key(entry)] = rows
        confidence = _check_group(entry, rows)
        label = f"{hz}.{MODELS[model]}"
        name = f"{label}.{LEVEL_LABELS[level]}"
        series = entry["series"]
        info = (
            "Rein deskriptiv."
            if entry["confidence"] is None
            else f"Approximativ {100 * confidence:g} % je Vergleich."
        )
        if contrast == "I":
            info += " Links D(Ref/4) = term1 − term2, rechts D(Ref) = term3 − term4. Nur vollständige Vierergruppen."
        if level == SIGMA and hz == 200:
            # The common 200 Hz reference rows derive from the same main packages.
            continue
        if model == "ar1" and level != "both":
            key = f"exposure.{hz}.{level}.{contrast}"
            reg.book.metric(
                key,
                f"{entry['negative']}/{entry['available']}",
                label=f"{name} · {contrast} · negative Differenzen",
                source="digital/synthetic_contrasts.csv · negative, available",
                rule="Nur vollständige Paare derselben Blockkennung, links minus rechts.",
                evidence="digital/synthetic_pairs.csv",
            )
            reg.add(key, rows, "negative_fraction", series, extra=info)
        if contrast == "I":
            reg.columns(f"interaction.{label}", rows, SPREAD, series, extra=info)
        elif level == "both":
            reg.columns(
                f"noise_change.{label}.{contrast}",
                rows,
                {"delta_pp": "median_percent", "increase": "positive_fraction"},
                series,
            )
        elif contrast == "E4096-E64":
            reg.columns(f"duration_delta.{name}", rows, SPREAD, series, extra=info)
        elif contrast.endswith("-O") and model == "ar1":
            reg.columns(
                f"weighted_ordinary.{hz}.{LEVEL_LABELS[level]}.{contrast[:-2]}",
                rows,
                {k: k for k in ("negative", "mean", "median", "pairs")},
                series,
            )
        elif (contrast.endswith("-K") and model == "ar1") or (
            contrast.endswith("-O") and model == "white"
        ):
            table = "white_ordinary" if model == "white" else "estimated_known"
            method = contrast[:-2].lower()
            reg.columns(
                f"{table}.{hz}.{LEVEL_LABELS[level]}",
                rows,
                {
                    f"median_{method}": "median",
                    f"decrease_{method}": "negative_fraction",
                },
                series,
            )
            if model == "white":
                controls.append(
                    {
                        **{
                            k: entry[k]
                            for k in (
                                "series",
                                "hz",
                                "level",
                                "contrast",
                                "planned",
                                "available",
                                "negative",
                                "median",
                            )
                        },
                        "key": f"{table}.{hz}.{LEVEL_LABELS[level]}.median_{method}",
                        "missing_blocks": [r["block"] for r in rows if r["reason"]],
                    }
                )
        elif contrast in ("E512-E64", "E4096-E512"):
            step = "first" if contrast == "E512-E64" else "second"
            reg.columns(
                f"adjacent.{name}",
                rows,
                {"median_" + step: "median", "decrease_" + step: "negative_fraction"},
                series,
            )
        if entry["role"] == "primär" and hz == 250:
            which = "matrix" if contrast == "I" else "main"
            reg.columns(
                f"synthetic.interval.{which}",
                rows,
                {k: k for k in ("mcse", "lower", "upper")},
                series,
                confidence=confidence,
                extra=info,
            )
    if raw or len(controls) != 19:
        raise ValueError("Unexpected synthetic registration")
    reg.book.data(
        "white_contrasts",
        controls,
        "Alle Vergleiche gegen O. Zu jedem Median gehören negative/available strikt negative von vollständigen Paaren. E512 am Sonderpegel ist nicht geplant. Blockwerte in synthetic_pairs.csv, unabhängige Kontrollen in synthetic_check.csv.",
    )
    for hz, model, level in product(FREQUENCIES, MODELS, (REF, HIGH)):
        joint = []
        for a, b in zip(
            groups[hz, model, level, "E512-E64"],
            groups[hz, model, level, "E4096-E512"],
            strict=True,
        ):
            if a["case_id"] != b["case_id"] or a["use_id_1"] != b["use_id_2"]:
                raise ValueError("Mismatched adjacent contrasts")
            x, y, z = a["right"], a["left"], b["left"]
            value = None if None in (x, y, z) else int(x > y > z)
            joint.append(
                dict(
                    case_id=a["case_id"],
                    block=a["block"],
                    E64=x,
                    E512=y,
                    E4096=z,
                    value=value,
                    reason=a["reason"] or b["reason"],
                    **reg.link(a["use_id_2"], a["use_id_1"], b["use_id_1"]),
                )
            )
        reg.add(
            f"adjacent.{hz}.{MODELS[model]}.{LEVEL_LABELS[level]}.decrease_both",
            joint,
            "positive_fraction",
            "matrix",
            extra="value = 1 bei E64 > E512 > E4096, sonst 0. Dreiergruppen mit fehlendem Wert werden ausgelassen.",
        )


def _availability(reg):
    matrix = defaultdict(list)
    for u in reg.uses.values():
        if u["series"] == "matrix":
            group = u["hz"], u["noise"], u["level"]
            matrix[group].append(
                dict(
                    case_id=u["case_id"],
                    method=u["method"],
                    level=u["level"],
                    block=u["block"],
                    value=u["L25"],
                    reason=u["reason"],
                    **reg.link(u["use_id"]),
                )
            )

    def count(name, rows):
        for arm in ARMS:
            block = [r for r in rows if r["method"] == arm]
            reg.add(
                f"availability.{name}.{arm}", block, "available", "matrix", level=GROUP
            )
            if arm == "O":
                reg.add(
                    f"availability.{name}.planned",
                    block,
                    "planned",
                    "matrix",
                    level=GROUP,
                )
        reg.add(f"availability.{name}.total", rows, "pairs", "matrix", level=GROUP)

    for (hz, model, level), rows in matrix.items():
        noise = "AR(1)" if model == "ar1" else "weiß"
        count(f"{hz} Hz · {noise} · {'Rref' if level == REF else 'Rref/4'}", rows)
        for arm in ESTIMATES:
            col = "reference" if level == REF else "higher"
            reg.add(
                f"noise_change.{hz}.{MODELS[model]}.{arm}.{col}",
                [r for r in rows if r["method"] == arm],
                "median_percent",
                "matrix",
            )
    all_rows = [r for group in matrix.values() for r in group]
    count("Gesamt", all_rows)
    imported = [r for r in all_rows if r["use_id_1"] != r["package_id_1"]]
    if len({r["package_id_1"] for r in imported}) != len(imported):
        raise ValueError("Repeated matrix import")
    for kind, label in [("planned", "Pakete"), ("available", "verfügbare Formeln")]:
        key = "matrix.reused." + kind
        reg.book.metric(
            key,
            len(
                [
                    u
                    for u in reg.uses.values()
                    if u["series"] == "matrix"
                    and u["reused"]
                    and (kind == "planned" or u["status"] == "success")
                ]
            ),
            label="Übernahmen der Ergänzung · " + label,
            source="digital/uses.csv · series, reused, status",
            digits=0,
            rule="Jede übernommene Paketkennung einmal zählen. Im Gesamtaufwand zählt nur die ursprüngliche Ausführung.",
            evidence="digital/uses.csv",
        )
        reg.add(key, imported, kind, "matrix", level=GROUP)


def _covariance(reg):
    selected = defaultdict(list)
    for r in reg.book.datasets["covariance_checks"]:
        if r["level"] == REF:
            selected[r["hz"], r["model"], r["duration_s"]].append(r)
    for model, label in (("ar1", "AR(1)"), ("white", "Weiß")):
        for s in (64, 512, 4096):
            combined = []
            for hz in FREQUENCIES:
                short = selected[hz, model, s]
                rows = []
                for b in short:
                    uid = _uid(b["case_id"], REF, f"E{s}")
                    rows.append(
                        dict(
                            case_id=b["case_id"],
                            block=b["block"],
                            value=b["relative_frobenius"],
                            duration_s=s,
                            alpha=b["alpha"],
                            validation_score=b["validation_score"],
                            reason=None,
                            **reg.link(uid),
                        )
                    )
                reg.add(
                    f"covariance.{hz}.{label}.e{s}",
                    rows,
                    "median_percent",
                    "matrix",
                    level=GROUP,
                )
                combined.extend(rows)
                for t in (512, 4096):
                    if t <= s:
                        continue
                    pairs = []
                    long = {r["case_id"]: r for r in selected[hz, model, t]}
                    for row in rows:
                        cid = row["case_id"]
                        x, y = long[cid]["relative_frobenius"], row["value"]
                        pairs.append(
                            dict(
                                case_id=cid,
                                block=row["block"],
                                left=x,
                                right=y,
                                value=_difference(x, y),
                                reason=None,
                                **reg.link(_uid(cid, REF, f"E{t}"), row["use_id_1"]),
                            )
                        )
                    reg.add(
                        f"covariance.{hz}.{label}.n{s}_{t}",
                        pairs,
                        "negative_fraction",
                        "matrix",
                        level=GROUP,
                    )
            reg.add(
                f"shrinkage.{label}.{s}.n", combined, "planned", "matrix", level=GROUP
            )
            for x in reg.book.datasets["alpha_values"]:
                if x["series"] != "Synthetisch":
                    continue
                alpha = x["alpha"]
                rows = [
                    dict(r, target=alpha, value=int(r["alpha"] == alpha))
                    for r in combined
                ]
                reg.add(
                    f"shrinkage.{label}.{s}.a{x['position'] - 1}",
                    rows,
                    "sum",
                    "matrix",
                    level=GROUP,
                    extra=f"Pro Block 1, wenn gewähltes α = {alpha:g}, sonst 0.",
                )


def build(reg):
    _paired(reg)
    _availability(reg)
    _covariance(reg)
