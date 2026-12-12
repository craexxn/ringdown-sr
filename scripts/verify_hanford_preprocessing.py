"""Audit the H1 pre-onset controls by SVD, ridge regression and direct solves."""

import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from hanford_preprocessing import SOURCE, read_strain
from scipy.linalg import eigvalsh

GRID = [
    0,
    1e-8,
    3e-8,
    1e-7,
    3e-7,
    1e-6,
    3e-6,
    1e-5,
    3e-5,
    1e-4,
    3e-4,
    0.001,
    0.01,
    0.05,
    0.1,
    0.2,
    0.5,
    1,
]
# A diagnostic margin for multiple float64 operations at the condition limit.
# This is a fixed cross-implementation check, not a forward-error guarantee.
TOL = 64 * np.finfo(float).eps * 1e8


def require(ok, label):
    if not ok:
        raise ValueError(f"Mismatch in {label}")


def compare_reference(path, summary, matrices, rows):
    """Check exact reproduction against the original 001 export on the same host."""
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    require(
        digest == "0f3a5aaffcbe7e9801520a972818b698860b78a0a47de97de9fcb8812aa5037d",
        "001 archive",
    )
    prefix = "hanford-preprocessing-001/results/"
    with ZipFile(io.BytesIO(raw)) as archive:
        original = json.loads(archive.read(prefix + "summary.json"))
        require(original["joint"] == summary["joint"], "001 joint")
        for key in ("linear_103", "linear_205"):
            case = dict(summary["cases"][key])
            del case["warnings"]
            require(case == original["cases"][key], "001 " + key)
        with np.load(
            io.BytesIO(archive.read(prefix + "matrices.npz")), allow_pickle=False
        ) as arrays:
            for key in ("joint", "forecast", "linear_103", "linear_205"):
                require(np.array_equal(arrays[key], matrices[key]), "001 matrix " + key)
        old = csv.DictReader(
            io.StringIO(archive.read(prefix + "controls.csv").decode())
        )
        require(
            [r for r in rows if r["arm"] == "linear"]
            == [r for r in old if r["arm"] == "linear"],
            "001 controls",
        )
    return digest


