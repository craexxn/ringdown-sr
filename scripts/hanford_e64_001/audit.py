"""Read-only, independent audit of the registered H1 E64 full-budget experiment.

Usage: python audit.py PACKAGE_DIRECTORY NEW_OUTPUT.json
Dependencies: Python 3.11+, NumPy and mpmath. Evaluates expressions only within the fixed grammar.
"""

import argparse
import ast
import csv
import hashlib
import json
import math
import os
from datetime import datetime
from fractions import Fraction
from pathlib import Path

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"

import numpy as np
from mpmath import iv

DATA_HASH = "159131c5817b830e127c7ec326de18e1685b04d463344123727d18f67585f43f"
PLAN_HASH = "b82057fb45443a7fe684866418995b95518b70ec1ed0343187477d01cd364deb"
REVISION = "0879ee6ffa780cabff090887526da4cef9533185"
DRIVER_HASH = "ee82d57c4ba39f0fc0cd48fa06cb0f5996c0b18403e845d4676345db68edb99f"
FORMAT = "ringdown-sr-confirmed-member-1"
SEEDS = {
    200: [159810800, 889462860, 1586108337, 668049722],
    250: [1270129815, 8372531, 1609775466, 537961797],
}
PROFILE = "r4x1000-local300x5-v1"
PACK_FORMAT = "ringdown-sr-confirmed-search-package-1"
PRIOR_HASH = "28c706d5ae074ee8644bcb9ced630f0f2f748d50d9bda16b1139a1f76df82717"
COST_FIELDS = (
    "worker_wall_seconds",
    "fit_wall_seconds",
    "cpu_user_seconds",
    "cpu_system_seconds",
    "callback_calls_during_fit",
    "adapter_call_wall_seconds",
)
CASES = {f"f{freq}-n{n}-E64": (freq, n) for freq in SEEDS for n in (103, 205)}
BINARY = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.Div: "/"}
FUNCTIONS = {
    "+": np.add,
    "-": np.subtract,
    "*": np.multiply,
    "/": np.divide,
    "exp": np.exp,
    "sin": np.sin,
    "cos": np.cos,
}
OPERATORS = {1: ("exp", "sin", "cos"), 2: ("+", "-", "*", "/")}


def require(condition, label):
    if not condition:
        raise ValueError(label)


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def rows(path):
    with path.open(newline="", encoding="utf-8") as src:
        return list(csv.DictReader(src, strict=True))


def check_comparison(path, tasks):
    """Check all published summary cells against independently audited task values."""
    header = [
        "id",
        "status",
        "completed_members",
        "selected_member",
        "previous_nrmse25",
        "first_nrmse25",
        "nrmse25",
        "previous_irregular_nrmse",
        "irregular_nrmse",
        "nrmse_full",
        "weighted_relative_error",
        "corr_noise",
        "previous_loss",
        "loss",
        "loss_injected",
        "loss_zero",
        "domain_status",
        "family_status",
        "display_equation",
    ]
    expected = [
        ["" if task.get(key) is None else str(task[key]) for key in header]
        for task in tasks
    ]
    with path.open(newline="", encoding="utf-8") as src:
        require(
            list(csv.reader(src, strict=True)) == [header, *expected],
            "Comparison table mismatch",
        )


def check_domain(project, independent, poles):
    if independent == "defined_everywhere":
        consistent = project in ("defined_everywhere", "unresolved") and not poles
    elif independent == "nonremovable_singularities":
        consistent = project in ("nonremovable_singularities", "mixed", "unresolved")
    else:
        consistent = independent == "unresolved"
    require(consistent, "Contradictory domain classification")


def near(actual, expected, label, rtol=2e-10, atol=0):
    np.testing.assert_allclose(
        actual, expected, rtol=rtol, atol=atol, equal_nan=False, err_msg=label
    )


def array_bits(actual, expected, label):
    require(
        actual.dtype == expected.dtype == np.dtype("float64")
        and actual.shape == expected.shape
        and actual.tobytes() == expected.tobytes(),
        label,
    )


def tree_from_json(tree):
    kind = tree["kind"]
    if kind == "variable" and tree["index"] == 1:
        return ("t",)
    if kind == "constant":
        value = float.fromhex(tree["value_hex"])
        require(math.isfinite(value), "Nonfinite tree constant")
        return ("const", value.hex())
    op, arity, idx = tree["operator"], tree["arity"], tree["operator_index"]
    require(
        kind == "operator"
        and arity in OPERATORS
        and len(tree["children"]) == arity
        and 1 <= idx <= len(OPERATORS[arity])
        and OPERATORS[arity][idx - 1] == op,
        "Tree operator differs from registered grammar",
    )
    return (op, *(tree_from_json(child) for child in tree["children"]))


def tree_from_display(node):
    if isinstance(node, ast.Name) and node.id == "t":
        return ("t",)
    if isinstance(node, (ast.Constant, ast.UnaryOp)):
        sign = 1
        if isinstance(node, ast.UnaryOp):
            require(
                type(node.op) in (ast.USub, ast.UAdd), "Unsupported prefix operator"
            )
            sign = -1 if isinstance(node.op, ast.USub) else 1
            node = node.operand
        require(
            isinstance(node, ast.Constant) and type(node.value) in (int, float),
            "Expected numeric literal",
        )
        return ("const", (sign * float(node.value)).hex())
    if isinstance(node, ast.BinOp) and type(node.op) in BINARY:
        return (
            BINARY[type(node.op)],
            tree_from_display(node.left),
            tree_from_display(node.right),
        )
    if (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id in OPERATORS[1]
        and len(node.args) == 1
        and not node.keywords
    ):
        return (node.func.id, tree_from_display(node.args[0]))
    raise ValueError("Unsupported native equation")


