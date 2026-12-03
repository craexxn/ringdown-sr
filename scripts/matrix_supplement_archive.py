"""Publish the replayed matrix and a streamed archive of its new raw evidence."""

import hashlib
import re
import stat
import tempfile
import zipfile
from pathlib import Path

from main_study_resume_cases import _fsync, sync_tree
from main_study_resume_output import _checked_archive, _digest, _files

from ringdown_sr import assessment_sources as sources

ARCHIVE = "matrix-supplement.zip"
RAW_FILES = ("registration.json", "inputs.json", "execution.json")
RAW_DIRECTORIES = ("slots", "technical")
PRODUCTS = {"results.json", "plots", ARCHIVE, ARCHIVE + ".sha256"}


def _members(root, names, prefix=""):
    """Keep archived directories (including empty ones) as explicit members."""
    members = {}
    for name in names:
        for path in _files(root / name):
            entry = prefix + path.relative_to(root).as_posix()
            if "\\" in entry:
                raise ValueError(f"Unrepresentable matrix archive path: {entry}")
            members[entry + ("/" if path.is_dir() else "")] = path
    return members


def _raw_members(output):
    if not all((output / name).is_dir() for name in RAW_DIRECTORIES) or not all(
        (output / name).is_file() for name in RAW_FILES
    ):
        raise ValueError("Missing or irregular supplement source files.")
    return _members(output, (*RAW_FILES, *RAW_DIRECTORIES))


def _digests(members):
    return {
        name: None if name.endswith("/") else _digest(path)
        for name, path in members.items()
    }


def _verify_archive(archive, expected):
    with zipfile.ZipFile(archive) as packed:
        entries = packed.infolist()
        if len(entries) != len(expected) or {e.filename for e in entries} != set(
            expected
        ):
            raise ValueError("Matrix archive member inventory differs.")
        for entry in entries:
            digest = expected[entry.filename]
            mode = entry.external_attr >> 16
            if digest is None:
                if not entry.is_dir() or not stat.S_ISDIR(mode) or entry.file_size:
                    raise ValueError("Irregular archived directory.")
                continue
            if not stat.S_ISREG(mode):
                raise ValueError("Irregular archived file.")
            with packed.open(entry) as stream:
                if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
                    raise ValueError("Changed matrix archive member: " + entry.filename)


def _archive_digest(archive):
    sidecar = archive.with_name(archive.name + ".sha256")
    if not sidecar.is_file() or sidecar.is_symlink():
        raise ValueError("Missing or irregular matrix archive checksum.")
    return _checked_archive(archive)


def _check_plots(root, hashes):
    if (
        not isinstance(hashes, dict)
        or "index.html" not in hashes
        or any(
            not isinstance(value, str) or not re.fullmatch(r"[a-f0-9]{64}", value)
            for value in hashes.values()
        )
    ):
        raise ValueError("Invalid verified gallery inventory.")
    members = _members(root, ("plots",), "final/")
    files = {
        name.removeprefix("final/plots/") for name in members if not name.endswith("/")
    }
    if files != set(hashes):
        raise ValueError("Gallery inventory differs from the verified plot products.")
    return {
        name: None if name.endswith("/") else hashes[name.removeprefix("final/plots/")]
        for name in members
    }


def publish(output, report, gallery, *, verify_only=False, guard):
    """Run under the controller lock. Verify existing releases without modifying them."""
    output = Path(output).absolute()
    final = output / "final"
    if output != output.resolve() or not output.is_dir() or final.is_symlink():
        raise ValueError("Use a regular supplementary run path without symbolic links.")
    if verify_only and not final.is_dir():
        raise ValueError("No completed matrix publication to verify.")
    expected_report = sources.json_bytes(report)
    original = _digests(_raw_members(output))
    guard.check()

    def prepare(root, *, create):
        result = root / "results.json"
        archive = root / ARCHIVE
        if create:
            with result.open("xb") as stream:
                stream.write(expected_report)
            built = gallery(root / "plots", verify_only=False)
        if (
            result.is_symlink()
            or not result.is_file()
            or result.read_bytes() != expected_report
        ):
            raise ValueError("Supplementary results differ from the scientific replay.")
        if (root / "plots").is_symlink() or not (root / "plots").is_dir():
            raise ValueError("Missing regular supplementary gallery.")
        hashes = gallery(root / "plots", verify_only=True)
        if create and hashes != built:
            raise ValueError(
                "Gallery differs between publication and independent replay."
            )
        expected = {
            **original,
            "final/results.json": sources.sha256(expected_report),
            **_check_plots(root, hashes),
        }

        def all_members(location):
            return _raw_members(output) | _members(
                location, ("results.json", "plots"), "final/"
            )

        if create:
            members = all_members(root)
            if set(expected) != set(members):
                raise ValueError("Source inventory changed before archiving.")
            with zipfile.ZipFile(
                archive,
                "x",
                compression=zipfile.ZIP_DEFLATED,
                compresslevel=3,
                strict_timestamps=False,
            ) as packed:
                for name, path in members.items():
                    packed.write(path, name)
            with (root / (ARCHIVE + ".sha256")).open("x", encoding="ascii") as stream:
                stream.write(f"{_digest(archive)}  {ARCHIVE}\n")
        archive_sha = _archive_digest(archive)
        _verify_archive(archive, expected)

        def unchanged(location):
            if {p.name for p in location.iterdir()} != PRODUCTS:
                raise ValueError("Unexpected final matrix publication inventory.")
            if _digests(all_members(location)) != expected:
                raise ValueError("Matrix publication or scientific sources changed.")
            if _archive_digest(location / ARCHIVE) != archive_sha:
                raise ValueError(
                    "Matrix archive changed after its member verification."
                )

        return unchanged

    if final.exists():
        if not final.is_dir():
            raise ValueError("Matrix publication is not a directory.")
        unchanged = prepare(final, create=False)
        guard.check()
        unchanged(final)
    else:
        with tempfile.TemporaryDirectory(dir=output, prefix=".publishing-") as name:
            stage = Path(name)
            unchanged = prepare(stage, create=True)
            sync_tree(stage)
            guard.check()
            unchanged(stage)
            stage.rename(final)
    if not verify_only:
        _fsync(output)
    guard.callbacks.append(lambda: unchanged(final))
    return report
