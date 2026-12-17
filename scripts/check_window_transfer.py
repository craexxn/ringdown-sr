"""Audit the pinned Manjaro 001 window transfers, without importing worker directories."""

import argparse
import io
import math
import tarfile
from pathlib import Path, PurePosixPath

import numpy as np
import window_assessment as assessment
import window_plots
import window_sources as inputs
from check_window_pairing import extended_arrays, index_reports, read_transfers
from run_window_comparison import _check_case

from ringdown_sr import assessment_sources as sources
from ringdown_sr import iteration_time
from ringdown_sr import main_study_inputs as study
from ringdown_sr.symbolic import evaluate_tree
from ringdown_sr.weighted_replay import candidate_evidence

COMMIT = "9b5719a23642ecd851a5495a32048cbc6e7fda9f"
LOG = "window-manjaro-001-run-20261213-051153Z-7jfnfq.log"
LOG_SHA256 = "2bdcab8d0ab038ece38ba62c7e0a2717ae831dc52ff80e54539d556acf706660"
TECH = "window-technical-manjaro-001"
RUN = "window-manjaro-001"


def require(condition, label):
    if not condition:
        raise ValueError(f"Window transfer mismatch: {label}")


def receipts(root):
    """The log pins both compressed archives even when the science file is absent."""
    raw = (root / LOG).read_bytes()
    require(sources.sha256(raw) == LOG_SHA256, "run log")
    require((root / "window.commit").read_bytes() == (COMMIT + "\n").encode(), "commit")
    rows = [
        sources.read_json(line) for line in raw.splitlines() if line.startswith(b"{")
    ]
    reports = [r for r in rows if "archives" in r]
    technical, repeat, science, last, verify = reports
    for other in (repeat, last):
        sources._same(technical, other, "Inconsistent technical replay.")
    sources._same(science, verify, "Inconsistent scientific replay.")
    for name, receipt in ((TECH, technical), (RUN, science)):
        for kind, suffix in (("transfer", "-auswertung.tar.gz"), ("full", ".zip")):
            item = receipt["archives"][kind]
            require(item["name"] == name + suffix, "archive name")
            expected = item["sha256"] + "  " + name + suffix + "\n"
            require(
                (root / (name + suffix + ".sha256")).read_bytes() == expected.encode(),
                "sidecar",
            )
    return technical, science


def read_transfer(root, name, receipt, *, technical_name=TECH):
    """Authenticate compressed bytes first. Hash members without extracting paths."""
    archive = receipt["archives"]["transfer"]
    raw = (root / archive["name"]).read_bytes()
    require(
        len(raw) == archive["bytes"] and sources.sha256(raw) == archive["sha256"], name
    )
    files = {}
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz") as stream:
        for member in stream:
            path = PurePosixPath(member.name)
            require(
                path.is_relative_to(name) and ".." not in path.parts, "archive path"
            )
            if member.isdir():
                continue
            key = path.relative_to(name).as_posix()
            require(member.isfile() and key not in files, "archive member")
            files[key] = stream.extractfile(member).read()
    manifest = files.pop("SHA256SUMS")
    expected = "".join(
        f"{sources.sha256(data)}  {key}\n" for key, data in files.items()
    )
    require(manifest == expected.encode(), "internal SHA256SUMS")
    registration = sources.read_json(files.pop("registration.json"))
    checksums = sources.read_json(files.pop("final/checksums.json"))
    sources._same(
        {"final/" + key: digest for key, digest in checksums.items()},
        {k: sources.sha256(data) for k, data in files.items()},
        "Wrong final inventory.",
    )
    document = files.pop("final/results.json")
    require(sources.sha256(document) == receipt["results_sha256"], "results.json")
    report = sources.read_json(document)
    require(
        report["registration_sha256"] == inputs._digest(registration), "registration"
    )
    require(
        report["status"] == "completed"
        and report["technical"] is (name == technical_name),
        "run scope",
    )
    for field in (
        "numerical_environment",
        "new_package_costs",
        "successful_packages",
        "search_calls",
        "technical",
    ):
        sources._same(report[field], receipt[field], field)
    return registration, report, files


