"""Rebind the synthetic K-only comparison to the same block on each grid."""

from collections import defaultdict

from .operands import GROUP, POINTS
from .operands_synthetic import PLANNED, SPREAD


def build(reg):
    data = reg.book.datasets
    groups = defaultdict(list)
    for r in data["window_blocks"]:
        uids = (r["long_use"], r["short_use"])
        for uid, side in zip(uids, ("long", "short"), strict=True):
            use = reg.uses[uid]
            if (
                uid != f"window.{r['case_id']}.{side}"
                or use["method"] != "K"
                or (r["grid"] == "main" and use["L25"] != r[side])
            ):
                raise ValueError(f"Mismatched K block {uid}")
        groups[r["group"], r["grid"]].append(
            dict(
                block=r["block"],
                case_id=r["case_id"],
                grid=r["grid"],
                points=r["points"],
                left=r["long"],
                right=r["short"],
                value=r["delta"],
                reason=r["reason"],
                long_reason=r["long_reason"],
                short_reason=r["short_reason"],
                **reg.link(*uids),
            )
        )
    for (name, grid), rows in groups.items():
        hz, model = name.split(".")
        noise = "ar1" if model == "AR1" else "white"
        if [r["block"] for r in rows] != list(range(1, PLANNED[noise] + 1)):
            raise ValueError("Missing or repeated K block")
        reg.columns(
            f"window_grids.{name}",
            rows,
            {grid + "_count": "negative", grid + "_median": "median"},
            "window",
            level=POINTS if grid == "main" else GROUP,
            extra=f"Raster {grid}. Links 50 ms, rechts 25 ms.",
        )
        if grid != "main":
            continue
        reg.columns(
            f"window_delta.{name}",
            rows,
            {**SPREAD, "positive": "positive", "sample_sd": "sample_sd"},
            "window",
        )
        reg.columns(
            f"window_availability.{name}",
            rows,
            {
                "planned": "planned",
                "pairs": "available",
                "ties": "equal",
                "only_short": "only_short",
                "only_long": "only_long",
                "neither": "neither",
            },
            "window",
        )
        reg.add(f"window_grids.{name}.pairs", rows, "available", "window")
        confidence = 0.975 if noise == "ar1" else None
        reg.columns(
            f"window_precision.{name}",
            rows,
            {
                "short": "right_mean",
                "long": "left_mean",
                "mcse": "mcse",
                "lower": "lower",
                "upper": "upper",
                "range": "range",
            },
            "window",
            confidence=confidence,
        )
        key = f"window_improved_{hz}_{noise}"
        if key in reg.book.metrics:
            reg.add(key, rows, "negative_fraction", "window")
        if noise == "ar1":
            reg.add(f"window_paired_delta_{hz}", rows, "mean", "window")
            for ms, side in [(25, "right"), (50, "left")]:
                reg.add(
                    f"window_paired_{hz}_{ms}", rows, side + "_mean_percent", "window"
                )
        if name == "200.AR1":
            if "window.example.count" in reg.book.metrics:
                reg.add("window.example.count", rows, "negative_text", "window")
            for kind in ("lower", "upper", "mcse"):
                reg.add("window_" + kind, rows, kind, "window", confidence=confidence)
            for block in (19, 25):
                reg.add(f"window_delta_{block}", [rows[block - 1]], "mean", "window")
            reg.add("window_mean_points", rows, "mean_percent", "window")
        for col in (
            "full",
            "rms_late",
            "max_late",
            "rms_measured",
            "max_measured",
            "error_0ms",
            "error_25ms",
            "error_50ms",
        ):
            extended = [
                dict(
                    case_id=r["case_id"],
                    field=col,
                    value=r[col],
                    reason=r["reason"],
                    **reg.link(f"window.{r['case_id']}.long"),
                )
                for r in data["window_extended"]
                if r["group"] == name
            ]
            if col == "full":
                reg.add(
                    f"window_late.{name}.n",
                    extended,
                    "available",
                    "window",
                    level=GROUP,
                )
                reg.add(
                    f"window_edges.{name}.n",
                    extended,
                    "available",
                    "window",
                    level=GROUP,
                )
            edge = col.startswith("error_") or col == "max_measured"
            table = "window_edges" if edge else "window_late"
            field = "peak" if col == "max_measured" else col
            reg.add(
                f"{table}.{name}.{field}", extended, "median", "window", level=GROUP
            )
