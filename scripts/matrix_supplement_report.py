"""Summarize paired matrix slots and publish their original formulas and plot data."""

import hashlib
import html
import math
from collections import Counter
from pathlib import Path

import numpy as np
from matrix_supplement_plan import CONDITIONS, LEVELS, slot_origin

from ringdown_sr import assessment_sources as sources
from ringdown_sr import main_study_assessment as assessment
from ringdown_sr import main_study_plots as plots
from ringdown_sr import noise_background_plots as graphics

FORMAT = "ringdown-sr-matrix-supplement-report-1"
INTERACTION = "duration_difference_higher_noise_minus_reference"
SHORT, MIDDLE, LONG = ("estimated_64s", "estimated_512s", "estimated_4096s")
REFERENCE, HIGHER_NOISE = LEVELS
LEVEL_LABEL = {REFERENCE: "Referenzpegel", HIGHER_NOISE: "Höherer Rauschpegel"}
CONDITION_LABEL = {**plots.LABELS, MIDDLE: "E / 512 s"}
ORIGIN_LABEL = {"main_002": "Hauptserie 002", "fresh": "Ergänzungsserie"}


def _validate_slot(spec, level, condition, record):
    origin = slot_origin(spec["signal_id"], level, condition)
    identity = record["source_identity"]
    if (
        record["matrix_origin"] != origin
        or record["matrix_level"] != level
        or record["matrix_condition"] != condition
        or record["matrix_case_id"] != spec["id"]
        or identity["case_id"] != spec["id"]
        or identity["signal_id"] != spec["signal_id"]
        or identity["model"] != spec["noise_model"]
        or identity["block"] != spec["block"]
        or identity["condition"] != condition
        or record["background_duration_seconds"]
        != {SHORT: 64, MIDDLE: 512, LONG: 4096}.get(condition)
    ):
        raise ValueError("Supplementary record differs from its assigned slot.")
    primary = record["primary"]
    value = primary["value"]
    available = value is not None
    status = record["status"]
    if (
        status not in {"success", "failed", "not_run"}
        or (status == "success") != (record["original_candidate"] is not None)
        or type(record["planned_members"]) is not int
        or record["planned_members"] != 4
        or type(record["search_calls"]) is not int
        or record["search_calls"] != (0 if status == "not_run" else 4)
        or primary["status"] != ("available" if available else "not_available")
        or (primary["reason"] is None) != available
        or (
            not available
            and (type(primary["reason"]) is not str or not primary["reason"])
        )
        or (
            available
            and (status != "success" or not graphics._finite(value) or value < 0)
        )
        or record["errors"]["main"]["relative_l2"] != value
        or record["errors"]["main"]["relative_l2_reason"] != primary["reason"]
    ):
        raise ValueError("Invalid supplementary package or relative-L2 endpoint.")
    assessment.followup._costs(record)


def _contrast(records, specs, terms, *, primary=False):
    """Terms are ordered (left, right) or (left, right, left, right) for a difference of pairs."""
    entries = []
    availability = Counter()
    for spec in specs:
        cid = spec["id"]
        endpoints = [
            records[cid, level, condition]["primary"] for level, condition in terms
        ]
        pattern = "".join("1" if p["value"] is not None else "0" for p in endpoints)
        availability[pattern] += 1
        value = None
        reason = "one_or_more_required_endpoints_unavailable"
        if all(p["value"] is not None for p in endpoints):
            value = endpoints[0]["value"] - endpoints[1]["value"]
            if len(terms) == 4:
                value -= endpoints[2]["value"] - endpoints[3]["value"]
            reason = None
            if not math.isfinite(value):
                value, reason = None, "difference_out_of_range"
        entries.append(
            {
                "case_id": cid,
                "block": spec["block"],
                "status": "available" if value is not None else "not_available",
                "reason": reason,
                "value": value,
                "endpoints": endpoints,
            }
        )
    stats = assessment._paired_stats(entries, len(specs), primary=primary)
    if len(terms) == 4 and stats["denominator_scope"] != "all_planned_pairs":
        stats["denominator_scope"] = (
            "conditional_on_all_four_endpoints_and_finite_contrast"
        )
    return {
        **stats,
        "operands": [
            {"level": level, "condition": condition} for level, condition in terms
        ],
        "availability_pattern_counts": dict(sorted(availability.items())),
        "is_primary": primary,
    }


