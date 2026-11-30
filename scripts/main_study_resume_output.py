"""Publish the separately bound, replayable scientific result of the continuation."""

import hashlib
import stat
import tarfile
import tempfile
import zipfile
from pathlib import Path

from main_study_resume_cases import _fsync, sync_tree

from ringdown_sr import assessment_publication as publication
from ringdown_sr import assessment_sources as sources
from ringdown_sr import main_study as study
from ringdown_sr import main_study_assessment as assessment
from ringdown_sr import main_study_plots as plots

FORMAT = "ringdown-sr-main-study-continuation-results-1"
ARCHIVE = "continuation.zip"


def _digest(path):
    if path.absolute() != path.resolve() or not path.is_file():
        raise ValueError(f"Expected a regular file without symlinks: {path}")
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def _checked_archive(path):
    value = _digest(path)
    sidecar = path.with_name(path.name + ".sha256")
    expected = f"{value}  {path.name}\n".encode()
    if sidecar.is_symlink() or sidecar.read_bytes() != expected:
        raise ValueError(f"Archive checksum differs: {path}")
    return value


def _shared_dependency(original, archive):
    """Verify the external original shared archive against its on-disk partition."""
    print(
        "Gemeinsames Originalarchiv mit Prüfsumme und Quelldateien vergleichen ...",
        flush=True,
    )
    value = _checked_archive(archive)
    files = {}
    for name in ("inputs", "technical", "technical-plots"):
        for path in _files(original / name):
            if path.is_file():
                files[path.relative_to(original).as_posix()] = path
        for suffix in ("-call.json", "_call.json"):
            path = original / (name + suffix)
            if path.exists() or path.is_symlink():
                files[path.name] = path
    inventory = {name: _digest(path) for name, path in files.items()}
    prefix = original.name + "/"
    expected = {prefix + name: digest for name, digest in inventory.items()}
    receipt_name = prefix + "ARCHIVE-shared.json"
    seen = set()
    with tarfile.open(archive, "r|gz") as packed:
        for member in packed:
            if (
                not member.isfile()
                or member.name in seen
                or (member.name not in expected and member.name != receipt_name)
            ):
                raise ValueError("Unexpected shared archive member.")
            with packed.extractfile(member) as stream:
                if member.name == receipt_name:
                    receipt = sources.read_json(stream.read())
                    if (
                        receipt.get("format") != "ringdown-sr-main-study-archive-1"
                        or receipt.get("part") != "shared"
                        or receipt.get("run_directory_name") != original.name
                        or receipt.get("required_archives_sha256") != {}
                        or receipt.get("files_sha256") != inventory
                    ):
                        raise ValueError(
                            "Shared archive receipt differs from original partition."
                        )
                elif (
                    hashlib.file_digest(stream, "sha256").hexdigest()
                    != expected[member.name]
                ):
                    raise ValueError(
                        "Shared archive member differs from original partition."
                    )
            seen.add(member.name)
    if seen != set(expected) | {receipt_name}:
        raise ValueError("Shared archive omits original evidence.")
    return {"name": archive.name, "sha256": value}


def section_summary(records, signal_id):
    summary = assessment.summary(records, signal_id=signal_id)
    # Frozen summary counts all included original calls. Only the case ledger
    # distinguishes work done in 002 from work done in the continuation.
    summary["source_assessment_format"] = summary["format"]
    summary["format"] = FORMAT + "-summary"
    summary["included_search_calls"] = summary.pop("new_search_calls")
    summary["planned_search_calls"] = summary.pop("planned_new_search_calls")
    summary["included_package_costs"] = summary.pop("new_package_costs")
    for model in summary["signals"][signal_id]["models"].values():
        for arm in model["conditions"].values():
            arm["included_search_calls"] = arm.pop("new_search_calls")
    return summary


