"""Reproduce the two Manjaro H1 transfers from the original H1 and E64 inputs.

This checks the reported selections. The transfer omits worker fronts, so the
original on-host verification remains the source for the competition and failure.
"""

import argparse
import sys
from contextlib import redirect_stdout
from pathlib import Path

import check_window_transfer as transfer
import hanford_assessment as assessment
import hanford_inputs
import hanford_plots
import numpy as np
from main_study_resume_cases import _digest

from ringdown_sr import assessment_sources as sources
from ringdown_sr import iteration_time
from ringdown_sr.weighted_replay import candidate_evidence

COMMIT = "166d944141b63e84acaf58e69b8a074c5c0cb2c9"
TECH = "hanford-case-technical-manjaro-001"
RUN = "hanford-case-manjaro-001"
LOGS = {
    TECH
    + "-technical-20261215-150041Z-2wHQ31.log": "883fbf8f996de612de34c7d5e16966480cc33de425105aa87205cb15450eb902",
    RUN
    + "-run-20261215-150926Z-QtnvQi.log": "12dfd89a42455b12113d8dac2b2305506a625be4ca0635c6264303d0fde6dd6f",
}


def receipts(root):
    """Match both technical replays, the two scientific reports and all sidecars."""
    if (root / "hanford.commit").read_bytes() != (COMMIT + "\n").encode():
        raise ValueError("Wrong H1 execution commit.")
    reports = []
    for name, digest in LOGS.items():
        raw = (root / name).read_bytes()
        if sources.sha256(raw) != digest:
            raise ValueError("Changed H1 log: " + name)
        reports.extend(
            sources.read_json(line)
            for line in raw.splitlines()
            if line.startswith(b'{"archives":')
        )
    tech, replay, gate, run, last_gate, verify = reports
    for other in (replay, gate, last_gate):
        sources._same(tech, other, "Inconsistent H1 technical verification.")
    sources._same(run, verify, "Inconsistent H1 scientific verification.")
    for name, receipt in ((TECH, tech), (RUN, run)):
        for kind, suffix in (("transfer", "-auswertung.tar.gz"), ("full", ".zip")):
            item = receipt["archives"][kind]
            expected = f"{item['sha256']}  {name}{suffix}\n".encode()
            sidecar = root / (name + suffix + ".sha256")
            if item["name"] != name + suffix or sidecar.read_bytes() != expected:
                raise ValueError("Wrong H1 archive receipt: " + name)
    return tech, run


def check_selection(record, attempts):
    """Check all four statuses, the withheld selection and the attempt digest."""
    package = record["package"]
    transfer._check_members(package)
    if (
        package["search_calls"] != 4
        or (record["candidate"] is None) != (package["status"] == "failed")
        or len(attempts) != 1
        or attempts[0]["outcome"] != "completed"
        or attempts[0]["assessment_sha256"]
        != _digest({**package, "candidate": record["candidate"]})
    ):
        raise ValueError("Inconsistent original H1 attempt: " + record["case_id"])


def check_loss(case, candidate):
    """Recheck the native vector, MPFR evidence and Julia upper-triangle factor."""
    a = case["arrays"]
    covariance = a["covariance"] if case["arm"] == "E64" else None
    factor = (
        None if covariance is None else np.linalg.cholesky(covariance, upper=True).T
    )
    evidence = candidate_evidence(
        candidate, a["time_s"], a["observed"], covariance, native_factor=factor
    )
    sources._same(evidence, candidate["loss_replay"], "Changed H1 loss proof.")
    sources._same(
        evidence["prediction_replay"],
        candidate["prediction_replay"],
        "Changed H1 prediction proof.",
    )
    if evidence["table_loss"] != candidate["table_loss"] or not np.array_equal(
        a["observed"] - candidate["prediction"], candidate["residual"]
    ):
        raise ValueError("Changed H1 loss table or native residual.")


def replay(report, cases, files):
    technical = report["technical"]
    records = report["records"]
    count = len(files)
    ids = {c["case_id"] for c in cases}
    if (
        set(report["attempts"]) != (set() if technical else ids)
        or set(report["slot_sha256"]) != ids
    ):
        raise ValueError("Incomplete H1 slot inventory.")
    for case, record in zip(cases, records, strict=True):
        cid = case["case_id"]
        package = record["package"]
        candidate = record["candidate"]
        if technical:
            if (
                package["search_calls"] != 1
                or candidate is None
                or package["status"] != "success"
            ):
                raise ValueError("Missing H1 technical output.")
        else:
            check_selection(record, report["attempts"][cid])
        if candidate is not None:
            check_loss(case, candidate)
        computed = assessment.assess(case, candidate, reason=package["reason"])
        sources._same(
            {**computed, "package": package}, record, "Changed H1 assessment: " + cid
        )
        transfer._compare_files(
            files, hanford_plots.plot_files(case, computed), f"final/plots/{cid}/"
        )

    packages = [r["package"] for r in records]
    if (
        sum(p["search_calls"] for p in packages) != report["search_calls"]
        or sum(p["status"] == "success" for p in packages)
        != report["successful_packages"]
    ):
        raise ValueError("Inconsistent H1 counts.")
    sources._same(
        iteration_time.cost_totals(packages),
        report["new_package_costs"],
        "Changed H1 costs.",
    )
    if not technical:
        sources._same(
            assessment.summarize(records), report["summary"], "Changed H1 contrasts."
        )
        transfer._compare_files(
            files, hanford_plots.summary_files(records), "final/plots/"
        )
    if files:
        raise ValueError("Unexpected H1 plot data.")
    return count


def audit(root, measurements, development):
    technical, science = receipts(root)
    result = {"commit": COMMIT}
    for name, receipt in ((TECH, technical), (RUN, science)):
        reg, report, files = transfer.read_transfer(
            root, name, receipt, technical_name=TECH
        )
        if name == TECH:
            runtime = reg["runtime"]
            result["distinct_sources"] = transfer._check_sources(runtime, COMMIT)
        else:
            sources._same(reg["runtime"], runtime, "Changed H1 software.")
            sources._same(
                report["numerical_environment"],
                technical["numerical_environment"],
                "Changed H1 environment.",
            )
        sources._same(
            reg["gate"],
            None if name == TECH else technical,
            "Changed H1 technical gate.",
        )
        with redirect_stdout(sys.stderr):
            manifest, cases = hanford_inputs.prepare(
                technical=name == TECH,
                measurements=measurements,
                development=development,
            )
        sources._same(manifest, reg["inputs"], "Changed H1 inputs.")
        result[name] = {
            "transfer_sha256": receipt["archives"]["transfer"]["sha256"],
            "results_sha256": receipt["results_sha256"],
            "plot_files": replay(report, cases, files),
            "selections": report["successful_packages"],
            "unavailable": [
                r["case_id"] for r in report["records"] if r["candidate"] is None
            ],
        }
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("root", "measurements", "development"):
        parser.add_argument(name, type=Path)
    sys.stdout.buffer.write(sources.json_bytes(audit(**vars(parser.parse_args()))))