def _group(records, specs, level, condition):
    group = [records[spec["id"], level, condition] for spec in specs]
    entries = [
        {"case_id": spec["id"], "block": spec["block"], **r["primary"]}
        for spec, r in zip(specs, group, strict=True)
    ]
    return {
        "relative_l2": assessment.pilot._stats(entries, len(group)),
        "original_structure": assessment._structure_counts(group, len(group)),
        "package_status_counts": dict(Counter(r["status"] for r in group)),
        "original_package_costs": assessment.followup._cost_summary(group),
        "origin_counts": dict(Counter(r["matrix_origin"] for r in group)),
        "included_search_calls": sum(r["search_calls"] for r in group),
    }


def summarize(prepared, records):
    """Retain every planned block and separate signals, noise models and source costs."""
    expected = {
        (cid, level, arm)
        for cid in prepared.cases
        for level in LEVELS
        for arm in CONDITIONS
    }
    if expected != set(records):
        raise ValueError("Supplementary matrix has missing or unplanned slots.")
    for (cid, level, arm), record in records.items():
        _validate_slot(prepared.cases[cid], level, arm, record)
    signals = {}
    seen = set()
    for signal_id in assessment.SIGNALS:
        models = {}
        for model, planned in assessment.PLANNED_BLOCKS.items():
            specs = sorted(
                (
                    spec
                    for spec in prepared.cases.values()
                    if (spec["signal_id"], spec["noise_model"]) == (signal_id, model)
                ),
                key=lambda spec: spec["block"],
            )
            if [s["block"] for s in specs] != list(range(1, planned + 1)):
                raise ValueError("Supplementary group differs from the planned blocks.")
            seen.update(s["id"] for s in specs)
            groups = {
                level: {arm: _group(records, specs, level, arm) for arm in CONDITIONS}
                for level in LEVELS
            }
            terms = (
                (HIGHER_NOISE, LONG),
                (HIGHER_NOISE, SHORT),
                (REFERENCE, LONG),
                (REFERENCE, SHORT),
            )
            contrasts = {
                INTERACTION: _contrast(records, specs, terms, primary=model == "ar1"),
            }
            for level in LEVELS:
                for left, right in ((LONG, SHORT), (MIDDLE, SHORT), (LONG, MIDDLE)):
                    contrasts[f"{level}/{left}_minus_{right}"] = _contrast(
                        records, specs, ((level, left), (level, right))
                    )
            for arm in (SHORT, MIDDLE, LONG):
                contrasts[f"{arm}/higher_noise_minus_reference"] = _contrast(
                    records, specs, ((HIGHER_NOISE, arm), (REFERENCE, arm))
                )
            models[model] = {"conditions": groups, "contrasts": contrasts}
        signals[signal_id] = {"models": models}
    if seen != set(prepared.cases):
        raise ValueError("Unassigned supplementary case in the input preparation.")
    costs = {}
    for origin in ORIGIN_LABEL:
        group = [r for r in records.values() if r["matrix_origin"] == origin]
        costs[origin] = {
            "planned_packages": len(group),
            "planned_search_calls": 4 * len(group),
            "included_search_calls": sum(r["search_calls"] for r in group),
            "original_package_costs": assessment.followup._cost_summary(group),
        }
    return {
        "format": FORMAT,
        "signals": signals,
        "blocks": len(prepared.cases),
        "packages": len(expected),
        "primary_contrasts": [
            {"signal_id": sid, "model": "ar1", "contrast": INTERACTION}
            for sid in assessment.SIGNALS
        ],
        "cost_by_origin": costs,
        "search_call_accounting": {
            "included_scope": "once_per_final_verified_package_by_origin",
            "all_attempts_search_calls": None,
            "all_attempts_status": "not_derivable_from_final_package_counts_alone",
            "supplement_attempt_ledger_field": "new_attempts",
            "attempt_partial_costs_field": "partial_costs",
        },
        "cost_scope": "Original package measurements, nested within the source run's other measurements.",
        "pooled": False,
    }