def replay(tree, time):
    tag = tree[0]
    if tag == "const":
        return np.full_like(time, float.fromhex(tree[1])), 1
    if tag == "t":
        return time, 1
    children = [replay(child, time) for child in tree[1:]]
    with np.errstate(all="ignore"):
        values = FUNCTIONS[tag](*(v for v, _ in children))
    return values, 1 + sum(n for _, n in children)


def relative(prediction, truth):
    return math.hypot(*(prediction - truth)) / math.hypot(*truth)


def pearson(x, y):
    if np.ptp(x) == 0 or np.ptp(y) == 0:
        return None
    a = x - math.fsum(x) / len(x)
    b = y - math.fsum(y) / len(y)
    return math.fsum(a * b) / (math.hypot(*a) * math.hypot(*b))


def check_nullable(value, expected, name):
    if expected is None:
        require(value is None, name)
    else:
        near(value, expected, name, atol=2e-13)


def covariance_metric(matrix):
    # Independent eigensystem rather than the worker's Cholesky solver.
    if matrix is None:
        return lambda x: math.hypot(*x)
    eig, basis = np.linalg.eigh(matrix)
    require(eig[0] > 0 and eig[-1] / eig[0] <= 1e8, "Unexpected covariance condition")
    return lambda x: math.hypot(*((x @ basis) / np.sqrt(eig)))


def compare_inputs(archive, expected):
    with np.load(archive, allow_pickle=False) as arrays:
        require(set(arrays.files) == expected.keys(), f"Input channels: {archive}")
        for key in expected:
            array_bits(arrays[key], expected[key], f"{archive}: {key}")


def hashes(root):
    all_hashes = {}
    for path in root.rglob("*"):
        require(not path.is_symlink(), f"Unexpected symlink: {path}")
        if path.is_file():
            all_hashes[path.relative_to(root).as_posix()] = sha(path)
    return all_hashes


def fingerprints(arrays):
    return {
        key: {
            "dtype": "<f8",
            "shape": list(x.shape),
            "sha256": hashlib.sha256(x.astype("<f8", copy=False).tobytes()).hexdigest(),
        }
        for key, x in arrays.items()
    }


def prefix_files(inventory, label):
    prefix = label + "/"
    return {k[len(prefix) :]: v for k, v in inventory.items() if k.startswith(prefix)}


def verify_inventories(directory):
    files = hashes(directory)
    raw = {name: v for name, v in files.items() if not name.startswith("completion/")}
    require(
        raw == read(directory / "completion/raw_checksums.json"), "Raw file inventory"
    )
    published = prefix_files(files, "completion")
    publication = read(directory / "completion/assessment_checksums.json")
    require(
        set(published)
        == {
            "assessment_report.json",
            "raw_checksums.json",
            "assessment_summary.md",
            "assessment_checksums.json",
        }
        and publication
        == {k: v for k, v in published.items() if k != "assessment_checksums.json"},
        "Published file inventory",
    )
    bindings = {
        "inputs.npz": raw["inputs.npz"],
        "preparation.json": raw["preparation.json"],
    }
    for m in range(1, 5):
        label = f"member-{m:02}"
        member = directory / label
        member_hashes = prefix_files(raw, label)
        recorded = read(member / "member_checksums.json")
        require(
            recorded
            == {k: v for k, v in member_hashes.items() if k != "member_checksums.json"},
            f"{label} file inventory",
        )
        original = read(member / "prepared.json")
        for key, v in original["files"].items():
            require(member_hashes.get(key) == v, f"{label}: prepared {key} digest")
            bindings[f"{label}/{key}"] = v
        bindings[f"{label}/prepared.json"] = member_hashes["prepared.json"]
    require(
        read(directory / "prepared_bindings.json") == bindings,
        "Package preparation bindings",
    )


def check_candidate(item, native_row, time, target, matrix_norm):
    expr = native_row["Equation"]
    require(
        expr == item["display_equation"] and len(expr) <= 4096, "Native formula changed"
    )
    tree = tree_from_display(ast.parse(expr, mode="eval").body)
    require(tree == tree_from_json(item["tree"]), "Equation/tree mismatch")
    prediction = np.asarray(item["prediction"])
    projected, complexity = replay(tree, time)
    require(
        complexity == item["complexity"] == int(native_row["Complexity"])
        and complexity <= 20,
        "Candidate complexity",
    )
    require(
        prediction.shape == time.shape
        and np.isfinite(prediction).all()
        and np.isfinite(projected).all(),
        "Nonfinite or incomplete fitted-sample prediction",
    )
    near(
        projected,
        prediction,
        "Native tree replay",
        rtol=2e-12,
        atol=np.max(np.abs(prediction)) * 1e-14,
    )
    require(np.array_equal(item["residual"], target - prediction), "Native residual")
    loss = float(native_row["Loss"])
    require(loss == item["loss"] and loss >= 0 and math.isfinite(loss), "Native loss")
    near(
        loss,
        matrix_norm(target - prediction) ** 2 / len(time),
        "Independent training loss",
        rtol=2e-8,
    )
    near(
        item["python_loss"],
        matrix_norm(target - projected) ** 2 / len(time),
        "Independent tree loss",
        rtol=2e-8,
    )
    near(
        [item["julia_reimport_loss"], item["table_loss"]],
        loss,
        "Saved table/reimport loss",
        rtol=1e-10,
    )
    whitened = np.asarray(item["native_whitened_residual"])
    require(whitened.shape == time.shape, "Shape of native whitened residual")
    near(
        math.hypot(*whitened) ** 2 / len(time),
        loss,
        "Norm of native whitened residual",
        rtol=1e-10,
    )


