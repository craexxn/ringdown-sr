"""Bind the historical main grid and one new held-out time per late stratum."""

import numpy as np

from ringdown_sr import assessment_sources as sources
from ringdown_sr import main_study_inputs as inputs
from ringdown_sr.background import pilot_generators

SEED = 2026112707
EARLY_SHA256 = "c09eff88de7965e58887346eda727584c98613b417a945df2d09ea130f6af01e"
LATE_SHA256 = "c43a50bc5fc1a18192486a5eabc27ac09ce368ad5f1e8e9751248fecffd224eb"
FULL_SHA256 = "c7509d5e2306a0f8183ff727b5dd813cd632a98eed2daf011a4ddabc0fb8d024"


def _check_seed():
    """Compare the late-grid stream with reserved streams, all data roles and seeds."""
    target = np.random.PCG64(SEED).state
    table = inputs._seed_table()
    used = set(table["reserved"].values())
    for purpose in ("scientific", "technical"):
        for spec in inputs.case_specs(purpose=purpose):
            used.update(
                [spec["background_seed"], spec["noise_seed"], *spec["search_seeds"]]
            )
            for rng in pilot_generators(
                spec["noise_seed"], spec["background_seed"]
            ).values():
                if rng.bit_generator.state == target:
                    raise ValueError("Repeated data stream for late grid")
    if SEED in table["excluded_values"] or any(
        np.random.PCG64(s).state == target for s in used
    ):
        raise ValueError("Repeated seed for late grid")


def evaluation_times(early):
    """Return all 2048 evaluation times, never to be passed to a search worker."""
    _check_seed()
    if (
        early.dtype != np.float64
        or early.shape != (1024,)
        or sources.fingerprint(early)["sha256"] != EARLY_SHA256
    ):
        raise ValueError("Changed historical main grid")
    rng = np.random.Generator(np.random.PCG64(SEED))
    late = 0.025 + ((np.arange(1024) + rng.random(1024)) / 1024) * 0.025
    full = np.concatenate((early, late))
    positions = full * 40960 - np.arange(2048)
    if (
        not np.all((0 < positions) & (positions < 1))
        or np.isin(full, np.arange(205) / 4096).any()
        or sources.fingerprint(late)["sha256"] != LATE_SHA256
        or sources.fingerprint(full)["sha256"] != FULL_SHA256
    ):
        raise ValueError("Changed extended evaluation grid")
    full.flags.writeable = False
    return full


if __name__ == "__main__":
    arrays, _ = inputs.derive_common_inputs()
    grid = evaluation_times(arrays["main_time_s"])
    for part in (grid[:1024], grid[1024:], grid):
        print(sources.fingerprint(part))