def _report(output, prepared, receipt, cases, ledger, shared):
    reused = receipt["completed_case_ids"]
    planned = list(prepared.cases)
    fresh = [cid for cid in planned if cid not in reused]
    if (
        set(cases) != set(planned)
        or planned[: len(reused)] != reused
        or ledger["reused_case_ids"] != reused
        or ledger["new_case_ids"] != fresh
    ):
        raise ValueError("Continuation case inventory or attribution differs.")
    sections = {}
    for signal in study.SIGNALS:
        records, origins = [], {}
        for cid in study._section_ids(prepared, signal):
            case, call = cases[cid]
            items = case["assessments"]
            if (
                case["case"]["id"] != cid
                or len(items) != len(plots.LABELS)
                or {r["source_identity"]["condition"] for r in items}
                != set(plots.LABELS)
                or any(
                    r["source_identity"]["case_id"] != cid
                    or r["source_identity"]["signal_id"] != signal
                    for r in items
                )
                or case["search_calls"] != sum(r["search_calls"] for r in items)
            ):
                raise ValueError("Joined case differs from verified scientific slots.")
            if cid in reused and (
                call["source_report_sha256"] != receipt["case_report_sha256"][cid]
                or call != receipt["case_call_costs"][cid]
            ):
                raise ValueError("Original case report or accounting changed.")
            records.extend(items)
            origins[cid] = {
                "origin": "original_002" if cid in reused else "continuation",
                "case_report_sha256": call["source_report_sha256"],
                "case_call": call,
                "included_search_calls": case["search_calls"],
            }
        sections[signal] = {
            "signal_id": signal,
            "signal_normalization": study._signal_normalization(prepared, signal),
            "assessments": records,
            "summary": section_summary(records, signal),
            "cases": origins,
        }
    return {
        "format": FORMAT,
        "status": "completed",
        "source_receipt": receipt,
        "continuation_registration_sha256": _digest(output / "registration.json"),
        "first_section_checkpoint_sha256": _digest(output / "section-200.json"),
        "required_shared_archive": _shared_dependency(prepared.root.parent, shared),
        "cost_ledger": ledger,
        "cost_scope": (
            "Included cases and packages are nested costs. Original aborted section "
            "costs include its prefix and aborted case. Interrupted attempts remain "
            "in the ledger separately, including unavailable measurements."
        ),
        "reused_case_count": len(reused),
        "new_case_count": len(fresh),
        "sections": sections,
    }


def _plot_sources(report, prepared):
    digest = sources.sha256(sources.json_bytes(report))
    receipt = report["source_receipt"]
    return {
        signal: {
            "run_id": "continued-main-study",
            "source_report_sha256": digest,
            "preparation_sha256": receipt["preparation_sha256"],
            "technical_report_sha256": receipt["technical_report_sha256"],
            "execution_software": prepared.manifest["software"],
            "verification_software": prepared.manifest["software"],
            "signal_normalization": section["signal_normalization"],
        }
        for signal, section in report["sections"].items()
    }


def _case_records(prepared, section, clock):
    indexed = {
        r["source_identity"]["case_id"] + "-" + r["source_identity"]["condition"]: r
        for r in section["assessments"]
    }
    for cid in section["cases"]:
        # A fresh consumption scope avoids rehashing all previous background
        # recordings every time read_case checks this case.
        case = plots.inputs.read_case(
            prepared, cid, consumed=publication.Consumption(clock), regenerate=False
        )
        for arm in plots.LABELS:
            stem = cid + "-" + arm
            yield stem, case, indexed[stem]


def _export(root, report, prepared):
    source = _plot_sources(report, prepared)

    def build(consumed):
        metadata, payloads = {}, {}
        for signal, section in report["sections"].items():
            print(
                f"{signal}: Originalformeln, Punktdaten und Diagramme exportieren ...",
                flush=True,
            )
            for stem, case, record in _case_records(prepared, section, consumed.clock):
                _, entry, files = plots._output_payload(
                    record, prepared, case, source=source[signal]
                )
                metadata[stem] = entry
                payloads.update(files)
            payloads.update(plots._overview_payloads(section))
        payloads["index.html"] = plots._index(
            metadata,
            study.SIGNALS,
            False,
            {signal: entry["signal_normalization"] for signal, entry in source.items()},
        )
        return plots._build_report(metadata, source, study.SIGNALS), payloads

    plots._transaction(root, build)