def training_choices(directory, expected, seed, record, metric):
    result = read(directory / "result.json")
    native = rows(directory / "pysr/search/hall_of_fame.csv")
    candidates = result["candidates"]
    require(
        len(native) == len(candidates) > 0 and candidates == record["candidates"],
        "Native and package candidate inventories differ",
    )
    require(
        result["selection"] == "minimum_training_loss_then_complexity"
        and result["rng"]["python_seed"] == seed
        and result["rng"]["backend_seed"]
        == int(np.random.RandomState(seed).randint(0, 2**31 - 1)),
        "Search seed or selection rule",
    )
    for j, (row, item) in enumerate(zip(native, candidates, strict=True)):
        try:
            check_candidate(item, row, expected["time_s"], expected["observed"], metric)
        except (ValueError, AssertionError, TypeError, KeyError) as error:
            raise ValueError(f"{directory.name} candidate {j}: {error}") from error
    selected = min(
        range(len(candidates)),
        key=lambda i: (candidates[i]["loss"], candidates[i]["complexity"], i),
    )
    require(
        selected == result["selected_index"] == record["selected_index"]
        and candidates[selected] == record["selected"],
        "Worker candidate selection",
    )
    return candidates[selected]


def check_member(directory, seed, expected, record, metric):
    request = read(directory / "request.json")
    require(
        request
        == {
            "format": FORMAT,
            "profile": PROFILE,
            "seed": seed,
            "technical": False,
            "budget": {
                "seed": seed,
                "niterations": 1000,
                "populations": 2,
                "population_size": 32,
                "ncycles_per_iteration": 50,
            },
        },
        "Request changed",
    )
    prepared = read(directory / "prepared.json")
    fp = fingerprints(expected)
    require(
        prepared["input_fingerprints"] == fp == record["input_fingerprints"]
        and prepared["provenance"]["git"]["commit"] == REVISION
        and prepared["provenance"]["git"]["dirty"] is False
        and record["provenance"] == prepared["provenance"],
        "Execution identity",
    )
    compare_inputs(directory / "inputs.npz", expected)
    require(
        record["seed"] == seed
        and record["technical"] is False
        and record["profile"] == PROFILE,
        "Member ordering, profile or seed",
    )
    metadata = read(directory / "metadata.json")
    outcome = read(directory / "outcome.json")
    status = outcome["status"]
    require(status == record["status"], "Member status mismatch")
    recorded = {key: outcome.get(key) for key in COST_FIELDS}
    recorded["fit_wall_seconds"] = metadata.get("fit_wall_seconds")
    calls = None
    if (directory / "native_verification.json").is_file():
        calls = read(directory / "native_verification.json").get(
            "callback_calls_during_fit"
        )
    recorded["callback_calls_during_fit"] = calls
    require(record["costs"] == recorded, "Resource record differs from raw evidence")
    require(
        all(
            v is None or (type(v) in (float, int) and math.isfinite(v) and v >= 0)
            for v in recorded.values()
        ),
        "Invalid resource measurement",
    )
    if status != "completed":
        require(
            status in ("timeout", "fit_error")
            and record["selected"] is None
            and record["selected_index"] is None
            and not record["candidates"]
            and not (directory / "result.json").exists(),
            "Unclassified or inconsistently failed member",
        )
        if outcome["timed_out"]:
            require(status == "timeout", "Contradictory timeout")
        else:
            require(
                status == "fit_error"
                and outcome["returncode"] > 0
                and metadata.get("error"),
                "Missing failed worker evidence",
            )
        return None
    require(
        metadata["phase"] == "success"
        and outcome["returncode"] == 0
        and outcome["timed_out"] is False
        and all(v is not None for v in recorded.values())
        and type(calls) is int
        and calls > 0,
        "Incomplete member",
    )
    clock = read(directory / "search_clock.json")
    require(
        clock["requested_iterations"] == clock["completed_outer_rounds"] == 1000
        and clock["populations"] == 2
        and clock["processed_population_cycles"] == 2000
        and clock["residual_population_cycles"] == 0
        and clock["iteration_limit_reached"] is True
        and clock["timeout_reached"] is False
        and clock["technical_counter_stop"] is False
        and abs(clock["clock_difference_seconds"]) <= 1,
        "Native clock mismatch",
    )
    invocation = read(directory / "search_invocation.json")
    require(
        invocation["status"] == "verified"
        and invocation["niterations"] == 1000
        and invocation["parallelism"] == "serial"
        and invocation["call_count"] == 1
        and invocation["saved_state"] is None
        and invocation["guesses"] is None,
        "Search invocation",
    )
    settings = read(directory / "pysr_parameters.json")
    require(
        settings["optimizer_iterations"] == 300
        and settings["optimizer_nrestarts"] == 5
        and settings["maxsize"] == 20
        and settings["should_simplify"] is False,
        "Search configuration",
    )
    with np.load(directory / "native_factor.npz", allow_pickle=False) as stored:
        lower = stored["lower"]
        require(
            stored.files == ["lower"]
            and lower.shape == expected["covariance"].shape
            and np.array_equal(lower, np.tril(lower))
            and (lower.diagonal() > 0).all(),
            "Native covariance factor",
        )
        near(
            lower @ lower.T,
            expected["covariance"],
            "Native covariance factor reconstruction",
            rtol=5e-14,
            atol=1e-14 * np.max(np.abs(expected["covariance"])),
        )
    require(
        read(directory / "result.json")["callback_calls_during_fit"] == calls,
        "Objective callback cost",
    )
    return training_choices(directory, expected, seed, record, metric)