def _check_sources(runtime, commit=COMMIT):
    software = runtime["software"]
    require(software["software_commit"] == commit, "execution commit")
    cache = sources.GitFileCache()
    names = set()
    for group in (software["source_sha256"], runtime["controller_sha256"]):
        for name, digest in group.items():
            require(sources.sha256(cache(commit, name)) == digest, name)
            names.add(name)
    return len(names)


def _science_cases(main, matrix):
    """Reconstruct long observations from the two earlier evaluation transfers only."""
    baseline, old, plan, bindings = read_transfers(main, matrix)
    specs = {s["id"]: s for s in study.case_specs()}
    common, _ = study.derive_common_inputs()
    _, previous = index_reports(baseline, old, plan, bindings, specs, common)
    full = inputs.grid.evaluation_times(common["main_time_s"])
    cases, rows = [], []
    for cid, spec in specs.items():
        signal = spec["signal_id"]
        sigma = inputs.SIGMA[signal]
        case = {
            "case_id": cid,
            "signal": signal,
            "noise": spec["noise_model"],
            "seeds": spec["search_seeds"],
            "short": previous[cid, "reference", "known_covariance"],
            "arrays": {
                **study.common_for_case(common, spec),
                **extended_arrays(spec, sigma),
                "full_time_s": full,
            },
        }
        cases.append(case)
        rows.append(inputs._row(case, sigma, spec["correlation"], previous))
    inputs._check_audit(rows)
    inputs.verify_window_pairing.verify(old, plan, rows)
    return cases


def differences(case, arm, n):
    """Recompute the selected loss by innovations and the primary norm by hypot."""
    candidate = arm["candidate"]
    if candidate is None:
        return None
    arrays = case["arrays"]
    covariance = arrays["covariance_true"][:n, :n].copy()
    # Julia's default Symmetric Cholesky consumes the upper triangle.
    # A lower-triangle decomposition can have different last bits.
    evidence = candidate_evidence(
        candidate,
        arrays["time_s"][:n],
        arrays["observed"][:n],
        covariance,
        native_factor=np.linalg.cholesky(covariance, upper=True).T,
    )
    sources._same(evidence, candidate["loss_replay"], "Changed loss evidence.")
    sources._same(
        evidence["prediction_replay"],
        candidate["prediction_replay"],
        "Changed prediction proof.",
    )
    require(evidence["table_loss"] == candidate["table_loss"], "training table loss")
    sigma = inputs.SIGMA[case["signal"]]
    rho = 0.65 if case["noise"] == "ar1" else 0.0
    residual = arrays["observed"][:n] - np.array(candidate["prediction"])
    require(
        residual.shape == (n,) and np.array_equal(residual, candidate["residual"]),
        "native residual",
    )
    z = [residual[0] / sigma]
    scale = sigma * math.sqrt(1 - rho**2)
    z.extend((residual[1:] - rho * residual[:-1]) / scale)
    native = candidate["native_whitened_residual"]
    loss = math.fsum(float(x) ** 2 for x in z) / n
    primary = arm["errors"]["main"]["relative_l2"]
    delta = None
    if primary is not None:
        truth = arrays["main_truth"]
        pred = evaluate_tree(candidate["tree"], arrays["main_time_s"])
        delta = abs(math.hypot(*(pred - truth)) / math.hypot(*truth) - primary)
    return {
        "max_absolute_whitening_difference": max(
            abs(float(a) - b) for a, b in zip(z, native, strict=True)
        ),
        "absolute_loss_difference": abs(loss - candidate["loss"]),
        "absolute_primary_difference": delta,
    }


def _compare_files(files, generated, prefix):
    for name, data in generated.items():
        key = prefix + name
        require(files.pop(key, None) == data, key)


def _check_members(package):
    """Match the four member labels to the published selection or width failure."""
    statuses = package["member_statuses"]
    require(len(statuses) == 4, "members")
    width = []
    for i, status in enumerate(statuses):
        if status == "reference_width_indeterminate":
            width.append(i)
        else:
            require(status == "completed", "member status")
    sources._same(width, package["reference_width_members"], "Wrong width members.")
    member, path = package["selected_member"], package["selected_candidate_path"]
    if width:
        require(
            package["status"] == "failed"
            and package["reason"] == "reference_width_exceeds_bound"
            and member is None
            and path is None,
            "withheld selection",
        )
    else:
        require(
            package["status"] == "success"
            and type(member) is int
            and 0 <= member < 4
            and path == f"member-{member + 1:02d}/result.json",
            "selected member",
        )