def _verify_plots(root, prepared, report, guard):
    plot_cost = _digest(plots._timing_path(root))
    actual = plots.verify_export(root)
    source = _plot_sources(report, prepared)
    if (
        actual["technical"]
        or actual["source"] != source
        or actual["signal_ids"] != list(study.SIGNALS)
    ):
        raise ValueError("Plot gallery points to different scientific results.")
    for section in report["sections"].values():
        # Rebuild the tables from the verified original assessments. Figure bytes
        # remain bound by the plot manifest and may depend on the renderer.
        for name, data in plots._overview_payloads(section).items():
            if name.endswith((".json", ".csv")) and actual["payload_sha256"][
                name
            ] != sources.sha256(data):
                raise ValueError(
                    "Overview table differs from the replayed assessments: " + name
                )
        # Recompute original point values and slot metadata without rendering,
        # fitting or selecting another candidate.
        for stem, case, record in _case_records(prepared, section, guard.clock):
            entry = sources.read_json((root / (stem + ".json")).read_bytes())
            reason = record.get("reason") or record["primary"]["reason"]
            candidate = record["original_candidate"]
            arrays = plots.inputs.arm_arrays(
                prepared, case, record["source_identity"]["condition"]
            )
            rows, metrics, peaks = plots.point_data(
                candidate,
                arrays,
                abs(float(case.spec["signal"]["amplitude"])),
                reason=reason,
            )
            fields = {
                "identity": {
                    **record["source_identity"],
                    **plots._selection(record, case, False),
                },
                "candidate": candidate,
                "reason": reason,
                "status": record["status"],
                "costs": record["costs"],
                "supplemental": record["supplemental"],
                "topology_descriptor": record["topology_descriptor"],
                "metrics": metrics,
                "peaks": peaks,
                "points_csv_sha256": sources.sha256(plots.shared._csv(rows)),
            }
            if any(entry[key] != value for key, value in fields.items()):
                raise ValueError(
                    "Plot metadata or points differ from the verified original: " + stem
                )

    verified = {
        **actual["payload_sha256"],
        publication.REPORT: sources.sha256(sources.json_bytes(actual)),
        publication.SUMMARY: sources.sha256(plots.SUMMARY.encode()),
    }
    verified[publication.MANIFEST] = sources.sha256(sources.json_bytes(verified))
    return {
        **{
            "continuation/final/plots/" + name: digest
            for name, digest in verified.items()
        },
        "continuation/final/plots-call.json": plot_cost,
        "continuation/final/results.json": sources.sha256(sources.json_bytes(report)),
    }


def _files(path):
    if path.absolute() != path.resolve():
        raise ValueError(f"Symlink in archive source: {path}")
    if path.is_file():
        yield path
        return
    if not path.is_dir():
        raise ValueError(f"Missing archive source: {path}")
    yield path
    for item in sorted(path.rglob("*")):
        if item.is_symlink() or not (item.is_dir() or item.is_file()):
            raise ValueError(f"Irregular archive member: {item}")
        yield item


def _inventory(output, original, final, shared):
    # The shared archive already holds the inputs, technical run and its plots.
    # The original 200 Hz section, including the partial case, is separate.
    paths = {}
    for base, prefix, roots in (
        (
            original,
            "original/" + original.name,
            [
                original / "workflow_state.json",
                original / study.SIGNALS[0],
                study._call_path(original / study.SIGNALS[0]),
                shared.with_name(shared.name + ".sha256"),
            ],
        ),
        (
            output,
            "continuation",
            [
                output / "registration.json",
                output / "section-200.json",
                output / "attempts",
            ],
        ),
        (
            final,
            "continuation/final",
            [final / "results.json", final / "plots", final / "plots-call.json"],
        ),
    ):
        for path in roots:
            for item in _files(path):
                name = prefix + "/" + item.relative_to(base).as_posix()
                paths[name + ("/" if item.is_dir() else "")] = item
    return paths


