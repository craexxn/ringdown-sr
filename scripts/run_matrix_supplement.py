"""Plan, run and replay the paired power-ratio supplement to Manjaro 002."""

import argparse
import json
from contextlib import ExitStack
from functools import partial
from pathlib import Path

from main_study_resume_budget import measured
from matrix_supplement_archive import publish
from matrix_supplement_attempts import process_slot
from matrix_supplement_inputs import derive
from matrix_supplement_package import evaluate
from matrix_supplement_plan import CONDITIONS, DURATIONS, LEVELS, build_plan
from matrix_supplement_report import export_case_plots, export_index, summarize
from matrix_supplement_source import (
    imported_records,
    load_baseline,
    load_inputs,
    validate_runtime,
)
from matrix_supplement_technical import preflight
from run_main_study_resume import _atomic, _digest, _locked, _mkdir_durable, _paths

from ringdown_sr import assessment_publication as publication
from ringdown_sr import assessment_sources as sources
from ringdown_sr import main_study as study

FORMAT = "ringdown-sr-matrix-supplement-1"


def _bind(path, document, *, write):
    if path.resolve() != path:
        raise ValueError(f"Redirected supplement artifact: {path}")
    if write and not path.exists():
        _atomic(path.parent, path.name, document)
    if path.read_bytes() != sources.json_bytes(document):
        raise ValueError(f"Supplement binding differs: {path}")


def _inputs_for_case(prepared, plan, cid, clock):
    # The long-lived source guard binds the entire original input inventory.
    # This narrow replay checks one case without retaining its raw background.
    case = study.inputs.read_case(prepared, cid, publication.Consumption(clock))
    levels = plan["signals"][case.spec["signal_id"]]["levels"]
    return case, {
        level: derive(prepared, case, levels[level]["sigma"], DURATIONS, clock=clock)
        for level in LEVELS
    }


def _binding_for(arms):
    return {
        level: {
            condition: {
                "input_sha256": study._input_hash(arrays),
                "estimator_sha256": _digest(estimator),
            }
            for condition, (arrays, estimator) in conditions.items()
        }
        for level, conditions in arms.items()
    }


def _bind_inputs(prepared, plan, output, clock, *, write):
    path = output / "inputs.json"
    if not write and not path.is_file():
        raise ValueError("Missing input registration.")
    cases = {}
    for index, cid in enumerate(plan["case_order"], 1):
        print(f"Eingaben {index}/{len(plan['case_order'])}  {cid}", flush=True)
        _, arms = _inputs_for_case(prepared, plan, cid, clock)
        cases[cid] = _binding_for(arms)
    document = {"plan_sha256": _digest(plan), "cases": cases}
    _bind(path, document, write=write)
    return document


def _check_import(prepared, case, condition, arrays, record):
    original = study.inputs.arm_arrays(prepared, case, condition)
    if (
        record["source_identity"]["input_sha256"] != study._input_hash(original)
        or record["source_identity"]["condition"] != condition
        or record["source_identity"]["case_id"] != case.spec["id"]
    ):
        raise ValueError("Imported package is bound to different original inputs.")
    # Check all supplement inputs against the original observable, evaluation
    # arrays and weight, including absence of a weight where it was unavailable.
    for name, value in arrays.items():
        if name not in original:
            raise ValueError("Unexpected imported input role: " + name)
        expected = original[name]
        if (value is None) != (expected is None) or (
            value is not None
            and sources.fingerprint(value) != sources.fingerprint(expected)
        ):
            raise ValueError("Changed imported package input: " + name)


def _slot_dirs(output, plan):
    """Reject unregistered case/level/condition directories, including imported slots."""
    root = output / "slots"
    if not root.is_dir() or root.resolve() != root:
        raise ValueError("Missing regular supplementary slot directory.")
    present = set()
    for case_path in root.iterdir():
        if (
            case_path.name not in plan["cases"]
            or not case_path.is_dir()
            or case_path.is_symlink()
        ):
            raise ValueError("Unexpected supplementary case directory.")
        allowed = {
            (row["level"], row["condition"])
            for row in plan["cases"][case_path.name]["slots"]
            if row["origin"] == "fresh"
        }
        for level_path in case_path.iterdir():
            if (
                level_path.name not in LEVELS
                or level_path.is_symlink()
                or not level_path.is_dir()
            ):
                raise ValueError("Unexpected supplementary level directory.")
            for slot in level_path.iterdir():
                if (
                    (level_path.name, slot.name) not in allowed
                    or slot.is_symlink()
                    or not slot.is_dir()
                ):
                    raise ValueError(
                        "Unexpected or imported supplementary slot directory."
                    )
                present.add(slot.relative_to(root).parts)
    order = [
        (cid, row["level"], row["condition"])
        for cid in plan["case_order"]
        for row in plan["cases"][cid]["slots"]
        if row["origin"] == "fresh"
    ]
    if present != set(order[: len(present)]):
        raise ValueError("Gap in registered supplementary slot order.")


