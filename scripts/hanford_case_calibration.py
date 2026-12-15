"""Reconstruct the original raw H1 E64 calibration without loading any injection data."""

import hashlib
import io
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from hanford_preprocessing import ALPHAS, FS, LONG, SHORT, SOURCE, fit, summarize
from scipy.signal import periodogram

START = 1260703366
ROLES = {"train": (32, 96), "validation": (104, 136), "control": (224, 256)}
FREQUENCIES = (200, 250)


class CalibrationError(ValueError):
    """Preserve all control results when a predeclared limit fails."""

    def __init__(self, summary):
        self.summary = summary
        super().__init__("H1 calibration failed: " + ", ".join(summary["failures"]))


def _prefix(stream):
    """Read only the little-endian NPY payload through the end of the controls."""
    if np.lib.format.read_magic(stream) != (1, 0):
        raise ValueError("Unexpected H1 NPY version.")
    shape, fortran, dtype = np.lib.format.read_array_header_1_0(stream)
    if shape != (295 * FS,) or fortran or dtype != np.dtype("<f8"):
        raise ValueError("Unexpected H1 strain layout.")
    size = ROLES["control"][1] * FS * dtype.itemsize
    payload = stream.read(size)
    if len(payload) != size:
        raise ValueError("Incomplete H1 strain prefix.")
    return np.frombuffer(payload, dtype=dtype)


def _read(archive):
    # The digest binds the compressed ZIP and the mask bit ordering in manifest.json.
    raw = archive.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SOURCE:
        raise ValueError("Unexpected H1 archive SHA-256.")
    with ZipFile(io.BytesIO(raw)) as z:
        # DATA, CBC CAT1/2, Burst CAT1/2/3 and all five injection clearances.
        for name, mask in (("dq", 0b1110111), ("inj", 0b11111)):
            with z.open(f"{START}/{name}.npy") as stream:
                flags = np.load(stream, allow_pickle=False)
            if (
                flags.shape != (295,)
                or flags.dtype != np.dtype("<u4")
                or not np.all((flags[32:279] & mask) == mask)
            ):
                raise ValueError(f"Missing H1 {name} clearance in [32, 279).")
        with z.open(f"{START}/strain.npy") as stream:
            strain = _prefix(stream)
    roles = {key: strain[a * FS : b * FS] * 1e20 for key, (a, b) in ROLES.items()}
    if not all(np.isfinite(x).all() for x in roles.values()):
        raise ValueError("Nonfinite H1 calibration data.")
    return roles


def _bands(roles):
    """One-sided PSD with 1 Hz bins. Demeaning applies only to this diagnostic."""
    seconds = np.concatenate([roles[name] for name in ROLES]).reshape(-1, FS)
    _, psd = periodogram(seconds, fs=FS, window="hann", detrend="constant")
    ratios = {}
    for f in FREQUENCIES:
        amplitudes = np.sqrt(psd[:, f - 20 : f + 20].sum(axis=1))
        blocks = np.median(amplitudes.reshape(-1, 8), axis=1)
        reference = np.median(blocks[:8])
        if not np.isfinite(reference) or reference <= 0:
            raise ValueError("Invalid training band reference.")
        ratios[f"f{f}"] = (blocks / reference).tolist()
    return ratios


def _check(summary):
    failures = []
    for n in (SHORT, LONG):
        case = summary["cases"][str(n)]
        if not 0.75 <= case["q_per_sample"] <= 1.25:
            failures.append(f"{n}.q_per_sample")
        # The constant projection is descriptive, not a gate under the original plan.
        for f in FREQUENCIES:
            direction = case[f"f{f}"]
            if not abs(direction["z_mean"]) <= 0.30:
                failures.append(f"{n}.f{f}.z_mean")
            if not 0.60 <= direction["z2_mean"] <= 1.40:
                failures.append(f"{n}.f{f}.z2_mean")
    for f in FREQUENCIES:
        ratios = summary["band_ratios"][f"f{f}"]
        if len(ratios) != 16 or not all(0.75 <= r <= 1.25 for r in ratios):
            failures.append(f"f{f}.band_ratios")
    summary.update(passed=not failures, failures=failures)
    if failures:
        raise CalibrationError(summary)
    json.dumps(summary, allow_nan=False)


def calibrate(archive: Path) -> tuple[dict, dict[int, np.ndarray]]:
    """Return original E64 diagnostics and separate matrices in (10^-20 strain)^2."""
    roles = _read(archive)
    train = roles["train"]
    summary = {
        "source_sha256": SOURCE,
        "roles_s": {name: list(pair) for name, pair in ROLES.items()},
        "variance": float(np.var(train)),
        "band_ratios": _bands(roles),
        "alpha_candidates": list(ALPHAS),
        "cases": {},
    }
    matrices = {}
    for n in (SHORT, LONG):
        # No 64-sample pre-onset shift. The raw protocol starts at each role boundary.
        count, rest = divmod(train.size, n)
        rows = train[: count * n].reshape(count, n)
        validation, control = (
            roles[name].reshape(128, FS // 4)[:, :n]
            for name in ("validation", "control")
        )
        matrices[n], grid = fit(rows, validation)
        checks, _ = summarize(control, matrices[n])
        summary["cases"][str(n)] = {
            "train_count": count,
            "train_remainder": rest,
            "validation_count": len(validation),
            "control_count": len(control),
            **grid,
            **checks,
        }
    _check(summary)
    return summary, matrices