def replay(registration, report, files, cases):
    """Reassess the original selection, keeping unavailable endpoints unavailable."""
    technical = report["technical"]
    manifest = registration["inputs"]
    require([c["case_id"] for c in cases] == manifest["case_order"], "case order")
    records = report["records"]
    outputs = {}
    for case, record in zip(cases, records, strict=True):
        cid = case["case_id"]
        _check_case(case, manifest)
        package = record["package"]
        require(package["search_calls"] == (1 if technical else 4), "calls")
        candidate = record["long"]["candidate"]
        require(
            package["status"] == ("failed" if candidate is None else "success"),
            "selection",
        )
        if not technical:
            _check_members(package)
            ledger = report["attempts"][cid]
            require(ledger[-1]["outcome"] == "completed", "last attempt")
            require(
                inputs._digest({**package, "candidate": candidate})
                == ledger[-1]["assessment_sha256"],
                "attempt",
            )
        computed = assessment.assess(case, candidate, reason=package["reason"])
        sources._same(
            {**computed, "package": package}, record, f"Assessment changed: {cid}"
        )
        outputs[cid] = {"long": differences(case, record["long"], 205)}
        if not technical:
            outputs[cid]["short"] = differences(case, record["short"], 103)
        _compare_files(
            files, window_plots.plot_files(case, record), f"final/plots/{cid}/"
        )
    packages = [r["package"] for r in records]
    require(
        sum(p["search_calls"] for p in packages) == report["search_calls"], "all calls"
    )
    require(
        sum(p["status"] == "success" for p in packages)
        == report["successful_packages"],
        "successes",
    )
    sources._same(
        iteration_time.cost_totals(packages), report["new_package_costs"], "New costs."
    )
    if not technical:
        sources._same(
            iteration_time.cost_totals([r["short"] for r in records]),
            report["historical_package_costs"],
            "Short costs.",
        )
        sources._same(
            assessment.summarize(records), report["summary"], "Summary changed."
        )
        _compare_files(files, window_plots.summary_files(records), "final/plots/")
    require(not files, "unexpected final files")
    return outputs


def audit(root, *, main=None, matrix=None):
    if (main is None) != (matrix is None):
        raise ValueError("Both historical transfers are needed together.")
    tech, science = receipts(root)
    registration, report, files = read_transfer(root, TECH, tech)
    manifest, cases = inputs.prepare(technical=True)
    sources._same(registration["inputs"], manifest, "Technical inputs.")
    result = {
        "commit": COMMIT,
        "log_sha256": LOG_SHA256,
        "distinct_source_files": _check_sources(registration["runtime"]),
        "technical": replay(registration, report, files, cases),
        "technical_transfer_sha256": tech["archives"]["transfer"]["sha256"],
        "scientific_transfer_checked": main is not None,
    }
    if main is not None:
        from window_rank import check

        reg, run, files = read_transfer(root, RUN, science)
        sources._same(reg["runtime"], registration["runtime"], "Execution environment.")
        sources._same(reg["gate"], tech, "Technical evidence.")
        result["scientific_transfer_sha256"] = science["archives"]["transfer"]["sha256"]
        result["science"] = replay(reg, run, files, _science_cases(main, matrix))
        result["rank"] = {
            r["case_id"]: {
                key: check(r[key]["candidate"]["tree"], long=key == "long")
                if r[key]["candidate"] is not None
                else None
                for key in ("short", "long")
            }
            for r in run["records"]
        }
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "root", type=Path, help="Directory with the uploaded files of run 001."
    )
    parser.add_argument("--main", type=Path, help="Historical 002 evaluation transfer.")
    parser.add_argument(
        "--matrix", type=Path, help="Historical matrix evaluation transfer."
    )
    args = parser.parse_args()
    print(
        sources.json_bytes(
            audit(args.root, main=args.main, matrix=args.matrix)
        ).decode(),
        end="",
    )