def audit(source, result, *, blocked=False, reference=None):
    """Reuse only the pinned archive reader, recomputing from the original samples."""
    strain = read_strain(source)
    receipt = json.loads((result / "run.json").read_text())
    require(receipt["input_sha256"] == SOURCE, "source binding")
    files = (
        "controls.csv",
        "diagnostic.pdf",
        "matrices.npz",
        "run.json",
        "summary.json",
    )
    if not blocked:
        files += ("tones.csv",)
    checks = [
        f"{hashlib.sha256((result / name).read_bytes()).hexdigest()}  {name}"
        for name in files
    ]
    require((result / "SHA256SUMS").read_text().splitlines() == checks, "checksums")
    require(strain.shape == (295 * 4096,) and strain.dtype == np.float64, "input")
    summary = json.loads((result / "summary.json").read_text())
    with np.load(result / "matrices.npz", allow_pickle=False) as archive:
        matrices = dict(archive)
    with (result / "controls.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    arms = ("linear", "blocked") if blocked else ("raw", "mean", "linear")
    cases = {f"{arm}_{n}" for arm in arms for n in (103, 205)}
    expected = cases | {"joint", "forecast"}
    if blocked:
        expected.add("residuals")
        for fold in range(8):
            expected.update({f"fold_joint_{fold}", f"fold_forecast_{fold}"})
    require(
        set(summary["cases"]) == cases and set(matrices) == expected,
        "cases",
    )
    require(len(rows) == len(cases) * 128, "row count")
    differences = {}

    def check(field, recorded, ref, *, scale=None, tol=TOL):
        value = np.asarray(recorded, dtype=float)
        require(value.shape == np.shape(ref) and np.all(np.isfinite(value)), field)
        delta = np.abs(value - ref)
        if scale is None:
            scale = np.maximum(1, np.abs(ref))
        scaled = float(np.max(delta / scale))
        require(scaled <= tol, f"{field}: scaled deviation {scaled:g} > {tol:g}")
        stats = differences.setdefault(field, {"absolute": 0, "scaled": 0})
        stats["absolute"] = max(stats["absolute"], float(np.max(delta)))
        stats["scaled"] = max(stats["scaled"], scaled)

    def estimate(key, train, valid, case):
        _, singular, vt = np.linalg.svd(train, full_matrices=False)
        eigen = singular**2 / len(train)
        powers = np.mean((valid @ vt.T) ** 2, axis=0)
        scores = []
        for alpha, row in zip(GRID, case["grid"], strict=True):
            require(row["alpha"] == alpha, key + " grid")
            lam = (1 - alpha) * eigen + alpha * eigen.mean()
            cond = lam[0] / lam[-1]
            # Rejected controls can be more ill-conditioned than the allowed fits.
            rejected = cond > 1e8
            check(
                "rejected_condition" if rejected else "condition",
                row["condition"],
                cond,
                tol=TOL * max(1, cond / 1e8),
            )
            if rejected:
                require(
                    row["score"] is None
                    and row["rejection"] == "condition_limit_exceeded",
                    key + " rejection",
                )
            else:
                score = np.sum(np.log(lam) + powers / lam)
                scores.append((score, alpha))
                require(row["rejection"] is None, key + " acceptance")
                check("score", row["score"], score)
        alpha = min(scores)[1]
        require(alpha == case["alpha"], key + " selected alpha")
        raw = (train.T @ train) / len(train)
        matrix = (1 - alpha) * raw + alpha * eigen.mean() * np.eye(len(eigen))
        stored = matrices[key]
        require(
            stored.dtype == np.float64
            and stored.shape == matrix.shape
            and np.isfinite(stored).all()
            and np.array_equal(stored, stored.T),
            key + " symmetric covariance",
        )
        spectrum = np.linalg.eigvalsh(stored)
        require(
            spectrum[0] > 0 and spectrum[-1] / spectrum[0] <= 1e8,
            key + " positive definite and conditioned",
        )
        check("covariance", stored, matrix, scale=np.max(np.abs(matrix)))
        # Bound the relative quadratic error even along low-variance directions.
        relative = eigvalsh(stored - matrix, matrix)
        check("directional_error", relative, np.zeros_like(relative))
        return matrix

    def samples(begin, count, step):
        indices = begin * 4096 + step * np.arange(count)[:, None] + np.arange(269)
        return strain[indices] * 1e20

    train, valid, control = (
        samples(32, 974, 269),
        samples(104, 128, 1024),
        samples(224, 128, 1024),
    )

    def forecast(training, record, joint_key, forecast_key):
        estimate(joint_key, training, valid, record)
        a = record["alpha"]
        # Ridge solution via an augmented design, no inversion of the normal matrix.
        x = np.sqrt(1 - a) * training
        penalty = np.sqrt(a * np.sum(training**2) / 269)
        design = np.vstack((x[:, :64], penalty * np.eye(64)))
        target = np.vstack((x[:, 64:], np.zeros((64, 205))))
        b = np.linalg.lstsq(design, target, rcond=None)[0].T
        check(forecast_key, matrices[forecast_key], b)
        return b

    b = forecast(train, summary["joint"], "joint", "forecast")
    coefficients = {
        "raw": np.zeros_like(b),
        "mean": np.full_like(b, 1 / 64),
        "linear": b,
    }
    if blocked:
        coefficients = {"linear": b, "blocked": b}
        residuals = np.empty((974, 205))
        # Independent boundaries for the six longer and two shorter folds.
        start = 0
        for fold, record in zip(range(8), summary["folds"], strict=True):
            stop = start + (122 if fold < 6 else 121)
            retained = np.vstack((train[: max(0, start - 122)], train[stop + 122 :]))
            require(
                (record["start"], record["stop"], record["fit_count"])
                == (start, stop, len(retained)),
                f"fold {fold} assignment",
            )
            local = forecast(
                retained, record, f"fold_joint_{fold}", f"fold_forecast_{fold}"
            )
            residuals[start:stop] = (
                train[start:stop] @ np.hstack((-local, np.eye(205))).T
            )
            start = stop
        check("residuals", matrices["residuals"], residuals)

    for arm, coeff in coefficients.items():
        operator = np.hstack((-coeff, np.eye(205)))
        for n in (103, 205):
            key = f"{arm}_{n}"
            info = summary["cases"][key]
            y, v, noise = (m @ operator[:n].T for m in (train, valid, control))
            if arm == "blocked":
                y = residuals[:, :n]
            c = estimate(key, y, v, info)
            group = [r for r in rows if r["arm"] == arm and int(r["n"]) == n]
            require(
                [int(r["index"]) for r in group] == list(range(128)), key + " indices"
            )
            require(
                all(
                    int(r["start_sample"]) == 224 * 4096 + 1024 * i + 64
                    for i, r in enumerate(group)
                ),
                key + " times",
            )
            q = np.sum(noise.T * np.linalg.solve(c, noise.T), axis=0) / n
            data = {
                "mean": noise.mean(1),
                "rms": np.linalg.norm(noise, axis=1) / np.sqrt(n),
                "centered_rms": noise.std(1),
                "q_per_sample": q,
            }
            check("q_per_sample", info["q_per_sample"], q.mean())
            warnings = [] if 0.75 <= q.mean() <= 1.25 else ["q_per_sample"]
            for field, column in [
                ("mean_rms", "mean"),
                ("total_rms", "rms"),
                ("centered_rms", "centered_rms"),
            ]:
                check(field, info[field], np.linalg.norm(data[column]) / np.sqrt(128))
            t = np.arange(n) / 4096
            for name, f, tau in [
                ("constant", 0, np.inf),
                ("f200", 200, 0.004),
                ("f250", 250, 0.006),
            ]:
                u = np.exp(-t / tau) * np.cos(2 * np.pi * f * t)
                w = np.linalg.solve(c, u)
                i = u @ w
                z = noise @ w / np.sqrt(i)
                data["z_" + name] = z
                check("information", info[name]["information"], i, scale=i)
                check("z_mean", info[name]["z_mean"], z.mean())
                check("z2_mean", info[name]["z2_mean"], z @ z / 128)
                if abs(z.mean()) > 0.30:
                    warnings.append(f"{name}.z_mean")
                if not 0.60 <= z @ z / 128 <= 1.40:
                    warnings.append(f"{name}.z2_mean")
                amp = np.linalg.norm(z) / np.sqrt(128 * i)
                check("amplitude_rms", info[name]["amplitude_rms"], amp, scale=amp)
                if n == 205:
                    j = u[:103] @ np.linalg.solve(c[:103, :103], u[:103])
                    check("extra_fraction", info[name]["extra_fraction"], 1 - j / i)
            if blocked:
                require(info["warnings"] == warnings, key + " warnings")
            for column, values in data.items():
                check("rows_" + column, [r[column] for r in group], values)
    report = {"tolerance": TOL, "rows": len(rows), "max_differences": differences}
    if blocked:
        for n in (103, 205):
            for field in ("total_rms", "mean_rms", "centered_rms"):
                require(
                    summary["cases"][f"linear_{n}"][field]
                    == summary["cases"][f"blocked_{n}"][field],
                    field + " pairing",
                )
    if reference is not None:
        require(blocked, "reference requires blocked comparison")
        report["exact_reference_sha256"] = compare_reference(
            reference, summary, matrices, rows
        )
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, type=Path)
    parser.add_argument("--result", required=True, type=Path)
    parser.add_argument(
        "--blocked", action="store_true", help="Audit blocked prediction 002"
    )
    parser.add_argument(
        "--reference",
        type=Path,
        help="Also require exact linear agreement with the 001 ZIP",
    )
    args = parser.parse_args()
    print(
        json.dumps(
            audit(
                args.archive,
                args.result,
                blocked=args.blocked,
                reference=args.reference,
            ),
            indent=2,
            allow_nan=False,
        )
    )
