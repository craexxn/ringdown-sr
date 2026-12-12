"""Known-answer controls for H1 metric normalization, timing grid and structure."""

import numpy as np
from budget import CASES, checked, inputs
from evaluate import axes, metrics, structural

from ringdown_sr.confirmed_profile import equation_tree
from ringdown_sr.losses import CovarianceLoss
from ringdown_sr.main_study_inputs import derive_common_inputs


def control(frequency, n, data, reference):
    grids = axes(data, frequency, n)
    np.testing.assert_array_equal(grids["irregular"][0], reference["main_time_s"])
    np.testing.assert_array_equal(grids["sample"][0][:103], reference["time_s"])
    weight = CovarianceLoss(data[f"covariance_{n}"])
    zero = {
        "tree": equation_tree("0.0"),
        "prediction": [0.0] * n,
        "loss": 0.0,
        "complexity": 1,
    }
    scores, _ = metrics(zero, grids, weight, data["noise"][:n])
    for key in [
        "nrmse25",
        "nrmse_full",
        "weighted_relative_error",
        "dense_nrmse",
        "irregular_nrmse",
    ]:
        if scores[key] != 1.0:
            raise ValueError(f"{key}: zero control must be exactly one.")
    if scores["corr_noise"] is not None:
        raise ValueError("Constant correlation must be undefined.")
    # Compare Cholesky whitening to the independently solved quadratic form.
    truth = grids["sample"][1]
    observed = data[f"observed_{frequency}"][:n]
    for residual in [truth, observed, observed - truth]:
        solve = np.linalg.solve(data[f"covariance_{n}"], residual)
        np.testing.assert_allclose(
            weight.mean_squared(residual), residual @ solve / n, rtol=2e-8, atol=0
        )


def main():
    checked()
    data = inputs()
    common, _ = derive_common_inputs()
    for name, (freq, n) in CASES.items():
        control(freq, n, data, common)
        print(name, "grid, null and covariance controls passed")
    for n in (103, 205):
        mode = structural(
            equation_tree("exp(-250.0 * t) * cos(1256.6370614359173 * t)"), n
        )
        if (
            mode["family_status"] != "proven_member"
            or mode["domain_status"] != "defined_everywhere"
        ):
            raise ValueError("Known ringdown missed.")
        pole = structural(equation_tree("1 / (t - 0.001)"), n)
        if pole["poles_ms"] != [1.0] or pole["family_status"] != "proven_nonmember":
            raise ValueError("Interior pole missed.")
    print("Both interval controls passed. No searches.")


if __name__ == "__main__":
    main()