def _stem(cid, level, condition):
    result = f"{cid}-{level}-{condition}"
    sources.safe_name(result)
    if "/" in result:
        raise ValueError("Invalid matrix plot filename.")
    return result


def _directory(output, verify_only):
    root = Path(output).absolute()
    if root != root.resolve():
        raise ValueError("Cannot publish or verify a redirected plot directory.")
    if not verify_only:
        root.mkdir(exist_ok=True)
    if not root.is_dir():
        raise ValueError("Missing complete plot directory.")
    return root


def _file(output, name, data, verify_only):
    path = output / name
    if path.is_symlink():
        raise ValueError("Redirected matrix plot file: " + name)
    if verify_only:
        if path.read_bytes() != data:
            raise ValueError("Matrix plot data differ from verified source: " + name)
    else:
        with path.open("xb") as stream:
            stream.write(data)
    return sources.sha256(data)


def _images(output, stem, draw, verify_only):
    hashes = {}
    if verify_only:
        for ext in ("svg", "png"):
            path = output / f"{stem}.{ext}"
            if path.is_symlink() or not path.is_file():
                raise ValueError("Missing regular supplementary plot image.")
            with path.open("rb") as stream:
                hashes[path.name] = hashlib.file_digest(stream, "sha256").hexdigest()
    else:
        for ext, raw in graphics._images(draw()).items():
            name = f"{stem}.{ext}"
            hashes[name] = _file(output, name, raw, False)
    return hashes


def _equation(record):
    if record["original_candidate"] is None:
        return (
            "Keine Originalformel verfügbar ("
            + str(record.get("reason") or record["primary"]["reason"])
            + ")."
        )
    return record["original_candidate"]["display_equation"]


def _plot_scale(values):
    """Keep linear rendering arithmetic finite without changing the saved values."""
    maximum = max((abs(v) for v in values if v is not None), default=0.0)
    if maximum == 0 or 1e-100 <= maximum <= 1e100:
        return 1.0, ""
    exponent = math.frexp(maximum)[1] - 1
    return math.ldexp(1.0, exponent), f" / 2^{exponent}"


def _figure(rows, title):
    fig = graphics._figure((11, 7))
    signal, residual = fig.subplots(2, 1, sharex=True)
    signal_scale, signal_suffix = _plot_scale(
        r[key] for r in rows for key in ("prediction", "observed", "truth")
    )
    residual_scale, residual_suffix = _plot_scale(
        r["residual_over_amplitude"] for r in rows
    )
    for role, (_, _, label, color, marker) in plots.ROLES.items():
        points = [row for row in rows if row["grid"] == role]
        times = [r["time_s"] for r in points]
        for ax, key, scale in (
            (signal, "prediction", signal_scale),
            (residual, "residual_over_amplitude", residual_scale),
        ):
            ax.scatter(
                times,
                [r[key] / scale if r[key] is not None else np.nan for r in points],
                s=9,
                marker=marker,
                c=color,
                label=label,
            )
            missing = [r["time_s"] for r in points if r[key] is None]
            if missing:
                ax.scatter(
                    missing,
                    [0.02] * len(missing),
                    transform=ax.get_xaxis_transform(),
                    s=12,
                    marker="x",
                    c="red",
                    label=f"{role} fehlend ({len(missing)})",
                )
    truth = sorted((r["time_s"], r["truth"] / signal_scale) for r in rows)
    signal.plot(
        *zip(*truth, strict=True),
        color="darkgreen",
        linewidth=1,
        label="Sauberes Signal",
    )
    sample = [r for r in rows if r["observed"] is not None]
    signal.scatter(
        [r["time_s"] for r in sample],
        [r["observed"] / signal_scale for r in sample],
        marker="x",
        s=14,
        c="grey",
        label="Beobachtung",
    )
    for ax in (signal, residual):
        ax.legend(loc="best", fontsize=7)
        ax.grid(alpha=0.25)
    residual.axhline(0, color="grey", linewidth=0.7)
    signal.set_ylabel("Signalwert (dimensionslos)" + signal_suffix)
    residual.set_ylabel("Fehler relativ zu |A|" + residual_suffix)
    residual.set_xlabel("Zeit (s)")
    fig.suptitle(title)
    fig.tight_layout()
    return fig