def _collect(
    output, prepared, plan, gates, imported, inputs, execution, guard, *, write
):
    records, ledger, snapshots = {}, {}, {}
    previous_slot = None
    root = output / "slots"
    if write:
        _mkdir_durable(root)
    _slot_dirs(output, plan)
    for index, cid in enumerate(plan["case_order"], 1):
        case, arms = _inputs_for_case(prepared, plan, cid, guard.clock)
        sources._same(
            _binding_for(arms), inputs["cases"][cid], "Changed supplement inputs."
        )
        for row in plan["cases"][cid]["slots"]:
            level, condition = row["level"], row["condition"]
            arrays, estimator = arms[level][condition]
            key = cid, level, condition
            if row["origin"] == "main_002":
                record = imported[cid, condition]
                _check_import(prepared, case, condition, arrays, record)
            else:
                slot = root / cid / level / condition
                if write:
                    _atomic(
                        output,
                        "status.json",
                        {
                            "phase": "Pakete",
                            "case": cid,
                            "level": level,
                            "condition": condition,
                            "slots_checked": len(records),
                            "planned": plan["counts"]["packages"],
                        },
                    )
                    _mkdir_durable(slot)
                digest = _digest(
                    [
                        execution,
                        previous_slot,
                        *key,
                        inputs["cases"][cid][level][condition],
                    ]
                )

                assess = partial(
                    evaluate,
                    prepared=prepared,
                    case=case,
                    condition=condition,
                    arrays=arrays,
                    estimator=estimator,
                    gates=gates,
                )
                record, attempts = process_slot(
                    slot, digest, condition, assess, write=write, clock=guard.clock
                )
                rel = slot.relative_to(output).as_posix()
                ledger[rel] = attempts
                previous_slot = _digest([digest, attempts])
                snapshots[slot] = _digest(study._tree_hashes(slot))
            records[key] = {
                **record,
                "matrix_origin": row["origin"],
                "matrix_case_id": cid,
                "matrix_level": level,
                "matrix_condition": condition,
            }
        print(
            f"Fälle {index}/{len(plan['case_order'])}  {cid}, {len(records)} Pakete geprüft",
            flush=True,
        )

    def verify_slots():
        _slot_dirs(output, plan)
        for slot, expected in snapshots.items():
            guard.clock.check()
            if _digest(study._tree_hashes(slot)) != expected:
                raise ValueError(f"Supplement raw evidence changed: {slot}")

    guard.callbacks.append(verify_slots)
    return records, ledger


def _status(output):
    path = output / "status.json"
    if path.resolve() != path:
        raise ValueError("Redirected status file.")
    if not path.exists():
        print("Noch kein gespeicherter Fortschritt.")
        return
    state = sources.read_json(path.read_bytes())
    print(
        f"{state['phase']} | {state.get('slots_checked', 0)}/{state['planned']} Pakete"
    )
    if "case" in state:
        print(f"{state['case']}  {state['level']}  {state['condition']}")
    print(
        "Gespeicherter Stand; nach einer Unterbrechung kann die letzte Phase stehen bleiben."
    )