def verify_package(directory, freq, n, data, metric):
    expected = {
        "time_s": data["time_s"][:n],
        "observed": data[f"observed_{freq}"][:n],
        "covariance": data[f"covariance_{n}"],
    }
    verify_inventories(directory)
    report = read(directory / "completion/assessment_report.json")
    preparation = read(directory / "preparation.json")
    compare_inputs(directory / "inputs.npz", expected)
    require(
        preparation["format"] == report["format"] == PACK_FORMAT
        and preparation["technical"] is report["technical"] is False
        and preparation["profile"] == report["profile"] == PROFILE
        and preparation["seeds"] == report["seeds"] == SEEDS[freq]
        and preparation["software"] == report["software"]
        and preparation["software"]["software_commit"] == REVISION
        and "prediction_failure_policy" not in preparation,
        "Package execution identity",
    )
    require(
        report["input_fingerprints"]
        == preparation["input_fingerprints"]
        == fingerprints(expected)
        and report["preparation_sha256"] == sha(directory / "preparation.json")
        and report["inputs_sha256"] == sha(directory / "inputs.npz"),
        "Package shared inputs",
    )
    require(
        report["status"] == "completed"
        and report["search_calls"] == 4
        and report["algorithm_outputs"] == 1
        and report["selection"]
        == "minimum_native_training_loss_then_complexity_then_member"
        and report["loss"] == "covariance_quadratic_form_per_sample",
        "Wrong package status, objective or selection",
    )
    members = report["members"]
    require(
        len(members) == 4
        and [m["member"] for m in members] == list(range(4))
        and read(directory / "run_state.json")
        == {"status": "completed", "members": [m["status"] for m in members]},
        "Incomplete member inventory",
    )
    for i, record in enumerate(members):
        check_member(
            directory / f"member-{i + 1:02}", SEEDS[freq][i], expected, record, metric
        )
        if (
            record["status"] == "completed"
            or record["numerical_environment"] is not None
        ):
            require(
                record["numerical_environment"] == report["numerical_environment"]
                and record["numerical_environment"] is not None,
                "Mixed package environment",
            )
    costs = {
        key: sum(m["costs"][key] for m in members)
        if all(m["costs"][key] is not None for m in members)
        else None
        for key in COST_FIELDS
    }
    require(
        report["costs"] == costs
        and report["all_costs_observed"] == all(v is not None for v in costs.values()),
        "Incorrect package costs",
    )
    candidates = [
        (m["selected"]["loss"], m["selected"]["complexity"], i)
        for i, m in enumerate(members)
        if m["status"] == "completed"
    ]
    selected = min(candidates)[2] if candidates else None
    require(
        report["selected_member"] == selected
        and report["package_status"]
        == ("success" if selected is not None else "failed"),
        "Incorrect package selection",
    )
    if selected is None:
        require(
            report["selected_candidate"] is None
            and report["selected_candidate_path"] is None,
            "Failed package has a scientific output",
        )
    else:
        require(
            report["selected_candidate"] == members[selected]["selected"]
            and report["selected_candidate_path"]
            == f"member-{selected + 1:02}/result.json",
            "Package candidate",
        )
    return report


# The interval proof concerns the original real-valued expression, with each
# stored binary64 constant embedded exactly as a rational. Floating-point
# overflow on the plotting grid is diagnosed separately.
iv.dps = 90


def exact(value):
    value = Fraction(value)
    return iv.mpf(value.numerator) / iv.mpf(value.denominator)


class PossibleZero(Exception):
    pass


def interval(tree, t):
    op = tree[0]
    if op == "t":
        return t
    if op == "const":
        return exact(float.fromhex(tree[1]))
    a = interval(tree[1], t)
    if op in OPERATORS[1]:
        return getattr(iv, op)(a)
    b = interval(tree[2], t)
    if op == "+":
        return a + b
    if op == "-":
        return a - b
    if op == "*":
        return a * b
    if 0 in b:
        raise PossibleZero("Possible zero denominator")
    return a / b