def export_case_plots(
    output, case, level, condition, arrays, record, *, verify_only=False
):
    """Export one verified slot, or check its complete data and bound images without fitting."""
    output = _directory(output, verify_only)
    _validate_slot(case.spec, level, condition, record)
    cid = case.spec["id"]
    stem = _stem(cid, level, condition)
    primary = record["primary"]
    reason = record.get("reason") or primary["reason"]
    amplitude = abs(float(case.spec["signal"]["amplitude"]))
    rows, metrics, peaks = plots.point_data(
        record["original_candidate"], arrays, amplitude, reason=reason
    )
    if record["original_candidate"] is not None:
        sources._same(
            metrics,
            record["errors"],
            "Plot metrics differ from the original assessment.",
        )
    equation = _equation(record)
    table = graphics._csv(rows)
    power = math.fsum(float(v) ** 2 for v in arrays["signal"]) / len(arrays["signal"])
    variance = float(arrays["covariance_true"][0, 0])
    ratio = power / variance
    title = (
        f"{cid} · {LEVEL_LABEL[level]} (P/σ² = {ratio:.5g}) · "
        f"{CONDITION_LABEL[condition]} · {record['status']}"
    )
    hashes = _images(output, stem, lambda: _figure(rows, title), verify_only)
    metadata = {
        "format": FORMAT + "-slot",
        "case_id": cid,
        "level": level,
        "condition": condition,
        "duration_seconds": record["background_duration_seconds"],
        "origin": record["matrix_origin"],
        "original_assessment_sha256": sources.sha256(sources.json_bytes(record)),
        "source_identity": record["source_identity"],
        "candidate": record["original_candidate"],
        "status": record["status"],
        "reason": reason,
        "units": {"time": "seconds", "signal": "dimensionless"},
        "amplitude": amplitude,
        "mean_signal_power_measurement_grid": power,
        "theoretical_marginal_noise_variance": variance,
        "signal_power_over_noise_variance": ratio,
        "planned_search_seeds": case.spec["search_seeds"],
        "metrics": metrics,
        "peaks": peaks,
        "images_sha256": dict(hashes),
        "points_sha256": sources.sha256(table),
        "points": len(rows),
    }
    for ext, data in (
        ("json", sources.json_bytes(metadata)),
        ("csv", table),
        ("formula.txt", equation.encode()),
    ):
        name = f"{stem}.{ext}"
        hashes[name] = _file(output, name, data, verify_only)
    return hashes


def _overview(points, title):
    figure = graphics._figure((10, 4))
    ax = figure.subplots()
    scale, suffix = _plot_scale(row["value"] for row in points)
    for row in points:
        if row["value"] is None:
            ax.scatter(
                row["block"],
                0.02,
                marker="x",
                color="red",
                transform=ax.get_xaxis_transform(),
            )
        else:
            ax.scatter(row["block"], row["value"] / scale, color="#2166ac", s=20)
    ax.axhline(0, color="grey", linewidth=0.8)
    ax.set_xlabel("Gepaarter Block (rotes Kreuz bei fehlender Differenz)")
    ax.set_ylabel("Differenz der Dauereffekte im relativen L2-Fehler" + suffix)
    ax.set_title(title)
    figure.tight_layout()
    return figure


