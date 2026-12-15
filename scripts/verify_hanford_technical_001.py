"""Reassess the eight archived technical selections without running PySR."""

import argparse
import json
from pathlib import Path

import hanford_assessment as assessment
import hanford_inputs
import hanford_plots

from ringdown_sr import assessment_sources as sources


def check(root, measurements, development):
    manifest, cases = hanford_inputs.prepare(
        technical=True, measurements=measurements, development=development
    )
    reg = sources.read_json((root / "registration.json").read_bytes())
    original = sources.read_json((root / "final/results.json").read_bytes())
    if (
        reg["runtime"]["software"]["software_commit"]
        != "496ae26a50213f51f9b68fedba7de6f06823a861"
        or original["technical"] is not True
        or original["search_calls"] != 8
        or original["registration_sha256"] != sources.sha256(sources.json_bytes(reg))
    ):
        raise ValueError("Expected the verified H1 cloud development run 001.")
    sources._same(reg["inputs"], manifest, "Changed H1 development inputs.")
    changes = []
    count = 0
    for case, saved in zip(cases, original["records"], strict=True):
        saved.pop("package")
        fresh = assessment.assess(case, saved["candidate"], reason=saved["reason"])
        cid = case["case_id"]
        for name, raw in hanford_plots.plot_files(case, fresh).items():
            if (root / "final/plots" / cid / name).read_bytes() != raw:
                raise ValueError(f"Changed H1 development plot: {cid}/{name}")
        for group, roles in [
            ("edges_ms", ("0", "25", "50")),
            ("errors", ("extra", "extra_training")),
        ]:
            for role in roles:
                if role not in saved[group]:
                    continue
                for field in ("rms_over_amplitude", "max_over_amplitude"):
                    before = saved[group][role].pop(field)
                    after = fresh[group][role].pop(field)
                    count += 1
                    if before != after:
                        changes.append(
                            [
                                cid,
                                group,
                                role,
                                field,
                                before,
                                after,
                                abs(after - before),
                            ]
                        )
        sources._same(
            saved, fresh, f"Unexpected change beyond edge or late metrics: {cid}"
        )
    print(
        json.dumps(
            {
                "compared": count,
                "changed": len(changes),
                "max_abs": max((x[-1] for x in changes), default=0),
                "differences": changes,
            },
            allow_nan=False,
        )
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("root", "measurements", "development"):
        parser.add_argument(name, type=Path)
    check(**vars(parser.parse_args()))