def _archive(output, original, final, shared, verified_products, *, create):
    print(
        "Fortsetzungsarchiv mit allen ursprünglichen und neuen Fallbelegen prüfen ...",
        flush=True,
    )
    archive = final / ARCHIVE
    members = _inventory(output, original, final, shared)
    if create:
        with zipfile.ZipFile(
            archive,
            "x",
            compression=zipfile.ZIP_DEFLATED,
            compresslevel=3,
            strict_timestamps=False,
        ) as packed:
            for name, path in members.items():
                packed.write(path, name)
        with (final / (ARCHIVE + ".sha256")).open("x") as stream:
            stream.write(f"{_digest(archive)}  {ARCHIVE}\n")
    archive_hash = _checked_archive(archive)
    verified_files = {}
    with zipfile.ZipFile(archive) as packed:
        entries = packed.infolist()
        if len(entries) != len(members) or {entry.filename for entry in entries} != set(
            members
        ):
            raise ValueError("Continuation archive inventory differs.")
        for entry in entries:
            mode = entry.external_attr >> 16
            if entry.is_dir():
                if not stat.S_ISDIR(mode) or entry.file_size:
                    raise ValueError("Invalid archived directory.")
                continue
            if not stat.S_ISREG(mode):
                raise ValueError("Irregular continuation archive member.")
            with packed.open(entry) as stream:
                value = hashlib.file_digest(stream, "sha256").hexdigest()
            verified_files[entry.filename] = value
            if value != _digest(members[entry.filename]):
                raise ValueError(
                    "Continuation archive member differs: " + entry.filename
                )

    if any(
        verified_files.get(name) != value for name, value in verified_products.items()
    ):
        raise ValueError("Archived results differ from verified scientific products.")

    def unchanged(current_final):
        current = _inventory(output, original, current_final, shared)
        if (
            current.keys() != members.keys()
            or _checked_archive(current_final / ARCHIVE) != archive_hash
            or any(
                _digest(current[name]) != value
                for name, value in verified_files.items()
            )
        ):
            raise ValueError(
                "Continuation archive or its source changed during verification."
            )

    return unchanged


def finalize(output, prepared, receipt, cases, ledger, guard, *, verify_only=False):
    """Bind complete, independently replayed cases and atomically release the gallery and archive."""
    output = Path(output).absolute()
    original = prepared.root.parent.absolute()
    if (
        output != output.resolve()
        or original != original.resolve()
        or output.is_relative_to(original)
        or original.is_relative_to(output)
    ):
        raise ValueError("Expected separate regular source and continuation roots.")
    final = output / "final"
    if final.is_symlink():
        raise ValueError("Continuation publication cannot be a symlink.")
    shared = original / "archives" / (original.name + "-shared.tar.gz")
    report = _report(output, prepared, receipt, cases, ledger, shared)
    expected = sources.json_bytes(report)

    def check(root, *, create):
        if create:
            (root / "results.json").write_bytes(expected)
            _export(root / "plots", report, prepared)
        if (root / "results.json").is_symlink() or (
            root / "results.json"
        ).read_bytes() != expected:
            raise ValueError(
                "Continuation result differs from independently replayed cases."
            )
        verified_products = _verify_plots(root / "plots", prepared, report, guard)
        unchanged = _archive(
            output, original, root, shared, verified_products, create=create
        )
        if {p.name for p in root.iterdir()} != {
            "results.json",
            "plots",
            "plots-call.json",
            ARCHIVE,
            ARCHIVE + ".sha256",
        }:
            raise ValueError("Unexpected continuation publication inventory.")
        guard.check()
        if _checked_archive(shared) != report["required_shared_archive"]["sha256"]:
            raise ValueError("Required shared archive changed.")
        unchanged(root)
        return unchanged

    if final.exists() or verify_only:
        if not final.is_dir():
            raise ValueError("Missing completed continuation publication.")
        unchanged = check(final, create=False)
    else:
        with tempfile.TemporaryDirectory(
            dir=output, prefix=".publishing-"
        ) as temporary:
            stage = Path(temporary)
            unchanged = check(stage, create=True)
            sync_tree(stage)
            stage.rename(final)
    if not verify_only:
        # A previous execution may have stopped between rename and parent fsync.
        _fsync(output)
    guard.callbacks.append(lambda: unchanged(final))
    return report
