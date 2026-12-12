"""Cross-check both technical K fronts via the stationary AR(1) innovations."""

import argparse
import json
import math
from pathlib import Path

import numpy as np


def differences(observed, candidate, sigma):
    """Report discrepancies from native whitening without a Cholesky solve."""
    prediction = candidate["prediction"]
    native = candidate["native_whitened_residual"]
    if len(prediction) != 205 or len(native) != 205:
        raise ValueError("Expected 205 predictions and whitened residuals.")
    r = [float(y) - p for y, p in zip(observed, prediction, strict=True)]
    scale = sigma * math.sqrt(1 - 0.65**2)
    z = [r[0] / sigma, *((r[j] - 0.65 * r[j - 1]) / scale for j in range(1, 205))]
    if not all(map(math.isfinite, [*z, *native, candidate["loss"]])):
        raise ValueError("Nonfinite technical input or result.")
    loss = math.fsum(x * x for x in z) / 205
    return {
        "max_absolute_whitening_difference": max(
            abs(x - y) for x, y in zip(z, native, strict=True)
        ),
        "absolute_loss_difference": abs(loss - candidate["loss"]),
    }


def check(root):
    """Read an already verified technical run. Never replace a native selection."""
    report = json.loads((root / "final/results.json").read_bytes())
    ids = ("signal_200_4ms-technical-ar1", "signal_250_6ms-technical-ar1")
    if report["technical"] is not True or [
        r["case_id"] for r in report["records"]
    ] != list(ids):
        raise ValueError("Expected both technical AR(1) slots.")
    result = {}
    for record, sigma in zip(
        report["records"], (0.05, 0.05938553758660309), strict=True
    ):
        cid = record["case_id"]
        directory = root / "slots" / cid
        front = json.loads((directory / "result.json").read_bytes())
        candidates = front["candidates"]
        index = min(
            range(len(candidates)),
            key=lambda i: (candidates[i]["loss"], candidates[i]["complexity"], i),
        )
        if (
            index != front["selected_index"]
            or index != record["package"]["selected_index"]
            or candidates[index] != record["long"]["candidate"]
        ):
            raise ValueError("Technical front and published selection disagree.")
        with np.load(directory / "inputs.npz", allow_pickle=False) as data:
            observed = data["observed"]
        result[cid] = [differences(observed, c, sigma) for c in candidates]
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    print(json.dumps(check(parser.parse_args().root), indent=2, allow_nan=False))