def _session(action, source, output, continuation, original_controller, operation):
    write = action != "verify" and not (output / "final").exists()
    runtime = validate_runtime()
    # Each native call has its original scientific deadline; this outer bound
    # also covers 640 packages, independent source replay, checks and exports.
    seconds = (
        640 * study.search.PACKAGE_SECONDS if action == "run" else 0
    ) + 4 * study.VERIFY_SECONDS
    guard = publication.Consumption(publication.Deadline(seconds))
    guard.callbacks.append(
        lambda: sources._same(
            validate_runtime(), runtime, "Supplement checkout changed."
        )
    )
    reg_path = output / "registration.json"
    if not reg_path.exists() and any(
        not (p.name.startswith(".writing-") and p.is_file() and not p.is_symlink())
        for p in output.iterdir()
    ):
        raise ValueError(
            "An existing output cannot be adopted without its registration."
        )
    if action in ("run", "verify"):
        with measured("complete_original_002_replay"):
            prepared, gates, baseline, receipt = load_baseline(
                source, continuation, original_controller, guard
            )
    else:
        prepared = load_inputs(source, guard)
    plan = build_plan(prepared)
    registration = {"format": FORMAT, "runtime": runtime, "plan": plan}
    _bind(reg_path, registration, write=write)
    with measured("supplement_input_registration"):
        inputs = _bind_inputs(prepared, plan, output, guard.clock, write=write)
    if action == "plan":
        guard.check()
        print(json.dumps(plan["counts"], sort_keys=True))
        return plan
    if action == "preflight":
        gates = study._gates(prepared, source / "technical", guard)
    with measured("supplement_technical"):
        technical = preflight(
            source, output / "technical", plan, gates, verify_only=not write
        )
    technical_tree = study._hold_tree(output / "technical", guard)
    if action == "preflight":
        guard.check()
        return technical
    execution = {
        "registration_sha256": _digest(registration),
        "input_manifest_sha256": _digest(inputs),
        "technical_sha256": _digest(technical),
        "technical_files_sha256": _digest(technical_tree),
        "original_002": receipt,
    }
    _bind(output / "execution.json", execution, write=write)

    def recheck_bindings():
        _bind(reg_path, registration, write=False)
        _bind(output / "inputs.json", inputs, write=False)
        _bind(output / "execution.json", execution, write=False)

    guard.callbacks.append(recheck_bindings)
    guard.check()
    records, ledger = _collect(
        output,
        prepared,
        plan,
        gates,
        imported_records(baseline),
        inputs,
        _digest(execution),
        guard,
        write=write,
    )
    if write:
        # A reaped-child measurement cannot include work of orphaned timed-out
        # processes. Conservatively inherit any unknown native CPU measurement.
        operation.cpu_complete = all(
            r["costs"].get(field) is not None
            for r in records.values()
            if r["matrix_origin"] == "fresh"
            for field in ("cpu_user_seconds", "cpu_system_seconds")
        )
    report = {
        "format": FORMAT + "-results",
        "status": "completed",
        "execution": execution,
        "counts": plan["counts"],
        "scientific_summary": summarize(prepared, records),
        "records": list(records.values()),
        "new_attempts": ledger,
        "source_cost_scope": "Imported package costs belong to run 002; package and worker timings are nested.",
    }

    def gallery(directory, *, verify_only):
        if not verify_only:
            directory.mkdir(exist_ok=True)
        files = {}
        for cid in plan["case_order"]:
            case, arms = _inputs_for_case(prepared, plan, cid, guard.clock)
            sources._same(
                _binding_for(arms), inputs["cases"][cid], "Changed gallery inputs."
            )
            for level in LEVELS:
                for condition in CONDITIONS:
                    files.update(
                        export_case_plots(
                            directory,
                            case,
                            level,
                            condition,
                            arms[level][condition][0],
                            records[cid, level, condition],
                            verify_only=verify_only,
                        )
                    )
        files.update(
            export_index(directory, prepared, records, verify_only=verify_only)
        )
        return files

    if write:
        _atomic(
            output,
            "status.json",
            {
                "phase": "Galerie und Archiv werden geprüft",
                "slots_checked": len(records),
                "planned": len(records),
            },
        )
    with measured("matrix_publication_replay"):
        result = publish(output, report, gallery, verify_only=not write, guard=guard)
    guard.check()
    if action == "run":
        # Also seal the status after recovering a fully published archive.
        # Atomic replacement flushes the parent containing both entries.
        _atomic(
            output,
            "status.json",
            {
                "phase": "abgeschlossen",
                "slots_checked": len(records),
                "planned": len(records),
            },
        )
    return result


def execute(action, source, output, *, continuation=None, original_controller=None):
    if action not in ("plan", "preflight", "run", "verify", "status"):
        raise ValueError("Unknown supplementary operation.")
    source, output = _paths(source, output)
    if action == "status":
        return _status(output)
    if action in ("run", "verify") and (
        continuation is None or original_controller is None
    ):
        raise ValueError(
            "Scientific execution requires the completed original continuation and its controller."
        )
    for path in (continuation, original_controller):
        if path is not None:
            _paths(path, output)
    with ExitStack() as stack:
        if action in ("run", "verify"):
            # Original verification subprocess takes compatible shared locks.
            stack.enter_context(_locked(source, exclusive=False))
            stack.enter_context(_locked(Path(continuation), exclusive=False))
        if action != "verify":
            _mkdir_durable(output)
        stack.enter_context(_locked(output, exclusive=action != "verify"))
        study._install_handlers(stack)
        with measured("matrix_" + action) as operation:
            return _session(
                action, source, output, continuation, original_controller, operation
            )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "action", choices=("plan", "preflight", "run", "verify", "status")
    )
    for name in ("source", "output", "continuation", "original-controller"):
        parser.add_argument(
            "--" + name, type=Path, required=name in ("source", "output")
        )
    args = parser.parse_args()
    execute(
        args.action,
        args.source,
        args.output,
        continuation=args.continuation,
        original_controller=args.original_controller,
    )


if __name__ == "__main__":
    main()
