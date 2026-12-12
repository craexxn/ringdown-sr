"""Reconstruct the synthetic window pairs independently of the study generators."""

import argparse
import csv
import hashlib
import io
import json
import math
from pathlib import Path

import numpy as np

ARMS = ("ordinary", "known_covariance", "estimated_64s")
MISSING = {
    ("signal_200_4ms-ar1-16", "estimated_64s"),
    ("signal_200_4ms-ar1-21", "estimated_64s"),
    ("signal_250_6ms-ar1-18", "known_covariance"),
    ("signal_250_6ms-ar1-28", "known_covariance"),
}
ATOL = 64 * np.finfo(float).eps


def require(ok, label):
    if not ok:
        raise ValueError(f"Mismatch in {label}")


def digest(array):
    return hashlib.sha256(np.asarray(array, dtype="<f8").tobytes()).hexdigest()


def noise_window(seed, n, rho, scale):
    x = np.random.Generator(np.random.PCG64(seed)).standard_normal(n)
    if rho:
        gain = math.sqrt((1 - rho) * (1 + rho))
        for j in range(1, n):
            x[j] = rho * x[j - 1] + gain * x[j]
    # Preserve the original and supplement multiplications separately.
    return (0.05 * x) * scale


def verify(matrix, plan, rows):
    """Check all four strata, paired inputs, retained failures and native residuals."""
    records = {}
    for item in matrix["records"]:
        key = item["matrix_case_id"], item["matrix_condition"]
        if item["matrix_level"] == "reference" and key[1] in ARMS:
            require(key not in records, "duplicate reference package")
            records[key] = item
    ids = plan["case_order"]
    expected = {
        f"{signal}-{model}-{i:02d}"
        for signal in ("signal_200_4ms", "signal_250_6ms")
        for model, count in (("ar1", 30), ("white", 10))
        for i in range(1, count + 1)
    }
    require(len(ids) == 80 and set(ids) == expected, "block count and strata")
    require([row["case_id"] for row in rows] == ids, "block order")
    require(set(records) == {(cid, arm) for cid in ids for arm in ARMS}, "packages")
    checked = dict.fromkeys(ARMS, 0)
    largest = 0.0
    j = np.arange(205)
    t = j / 4096
    for row in rows:
        cid = row["case_id"]
        case = plan["cases"][cid]
        signal = case["signal_id"]
        f, tau = {"signal_200_4ms": (200, 0.004), "signal_250_6ms": (250, 0.006)}[
            signal
        ]
        rho = {"ar1": 0.65, "white": 0.0}[case["model"]]
        sigma = plan["signals"][signal]["levels"]["reference"]["sigma"]
        require(float(row["sigma"]) == sigma, cid + " sigma")
        scale = sigma / 0.05
        h = np.exp(-t / tau) * np.cos(2 * np.pi * f * t)
        ratio = math.fsum(h * h) / (205 * sigma**2)
        require(
            abs(float(row["power_ratio_205"]) - ratio) <= ATOL, cid + " power ratio"
        )
        noise = noise_window(case["noise_seed"], 205, rho, scale)
        require(
            np.array_equal(
                noise[:103], noise_window(case["noise_seed"], 103, rho, scale)
            ),
            cid + " noise prefix",
        )
        observed = h + noise
        cov = (0.05**2 * np.power(rho, np.abs(j[:, None] - j))) * (scale * scale)
        for field, a in (
            ("time_s", t),
            ("noise", noise),
            ("observed", observed),
            ("signal", h),
            ("covariance_true", cov),
        ):
            require(row[field + "_sha256"] == digest(a), cid + " " + field)
        # The leading triangular system is exactly the short-window whitening.
        w = np.linalg.solve(np.linalg.cholesky(cov), h)
        extra = (w[103:] @ w[103:]) / (w @ w)
        difference = abs(float(row["additional_information"]) - extra)
        require(difference <= ATOL, cid + " additional information")
        largest = max(largest, float(difference))
        for arm in ARMS:
            item = records[cid, arm]
            require(
                item["search_calls"] == item["planned_members"] == 4, cid + " starts"
            )
            training = item["reference_binding"]["training"]
            require(
                training["time_s"]["sha256"] == digest(t[:103])
                and training["truth"]["sha256"] == digest(h[:103]),
                cid + " training prefix",
            )
            primary = item["primary"]
            candidate = item["original_candidate"]
            if (cid, arm) in MISSING:
                require(
                    candidate is None
                    and item["status"] == "failed"
                    and primary["status"] == "not_available"
                    and primary["value"] is None
                    and row[arm]
                    == primary["reason"]
                    == "reference_width_exceeds_bound",
                    cid + " missing " + arm,
                )
                continue
            require(
                row[arm] == primary["status"] == "available"
                and item["status"] == "success"
                and primary["reason"] is None
                and math.isfinite(primary["value"])
                and candidate is not None,
                cid + " available " + arm,
            )
            prediction = np.asarray(candidate["prediction"])
            require(
                prediction.shape == (103,)
                and np.array_equal(observed[:103] - prediction, candidate["residual"]),
                cid + " residual " + arm,
            )
            checked[arm] += 1
    return {
        "blocks": len(rows),
        "packages": len(records),
        "missing": len(MISSING),
        "exact_residual_vectors": checked,
        "max_absolute_information_difference": largest,
        "absolute_information_tolerance": float(ATOL),
    }


def read_rows(result, main_hash, matrix_hash):
    """Reject partial runs and inconsistent receipts before comparing the data."""
    report = json.loads((result / "audit.json").read_text())
    raw = (result / "blocks.csv").read_bytes()
    require(
        report["format"] == "ringdown-sr-window-pairing-audit-1"
        and report["main_sha256"] == main_hash
        and report["matrix_sha256"] == matrix_hash
        and report["blocks_sha256"] == hashlib.sha256(raw).hexdigest()
        and report["paired_blocks"] == 80
        and report["replayed_main_inputs"] == 320
        and report["matrix_inventory"] == 800
        and report["replayed_reference_inputs"] == 240,
        "audit binding",
    )
    require(
        report["unavailable"]
        == {
            arm: {
                cid: "reference_width_exceeds_bound"
                for cid, method in MISSING
                if method == arm
            }
            for arm in ARMS
        },
        "missing packages",
    )
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8"))))


if __name__ == "__main__":
    from check_window_pairing import MAIN, MATRIX, read_transfers

    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("main", "matrix", "result"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    _, matrix, plan, _ = read_transfers(args.main, args.matrix)
    rows = read_rows(args.result, MAIN, MATRIX)
    print(json.dumps(verify(matrix, plan, rows), indent=2, allow_nan=False))
