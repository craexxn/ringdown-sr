"""Generate and verify the H1 case schedule, without reading any detector samples."""

import sys
from pathlib import Path

import window_comparison_grid as grid
from hanford_case_calibration import FS, LONG, SHORT, START
from hanford_e64_001.budget import SEEDS as DEVELOPMENT_SEEDS

from ringdown_sr import assessment_sources as sources
from ringdown_sr import main_study_inputs as synthetic
from ringdown_sr.confirmed_search import PROFILE, _seeds
from ringdown_sr.constant_diagnostic import backend_seed

PLAN = Path(__file__).resolve().parents[1] / "data/hanford_case_001.json"
PLAN_SHA256 = "e4595afc09e26e316e60922e2cc75e83b44a4189448ddbf1e24ea1e743fb9546"
PROTOCOL = PLAN.parents[1] / "docs/hanford_case_study_001.md"
PROTOCOL_SHA256 = "c5259974d632add7c41b31c7734d1b0ccf66eed49d9853069507bfbff7c067b6"
SIGNALS = {200: 0.004, 250: 0.006}
RESERVE = (272, 279)
ORDER = ((SHORT, "O"), (SHORT, "E64"), (LONG, "O"), (LONG, "E64"))


def _word(label):
    """First four SHA-256 bytes, big-endian, with unpadded decimal indices."""
    return int(sources.sha256(f"hanford-case-001/{label}".encode("ascii"))[:8], 16)


def _forbidden():
    table = synthetic._seed_table()
    prior = {s for seeds in DEVELOPMENT_SEEDS.values() for s in seeds}
    excluded = set(table["excluded_values"]) | set(table["reserved"].values())
    for purpose in ("scientific", "technical"):
        for spec in synthetic.case_specs(purpose=purpose):
            excluded.update((spec["noise_seed"], spec["background_seed"]))
            prior.update(spec["search_seeds"])
    return excluded | prior | {backend_seed(s) for s in prior} | {0, grid.SEED}


def schedule():
    """The two signals share a noise start. Each pair of arms shares four seeds."""
    used = _forbidden()
    blocks = []
    for block, second in enumerate(range(*RESERVE), 1):
        # The middle half of each second prevents overlap and lockstep GPS phases.
        offset = FS // 4 + _word(f"time/{block}") % (FS // 2)
        start = second * FS + offset
        if not second * FS <= start < start + LONG <= (second + 1) * FS:
            raise ValueError("Window outside its assigned H1 second.")
        cases = []
        for j, (f, tau) in enumerate(SIGNALS.items()):
            seeds = _seeds(
                [_word(f"search/{block}/{f}/{i}") % 2147483647 + 1 for i in range(1, 5)]
            )
            native = [backend_seed(s) for s in seeds]
            fresh = {*seeds, *native}
            if len(fresh) != 8 or fresh & used:
                raise ValueError("H1 search seed collision.")
            used.update(fresh)
            rotation = (block - 1 + 2 * j) % len(ORDER)
            cases.append(
                {
                    "frequency_hz": f,
                    "decay_time_s": tau,
                    "seeds": list(seeds),
                    "backend_seeds": native,
                    "packages": [
                        {"id": f"h1-{block:02d}-f{f}-n{n}-{arm}", "n": n, "arm": arm}
                        for n, arm in ORDER[rotation:] + ORDER[:rotation]
                    ],
                }
            )
        blocks.append(
            {
                "block": block,
                "gps_second": START + second,
                "sample_in_second": offset,
                "start_sample": start,
                "cases": cases,
            }
        )
    return {
        "format": "ringdown-sr-hanford-case-001",
        "profile": PROFILE,
        "sampling_hz": FS,
        "epoch_gps": START,
        "reserve_seconds": list(RESERVE),
        "phase_rad": 0.0,
        "blocks": blocks,
    }


def checked_schedule():
    if sources.sha256(PROTOCOL.read_bytes()) != PROTOCOL_SHA256:
        raise ValueError("Changed H1 case protocol.")
    value = schedule()
    raw = PLAN.read_bytes()
    if sources.sha256(raw) != PLAN_SHA256 or raw != sources.json_bytes(value):
        raise ValueError("Changed H1 case schedule.")
    return value


if __name__ == "__main__":
    sys.stdout.buffer.write(sources.json_bytes(schedule()))