def segment(a, b):
    return iv.mpf([exact(a).a, exact(b).b])


def is_variable(tree):
    return tree[0] == "t" or (
        tree[0] != "const" and any(is_variable(c) for c in tree[1:])
    )


def divisions(tree):
    if tree[0] in ("t", "const"):
        return
    if tree[0] == "/":
        yield tree
    for child in tree[1:]:
        yield from divisions(child)


def sign(x):
    return 1 if x > 0 else -1 if x < 0 else 0


def pole_preserved(tree, source, t):
    # The denominator of source has an isolated zero. Bound the respective
    # finite companion on the *whole box*; this cannot certify cancellation.
    if tree is source:
        return True
    if tree[0] not in ("+", "-", "*", "/"):
        return False
    for i, sub in enumerate(tree[1:]):
        if not pole_preserved(sub, source, t):
            continue
        if tree[0] == "/" and i == 1:  # reciprocal of divergence can be bounded
            continue
        try:
            other = interval(tree[2 - i], t)
        except PossibleZero:
            continue
        if tree[0] in ("+", "-") or 0 not in other:
            return True
    return False


def offset_from_pole(tree, left, right, proposal):
    """Certify existence of a pole inside a box. A sign change alone does
    not establish uniqueness; the reported output labels that limitation."""
    t = segment(left, right)
    for divisor in divisions(tree):
        try:
            numerator = interval(divisor[1], t)
            interval(divisor[2], t)  # defines a real-analytic function throughout
            sl = sign(interval(divisor[2], exact(left)))
            sr = sign(interval(divisor[2], exact(right)))
            if sl * sr != -1 or 0 in numerator or not pole_preserved(tree, divisor, t):
                continue
            lo, hi = left, right
            for _ in range(72):
                m = (lo + hi) / 2
                sm = sign(interval(divisor[2], exact(m)))
                if sm == 0:
                    break
                if sm == sl:
                    lo = m
                else:
                    hi = m
            return {
                "status": "at_least_one_nonremovable_pole",
                "enclosure_ms_exact": [str(1000 * lo), str(1000 * hi)],
                "midpoint_ms": float(500 * (lo + hi)),
                "near_published_location_ms": proposal,
            }
        except PossibleZero:
            continue
    return None


def domain_proof(tree, n, published_poles):
    end = Fraction(1, 40 if n == 103 else 20)
    # First cover the full closed interval. Subdivision proves absence of
    # zero denominators wherever it succeeds. Report unresolved boxes explicitly.
    queue = [(Fraction(0), end, 0)]
    uncertain, count = [], 0
    while queue:
        lo, hi, level = queue.pop()
        try:
            interval(tree, segment(lo, hi))
            count += 1
        except PossibleZero:
            if level == 13:
                uncertain.append((lo, hi))
            else:
                mid = (lo + hi) / 2
                queue.extend(((mid, hi, level + 1), (lo, mid, level + 1)))
    blocks = []
    for lo, hi in sorted(uncertain):
        if blocks and lo == blocks[-1][1]:
            blocks[-1] = (blocks[-1][0], hi)
        else:
            blocks.append((lo, hi))
    poles = []
    for lo, hi in blocks:
        match = next((p for p in published_poles if 1000 * lo <= p <= 1000 * hi), None)
        witness = offset_from_pole(tree, lo, hi, match)
        if witness:
            poles.append(witness)
    return {
        "status": (
            "defined_everywhere"
            if not uncertain
            else "nonremovable_singularities"
            if poles
            else "unresolved"
        ),
        "nominal_interval_s": ["0", str(end)],
        "covered_boxes": count,
        "unresolved_or_singular_boxes_s": [[str(lo), str(hi)] for lo, hi in uncertain],
        "pole_witnesses": poles,
    }


def hankel_proof(tree, n):
    # Equally spaced samples of one damped oscillation obey a second-order
    # recurrence. For five samples its 3-by-3 Hankel determinant is zero.
    # An interval excluding zero proves nonmembership, independent of parameters.
    # If all determinants enclose zero the tests make no membership claim.
    end = Fraction(1, 40 if n == 103 else 20)
    outcomes = []
    for denom, offset in ((4, 0), (8, 1), (16, 3), (32, 13), (64, 3), (128, 59)):
        ts = [(offset + j) * end / denom for j in range(5)]
        try:
            a, b, c, d, e = [interval(tree, exact(t)) for t in ts]
        except PossibleZero:
            continue
        det = a * (c * e - d * d) - b * (b * e - c * d) + c * (b * d - c * c)
        outcomes.append(
            {"time_s_exact": list(map(str, ts)), "determinant_enclosure": str(det)}
        )
        if sign(det):
            return {
                "status": "proven_nonmember",
                "test": "nonzero_hankel_determinant",
                "witness": outcomes[-1],
            }
    if not is_variable(tree):
        return {
            "status": "proven_nonmember",
            "test": "constant_cannot_equal_nonzero_decaying_oscillation",
            "test_points": outcomes,
        }
    return {"status": "unresolved", "test_points": outcomes}