def export_index(output, prepared, records, *, verify_only=False):
    """Publish/check the complete browsable gallery and finite/full-range interaction plots."""
    output = _directory(output, verify_only)
    report = summarize(prepared, records)
    page = [
        '<!doctype html><html lang="de"><meta charset="utf-8"><title>Ergänzungsserie</title>',
        "<h1>Hintergrunddauer und Rauschpegel</h1>",
        (
            f"<p>Die einbezogenen Pakete enthalten "
            f"{report['cost_by_origin']['main_002']['included_search_calls']} Suchaufrufe aus Lauf 002 "
            f"und {report['cost_by_origin']['fresh']['included_search_calls']} aus der Ergänzungsserie. "
            "Abgebrochene Versuche können weitere Aufrufe enthalten. Deren Gesamtzahl kann unbekannt bleiben. "
            'Der <a href="../results.json">Ergebnisbericht</a> führt die gemessenen Teilkosten der '
            "Ergänzungsversuche unter <code>new_attempts</code>.</p>"
        ),
        (
            "<p>Der Dauereffekt ist die Differenz im relativen L2-Fehler zwischen 4096 und 64 s. "
            "Die folgenden Abbildungen zeigen den Dauereffekt bei höherem Rauschen abzüglich "
            "des Dauereffekts beim Referenzpegel, jeweils für denselben Block.</p>"
        ),
    ]
    hashes = {}
    for sid, section in report["signals"].items():
        for model, group in section["models"].items():
            stem = _stem(sid, model, "interaction")
            title = sid + " · " + model
            rows = [
                {key: value for key, value in point.items() if key != "endpoints"}
                for point in group["contrasts"][INTERACTION]["values"]
            ]
            name = stem + ".csv"
            hashes[name] = _file(output, name, graphics._csv(rows), verify_only)
            pictures = _images(
                output,
                stem,
                lambda rows=rows, title=title: _overview(rows, title),
                verify_only,
            )
            hashes.update(pictures)
            page.append(
                f'<h2>{title}</h2><img src="{stem}.png" width="800" alt="Gepaarte Dauereffekte">'
                f'<p><a href="{name}">Blockdaten</a> · <a href="{stem}.svg">SVG</a></p>'
            )
    bindings = dict(hashes)
    for cid in prepared.cases:
        page.append(
            f"<h2>{html.escape(cid)}</h2><table><thead><tr><th>Pegel</th><th>Methode</th>"
            "<th>Herkunft</th><th>Status</th><th>Originalformel</th><th>Dateien</th></tr></thead><tbody>"
        )
        for level in LEVELS:
            for condition in CONDITIONS:
                record = records[cid, level, condition]
                stem = _stem(cid, level, condition)
                files = " · ".join(
                    f'<a href="{html.escape(stem)}.{suffix}">{label}</a>'
                    for suffix, label in (
                        ("png", "Plot"),
                        ("svg", "SVG"),
                        ("formula.txt", "Text"),
                        ("csv", "Punkte"),
                        ("json", "Quelle und Baum"),
                    )
                )
                page.append(
                    f"<tr><td>{LEVEL_LABEL[level]}</td><td>{CONDITION_LABEL[condition]}</td>"
                    f"<td>{ORIGIN_LABEL[record['matrix_origin']]}</td><td>{html.escape(record['status'])}</td>"
                    f"<td><code>{html.escape(_equation(record))}</code></td><td>{files}</td></tr>"
                )
        page.append("</tbody></table>")
    page.append("</html>")
    hashes["comparison-checksums.json"] = _file(
        output, "comparison-checksums.json", sources.json_bytes(bindings), verify_only
    )
    hashes["index.html"] = _file(
        output, "index.html", "\n".join(page).encode(), verify_only
    )
    return hashes
