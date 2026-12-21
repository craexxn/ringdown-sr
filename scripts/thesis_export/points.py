"""Rebind N103 grid values from the immutable selected candidates, without fitting."""

import csv
import gzip
import io
from operator import itemgetter

import numpy as np
from check_window_pairing import extended_arrays
from matrix_supplement_plan import CONDITIONS, LEVELS
from window_sources import SIGMA

from ringdown_sr import assessment_sources as sources
from ringdown_sr import main_study_assessment as assessment
from ringdown_sr import main_study_inputs as inputs
from ringdown_sr import main_study_plots as plots

FIELDS = (
    "grid",
    "index_zero_based",
    "time_s",
    "truth",
    "observed",
    "prediction",
    "residual",
    "prediction_origin",
    "status",
    "reason",
)


def _compressed(rows, package):
    """Use shortest round-tripping decimal Float64 values and canonical gzip time."""
    values = itemgetter(*FIELDS)
    stream = io.StringIO(newline="")
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(("package_sha256", *FIELDS))
    writer.writerows((package, *values(r)) for r in rows)
    return gzip.compress(stream.getvalue().encode(), compresslevel=1, mtime=0)


def replay(record, arrays):
    """Check all four bound references, stored native residuals and grid metrics."""
    refs = {
        role: {key: sources.fingerprint(a) for key, a in ref.items()}
        for role, ref in assessment._references(arrays).items()
    }
    sources._same(refs, record["reference_binding"], "Wrong plot reference grid.")
    selected = record["original_candidate"]
    if selected is not None:
        residual = arrays["observed"] - selected["prediction"]
        if (
            not np.array_equal(residual, selected["residual"])
            or assessment.mean_squared_error(residual)
            != record["diagnostics"]["ordinary_mse"]["value"]
        ):
            raise ValueError("Selected candidate and observed samples disagree.")
    rows, errors, _ = plots.point_data(
        selected, arrays, record["amplitude"], reason=record["primary"]["reason"]
    )
    sources._same(
        errors, record["errors"], "Replayed points do not recover grid errors."
    )
    return rows


def _index(reports, specs):
    """Use each of the 160 prior 200 Hz reference records only once."""
    records = {}
    for d in reports["matrix"]["records"]:
        key = (d["matrix_case_id"], d["matrix_level"], d["matrix_condition"])
        if key in records or (key[0], key[2]) != (
            d["source_identity"]["case_id"],
            d["source_identity"]["condition"],
        ):
            raise ValueError("Duplicate or mismatched matrix point set.")
        records[key] = d
    for d in reports["main"]["sections"]["signal_250_6ms"]["assessments"]:
        si = d["source_identity"]
        key = (si["case_id"], "original", si["condition"])
        if key in records:
            raise ValueError("Duplicate original point set.")
        records[key] = d
    expected = {
        (cid, level, arm) for cid in specs for level in LEVELS for arm in CONDITIONS
    }
    expected.update(
        (cid, "original", arm)
        for cid, s in specs.items()
        if s["signal_id"] == "signal_250_6ms"
        for arm in inputs.ARMS
    )
    if records.keys() != expected:
        raise ValueError("Incomplete synthetic point inventory.")
    return records


def build_points(book, reports, keep):
    """Stream all scientific N103 packages. Retain only the requested examples."""
    common, _ = inputs.derive_common_inputs()
    specs = {s["id"]: s for s in inputs.case_specs()}
    records = _index(reports, specs)
    target = book.root / "digital" / "punkte"
    target.mkdir()
    index, examples = [], {}
    for key, d in sorted(records.items()):
        cid, level, arm = key
        spec = specs[cid]
        sigma = (
            inputs.SIGMA
            if level == "original"
            else SIGMA[spec["signal_id"]] * (2 if level == "higher_noise" else 1)
        )
        arrays = inputs.common_for_case(common, spec)
        arrays["observed"] = extended_arrays(spec, sigma)["observed"][
            : inputs.N_SAMPLES
        ]
        rows = replay(d, arrays)
        package = d["source_identity"]["package_sha256"]
        raw = _compressed(rows, package)
        path = target / ("__".join(key) + ".csv.gz")
        path.write_bytes(raw)
        c = d["original_candidate"]
        index.append(
            {
                "case_id": cid,
                "level": level,
                "condition": arm,
                "package_sha256": package,
                "tree_sha256": None
                if c is None
                else sources.sha256(sources.json_bytes(c["tree"])),
                "formula": None if c is None else c["display_equation"],
                "status": d["status"],
                "points": path.relative_to(book.root).as_posix(),
                "rows": len(rows),
                "csv_sha256": sources.sha256(raw),
                "sigma": sigma,
                "noise_seed": spec["noise_seed"],
            }
        )
        if key in keep:
            examples[key] = d, rows
    book.data(
        "point_index",
        index,
        "Punktdaten zu 002 und Ergänzung je Paket. original = 250 Hz bei σ = 0,05, "
        "reference bei 200 Hz schließt die Übernahmen ein. CSV.gz mit package_sha256, "
        "grid, index_zero_based, time_s in Sekunden, truth (Reinsignal), observed "
        "(Messung), prediction (nativ an Messzeiten, sonst Baum), residual "
        "(prediction − truth), prediction_origin, status und reason. Signalwerte "
        "dimensionslos. Zeiten und Werte als verlustfreie Float64-Dezimalzahlen. "
        "Leere Vorhersagen bei Ausfall. csv_sha256 bindet die komprimierte Datei.",
    )
    return examples, common