def comparison_grid():
    # The registered PCG64 seed accepts all 1,024 first draws. Verify the
    # openness/disjointness preconditions rather than silently switching grids.
    seed = 2026112702
    strata = np.arange(1024)
    draws = np.random.Generator(np.random.PCG64(seed)).random(1024)
    grid = (strata + draws) / 1024 * 0.025
    require(
        np.all(grid > strata / 1024 * 0.025)
        and np.all(grid < (strata + 1) / 1024 * 0.025)
        and not np.isin(grid, np.arange(103) / 4096).any(),
        "Irregular seed unexpectedly requires redraw",
    )
    return grid


def analytic_truth(time, truth, freq):
    return truth[0] * (
        np.exp(-time / (0.004 if freq == 200 else 0.006))
        * np.cos((2 * np.pi * freq) * time)
    )


def check_extra_grid(kind, entries, times, prediction, truth):
    finite = np.isfinite(prediction)
    require(len(entries) == len(times), f"{kind} length")
    require(
        all(float(r["t_s"]) == t for r, t in zip(entries, times, strict=True)),
        f"{kind} timestamps",
    )
    require(
        all(r["observed"] == r["noise"] == "" for r in entries),
        f"{kind} extra channels",
    )
    near(
        [float(r["truth"]) for r in entries], truth / 1e20, f"{kind} truth", rtol=5e-14
    )
    require(
        all(
            bool(r["prediction"]) == valid
            and (
                not r["missing_reason"]
                if valid
                else r["missing_reason"] == "original_tree_prediction_nonfinite"
            )
            for r, valid in zip(entries, finite, strict=True)
        ),
        f"{kind} nonfinite masks",
    )
    if finite.any():
        near(
            [float(r["prediction"]) for r in entries if r["prediction"]],
            prediction[finite] / 1e20,
            f"{kind} off-grid prediction",
            rtol=3e-13,
            atol=1e-14 * np.max(np.abs(prediction[finite])) / 1e20,
        )
    return int(np.count_nonzero(~finite)), relative(
        prediction, truth
    ) if finite.all() else None


def check_members(task, originals, selected, freq, n, data, metric, prior):
    published = task["members"]
    require(len(published) == len(originals) == 4, "Missing worker assessment")
    truth = data[f"truth_{freq}"][:n]
    noise = data["noise"][:n]
    times = {
        "irregular": comparison_grid(),
        "dense": np.linspace(0, 0.025 if n == 103 else 0.05, 4097),
    }
    trues = {key: analytic_truth(value, truth, freq) for key, value in times.items()}
    for index, (row, member) in enumerate(zip(published, originals, strict=True)):
        for field in ("seed", "status", "costs", "selected_index"):
            require(row[field] == member[field], f"Member {index + 1} {field}")
        require(
            row["member"] == index + 1
            and row["selected_for_package"] is (index == selected)
            and row["front_size"] == len(member["candidates"]),
            "Worker selection inventory",
        )
        if member["status"] != "completed":
            continue
        c = member["selected"]
        y = np.asarray(c["prediction"])
        require(
            all(row[k] == c[k] for k in ("display_equation", "loss", "complexity")),
            "Worker formula fields",
        )
        near(row["nrmse25"], relative(y[:103], truth[:103]), "Worker NRMSE25")
        near(row["nrmse_full"], relative(y, truth), "Worker full NRMSE")
        near(
            row["weighted_relative_error"],
            metric(y - truth) / metric(truth),
            "Worker E64 norm",
            rtol=2e-8,
        )
        check_nullable(
            row["corr_noise"], pearson(y[:103], noise[:103]), "Worker noise correlation"
        )
        tr = tree_from_json(c["tree"])
        for role, axis in times.items():
            yp, _ = replay(tr, axis)
            missing = int(np.count_nonzero(~np.isfinite(yp)))
            require(row[role + "_missing"] == missing, "Worker missing mask")
            check_nullable(
                row[role + "_nrmse"],
                relative(yp, trues[role]) if not missing else None,
                f"Worker {role} NRMSE",
            )
    require(
        prior["seed"] == SEEDS[freq][0]
        and prior["iterations"] == 10
        and prior["status"] == "completed"
        and task["previous_nrmse25"] == prior["nrmse25"]
        and task["previous_loss"] == prior["loss"],
        "Prior comparison metadata",
    )
    yp, _ = replay(tree_from_json(prior["tree"]), times["irregular"])
    check_nullable(
        task["previous_irregular_nrmse"],
        relative(yp, trues["irregular"]) if np.isfinite(yp).all() else None,
        "Prior irregular-grid comparison",
    )


def offset_diagnostic(prediction, truth, metric):
    """Post hoc geometry only. Do not recenter the reported curve or refit."""
    error = (prediction - truth)[:103]
    rms = math.hypot(*truth[:103]) / math.sqrt(len(error))
    constant = np.full_like(truth, rms)
    near(relative(truth[:103] + constant[:103], truth[:103]), 1, "Offset control")
    total = math.hypot(*error)
    mean = math.fsum(error) / len(error)
    return {
        "constant_rms_first_103": rms,
        "constant_weighted_relative_error_full": metric(constant) / metric(truth),
        "constant_share_squared_error_first_103": (
            (mean / total) ** 2 * len(error) if total else None
        ),
    }


