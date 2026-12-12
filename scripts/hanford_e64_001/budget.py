"""External H1 E64 driver for the four registered standard search packages."""

import argparse
import hashlib
import io
import json
import os
import time
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

from ringdown_sr import confirmed_search as search
from ringdown_sr.pilot import _provenance

BASE = Path(__file__).resolve().parents[1]
COMMIT = "0879ee6ffa780cabff090887526da4cef9533185"
PLAN = "b82057fb45443a7fe684866418995b95518b70ec1ed0343187477d01cd364deb"
NPZ = "159131c5817b830e127c7ec326de18e1685b04d463344123727d18f67585f43f"
PREVIOUS = "28c706d5ae074ee8644bcb9ced630f0f2f748d50d9bda16b1139a1f76df82717"
SEEDS = {
    200: [159810800, 889462860, 1586108337, 668049722],
    250: [1270129815, 8372531, 1609775466, 537961797],
}
CASES = {f"f{f}-n{n}-E64": (f, n) for f in SEEDS for n in (103, 205)}


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def write(path, data):
    with path.open("x", encoding="utf-8") as file:
        json.dump(data, file, indent=2, allow_nan=False)
        file.write("\n")


def inputs():
    source = _provenance()["git"]
    if source["commit"] != COMMIT or source["dirty"] is not False:
        raise ValueError("Requires registered clean checkout")
    raw = (BASE / "inputs/hanford-pysr-eingaben-001.npz").read_bytes()
    if (
        digest(raw) != NPZ
        or digest((BASE / "protokoll.md").read_bytes()) != PLAN
        or digest((BASE / "inputs/tasks.json").read_bytes()) != PREVIOUS
    ):
        raise ValueError("Unbound input, technical reference or preregistration")
    with np.load(io.BytesIO(raw), allow_pickle=False) as archive:
        data = dict(archive)
    if not np.array_equal(data["time_s"], np.arange(205) / 4096):
        raise ValueError("Unexpected time axis")
    return data


def prepare(data):
    packages = {}
    for name, (freq, n) in CASES.items():
        arrays = search._arrays(
            data["time_s"][:n], data[f"observed_{freq}"][:n], data[f"covariance_{n}"]
        )
        if not np.array_equal(
            data[f"truth_{freq}"][:n] + data["noise"][:n], arrays["observed"]
        ):
            raise ValueError("Unexpected observation")
        seeds = search._seeds(SEEDS[freq])
        for i in [2, 3, 4]:
            token = f"hanford-e64-001/{freq}/{i}".encode()
            if seeds[i - 1] != int(digest(token)[:8], 16) % 2147483647 + 1:
                raise ValueError("Incorrect derived seed")
        packages[name] = arrays
    binding = {
        "source": COMMIT,
        "protocol": PLAN,
        "driver": digest(Path(__file__).read_bytes()),
        "previous": PREVIOUS,
        "npz": NPZ,
        "packages": {
            case: {"inputs": search._fingerprints(arr), "seeds": SEEDS[CASES[case][0]]}
            for case, arr in packages.items()
        },
    }
    return packages, binding


def checked():
    arrays, binding = prepare(inputs())
    if binding != json.loads((BASE / "binding.json").read_bytes()):
        raise ValueError("H1 input binding changed")
    return arrays


def now():
    return datetime.now(UTC).isoformat()


def execute(case, arrays):
    root = BASE / "originals" / case
    write(
        BASE / (case + "-start.json"),
        {"case": case, "at": now(), "cpus": sorted(os.sched_getaffinity(0))},
    )
    t = time.monotonic()
    record = {"case": case}
    try:
        result = search.run_confirmed_package(
            **arrays[case], seeds=SEEDS[CASES[case][0]], output=root, technical=False
        )
        record["status"] = result.status
        record["selected_member_zero_based"] = result.selected_member
        record["costs"] = result.costs
    except BaseException as e:
        record.update(status="aborted", error=f"{type(e).__name__}: {e}")
        raise
    finally:
        record.update(wall_seconds=time.monotonic() - t, at=now())
        write(BASE / (case + "-end.json"), record)
        print(record, flush=True)


def verify(case, arrays):
    folder = BASE / "originals" / case
    report = search.verify_confirmed_package(folder)
    if (
        report["technical"]
        or report["seeds"] != SEEDS[CASES[case][0]]
        or report["input_fingerprints"] != search._fingerprints(arrays[case])
        or report["software"]["software_commit"] != COMMIT
        or report["search_calls"] != 4
        or report["profile"] != "r4x1000-local300x5-v1"
    ):
        raise ValueError("Invalid search configuration")
    with np.load(folder / "inputs.npz", allow_pickle=False) as package:
        for key, value in arrays[case].items():
            actual = package[key]
            if (
                actual.shape != value.shape
                or actual.dtype != value.dtype
                or actual.tobytes() != value.tobytes()
            ):
                raise ValueError(f"{case}: changed {key}")
    print(
        case,
        report["package_status"],
        [row["status"] for row in report["members"]],
        flush=True,
    )
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "run", "verify"])
    parser.add_argument("case", nargs="?", choices=CASES)
    args = parser.parse_args()
    if args.action == "prepare":
        _, binding = prepare(inputs())
        write(BASE / "binding.json", binding)
        print("Four matched H1 E64 packages bound, no searches.")
        return
    arrays = checked()
    if args.action == "run":
        if args.case is None:
            parser.error("Choose one of the registered cases")
        execute(args.case, arrays)
    else:
        for case in [args.case] if args.case else CASES:
            verify(case, arrays)


if __name__ == "__main__":
    main()