def read_metrics(root, name, freq, n, report, data, metric, task, domains, prior):
    seed = report["selected_member"]
    members = report["members"]
    check_members(task, members, seed, freq, n, data, metric, prior)
    require(
        task["completed_members"] == sum(m["status"] == "completed" for m in members),
        "Wrong completed member count",
    )
    require(task["costs"] == report["costs"], "Published costs differ from source")
    if seed is None:
        require(
            task["status"] != "completed" and task.get("selected_member") is None,
            "Failed package nevertheless reported as successful",
        )
        return {"status": "failed", "members": [m["status"] for m in members]}
    chosen = members[seed]
    require(
        task["id"] == name
        and task["frequency_hz"] == freq
        and task["n"] == n
        and task["arm"] == "E64"
        and task["status"] == "completed"
        and task["selected_member"] == seed + 1
        and task["selected_index"] == chosen["selected_index"]
        and task["seed"] == chosen["seed"]
        and task["iterations"] == 1000
        and task["front_size"] == len(chosen["candidates"]),
        "Wrong evaluated member or task metadata",
    )
    candidate = chosen["selected"]
    require(
        all(
            task[k] == candidate[k]
            for k in ("display_equation", "complexity", "loss", "tree")
        ),
        "Analysis has changed the selected formula",
    )
    bound = domains[name]
    selected_path = root / "originals" / name / f"member-{seed + 1:02}" / "result.json"
    require(
        bound["selected_member"] == seed + 1
        and bound["result_sha256"] == sha(selected_path)
        and bound["selected_index"] == chosen["selected_index"],
        "Domain record not bound to selected result",
    )
    require(
        bound["domain_status"] == task["domain_status"]
        and bound["poles_ms"] == task["poles_ms"]
        and bound["family_status"] == task["family_status"],
        "Reported structure differs from original domain proof",
    )
    tree = tree_from_json(candidate["tree"])
    prediction = np.asarray(candidate["prediction"])
    time = data["time_s"][:n]
    truth = data[f"truth_{freq}"][:n]
    target = data[f"observed_{freq}"][:n]
    noise = data["noise"][:n]
    first = members[0]["selected"]
    first_error = (
        None
        if first is None
        else relative(np.array(first["prediction"][:103]), truth[:103])
    )
    computed = {
        "nrmse25": relative(prediction[:103], truth[:103]),
        "nrmse_full": relative(prediction, truth),
        "corr_noise": pearson(prediction[:103], noise[:103]),
        "first_nrmse25": first_error,
        "weighted_relative_error": metric(prediction - truth) / metric(truth),
        "loss_injected": metric(target - truth) ** 2 / n,
        "loss_zero": metric(target) ** 2 / n,
    }
    for key, value in computed.items():
        if key in ("weighted_relative_error", "loss_injected", "loss_zero"):
            near(task[key], value, key, rtol=2e-8)
        else:
            check_nullable(task[key], value, key)
    table = rows(root / "ergebnisse" / (name + ".csv"))
    by_grid = {
        k: [r for r in table if r["grid"] == k]
        for k in ("sample", "dense", "irregular")
    }
    require(
        len(table) == sum(map(len, by_grid.values())) and len(by_grid["sample"]) == n,
        "Unexpected point rows",
    )
    for i, r in enumerate(by_grid["sample"]):
        require(
            float(r["t_s"]) == time[i]
            and not r["missing_reason"]
            and all(
                float(r[k]) == v / 1e20
                for k, v in (
                    ("truth", truth[i]),
                    ("prediction", prediction[i]),
                    ("observed", target[i]),
                    ("noise", noise[i]),
                )
            ),
            "Stored sample point",
        )
    for kind, times in (
        ("dense", np.linspace(0, 0.025 if n == 103 else 0.05, 4097)),
        ("irregular", comparison_grid()),
    ):
        projected, _ = replay(tree, times)
        missing, err = check_extra_grid(
            kind, by_grid[kind], times, projected, analytic_truth(times, truth, freq)
        )
        check_nullable(task[kind + "_nrmse"], err, kind + "_nrmse")
        if kind == "dense" or kind + "_missing" in task:
            require(task[kind + "_missing"] == missing, kind + " mask count")
        computed.update({kind + "_nrmse": err, kind + "_missing": missing})
    dom = domain_proof(tree, n, task["poles_ms"])
    fam = hankel_proof(tree, n)
    # Conflict between a definitive independent witness and a definitive report fails.
    # Missing independent proof is kept explicitly in the JSON record.
    check_domain(task["domain_status"], dom["status"], task["poles_ms"])
    if fam["status"] == "proven_nonmember":
        require(
            task["family_status"] in ("proven_nonmember", "unresolved"),
            "Contradictory family classification",
        )
    return {
        "status": "completed",
        "frequency_hz": freq,
        "n": n,
        "member_status": [m["status"] for m in members],
        "front_sizes": [len(m["candidates"]) for m in members],
        "selected_member_1_based": seed + 1,
        "selected_candidate_index_0_based": chosen["selected_index"],
        "training_loss": candidate["loss"],
        "prior_10_iterations_nrmse25": prior["nrmse25"],
        "summary": computed,
        "post_hoc_offset_diagnostic": offset_diagnostic(prediction, truth, metric),
        "costs": report["costs"],
        "independent_real_domain": dom,
        "independent_family_test": fam,
        "published_domain": task["domain_status"],
        "published_family": task["family_status"],
        "published_poles_ms": task["poles_ms"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    parser.add_argument("output_json", type=Path, help="new output file")
    args = parser.parse_args()
    root = args.package
    if args.output_json.exists():
        parser.error("Choose a new JSON file")
    binding = read(root / "binding.json")
    require(
        binding["source"] == REVISION
        and binding["protocol"] == PLAN_HASH == sha(root / "protokoll.md")
        and binding["driver"] == DRIVER_HASH == sha(root / "code/budget.py")
        and binding["npz"] == DATA_HASH
        and binding["previous"] == PRIOR_HASH == sha(root / "inputs/tasks.json"),
        "Execution binding mismatch",
    )
    archive = root / "inputs/hanford-pysr-eingaben-001.npz"
    require(sha(archive) == DATA_HASH, "Changed H1 input")
    with np.load(archive, allow_pickle=False) as inputs:
        data = dict(inputs)
    array_bits(data["time_s"], np.arange(205) / 4096, "Time axis")
    task_list = read(root / "ergebnisse/tasks.json")
    tasks = {j["id"]: j for j in task_list}
    prior = {j["id"]: j for j in read(root / "inputs/tasks.json")}
    require(
        len(task_list) == 4
        and tasks.keys() == CASES.keys() == binding["packages"].keys(),
        "Invalid package inventory",
    )
    domains = read(root / "ergebnisse/domain.json")["members"]
    audit = {
        "tasks_sha256": sha(root / "ergebnisse/tasks.json"),
        "input_sha256": DATA_HASH,
        "plan_sha256": PLAN_HASH,
        "execution_commit": REVISION,
        "zero_based_candidate_indices": True,
        "offline_replay": True,
        "structural_checks": "90 decimal digit interval evaluation, no algebraic simplification",
        "cases": {},
    }
    runtimes = {}
    all_costs = []
    starts, ends = [], []
    environment = None
    for name, (freq, n) in CASES.items():
        try:
            expected = {
                "time_s": data["time_s"][:n],
                "observed": data[f"observed_{freq}"][:n],
                "covariance": data[f"covariance_{n}"],
            }
            require(
                binding["packages"][name]
                == {"inputs": fingerprints(expected), "seeds": SEEDS[freq]},
                "Package binding differs from registered data/seeds",
            )
            array_bits(
                expected["observed"],
                data[f"truth_{freq}"][:n] + data["noise"][:n],
                "Injection identity",
            )
            metric = covariance_metric(expected["covariance"])
            report = verify_package(root / "originals" / name, freq, n, data, metric)
            start = read(root / (name + "-start.json"))
            end = read(root / (name + "-end.json"))
            starts.append(datetime.fromisoformat(start["at"]))
            ends.append(datetime.fromisoformat(end["at"]))
            require(
                start["case"] == end["case"] == name
                and ends[-1] >= starts[-1]
                and end["costs"] == report["costs"]
                and end["selected_member_zero_based"] == report["selected_member"]
                and end["status"] == report["package_status"],
                "Package timing/selection identity",
            )
            if report["numerical_environment"] is None:
                require(
                    report["package_status"] == "failed",
                    "Missing numerical environment",
                )
                runtimes[name] = None
            else:
                numerical = dict(report["numerical_environment"])
                runtime = dict(numerical["runtime"])
                runtimes[name] = runtime.pop("affinity")
                require(
                    runtimes[name] == start["cpus"] and len(runtimes[name]) == 1,
                    "Unexpected CPU assignment",
                )
                numerical["runtime"] = runtime
                if environment is not None:
                    require(
                        environment == numerical,
                        "Numerical environments differ beyond CPU assignment",
                    )
                environment = numerical
            all_costs.append(report["costs"])
            audit["cases"][name] = read_metrics(
                root,
                name,
                freq,
                n,
                report,
                data,
                metric,
                tasks[name],
                domains,
                prior[name],
            )
        except (ValueError, KeyError, TypeError, OSError, AssertionError) as err:
            raise ValueError(f"{name}: {err}") from err
        print(name, "verified", flush=True)
    comparison = root / "ergebnisse/comparison.csv"
    check_comparison(comparison, task_list)
    audit["comparison_sha256"] = sha(comparison)
    span = (max(ends) - min(starts)).total_seconds()
    sums = {
        k: sum(c[k] for c in all_costs)
        if all(c[k] is not None for c in all_costs)
        else None
        for k in COST_FIELDS
    }
    costs = read(root / "ergebnisse/costs.json")
    require(
        costs
        == {
            "affinity": runtimes,
            "sum_overlapping": sums,
            "first_start": min(starts).isoformat(),
            "last_finish": max(ends).isoformat(),
            "utc_span_seconds": span,
        },
        "Published total resource costs or elapsed span differ",
    )
    audit["utc_span_seconds"] = span
    audit["sum_overlapping_package_costs"] = sums
    total = sum(
        sum(z["front_sizes"])
        for z in audit["cases"].values()
        if z["status"] == "completed"
    )
    print(f"Four packages, 16 planned starts, {total} candidates verified.")
    with args.output_json.open("x", encoding="utf-8") as file:
        json.dump(audit, file, indent=2, allow_nan=False)
        file.write("\n")


if __name__ == "__main__":
    main()
