"""Publish the full synthetic window run and the smaller evaluation transfer."""

import gzip
import hashlib
import io
import os
import shutil
import stat
import tarfile
import tempfile
import zipfile
from contextlib import nullcontext
from pathlib import Path

MANIFEST = "SHA256SUMS"


def _fsync(path):
    """Persist a staged file or its enclosing directory on Manjaro."""
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _regular(path):
    if not stat.S_ISREG(path.lstat().st_mode):
        raise ValueError(f"Expected a regular file: {path}")

    def open_regular(name, flags):
        return os.open(name, flags | os.O_NOFOLLOW | os.O_NONBLOCK)

    return open(path, "rb", opener=open_regular)


def _digest(path):
    with _regular(path) as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def _inventory(output):
    """Include interrupted attempts, dot files and empty directories explicitly."""
    entries = {}

    def visit(path):
        if "\\" in path.name or not path.name.isprintable():
            raise ValueError(f"Unsafe archive name: {path!r}")
        if stat.S_ISDIR(path.lstat().st_mode):
            if path != output:
                entries[path.relative_to(output).as_posix() + "/"] = None
            for child in sorted(path.iterdir()):
                visit(child)
        else:
            # A local terminal receipt may have two names after an interruption.
            # Both become independent regular members, never archive links.
            entries[path.relative_to(output).as_posix()] = _digest(path)

    visit(output)
    if (
        MANIFEST in entries
        or MANIFEST + "/" in entries
        or "registration.json" not in entries
        or not any(k.startswith("final/") and v for k, v in entries.items())
    ):
        raise ValueError("Missing registration or final files, or reserved SHA256SUMS.")
    return entries


class _Reader:
    """Hash the bytes actually passed to the compressor, including short reads."""

    def __init__(self, stream):
        self.stream = stream
        self.digest = hashlib.sha256()

    def read(self, size):
        chunk = self.stream.read(size)
        self.digest.update(chunk)
        return chunk


def _members(output, entries):
    """Use paths relative to the extracted run directory in the checksum list."""
    prefix = output.name + "/"
    yield prefix, None, 0
    checksums = []
    for name, value in entries.items():
        if value is None:
            yield prefix + name, None, 0
        else:
            checksums.append(f"{value}  {name}\n")
            with _regular(output / name) as stream:
                reader = _Reader(stream)
                yield prefix + name, reader, os.fstat(stream.fileno()).st_size
                if reader.digest.hexdigest() != value:
                    raise ValueError(f"Source changed while packing: {name}")
    data = "".join(checksums).encode()
    yield prefix + MANIFEST, io.BytesIO(data), len(data)


def _zip(destination, members):
    with zipfile.ZipFile(destination, "w") as packed:
        for name, source, size in members:
            entry = zipfile.ZipInfo(name)  # fixed 1980 timestamp
            entry.create_system = 3
            if source is None:
                entry.external_attr = (stat.S_IFDIR | 0o755) << 16 | 0x10
                packed.writestr(entry, b"")
            else:
                entry.external_attr = (stat.S_IFREG | 0o644) << 16
                entry.file_size = size
                entry.compress_type = zipfile.ZIP_DEFLATED
                with packed.open(entry, "w") as target:
                    shutil.copyfileobj(source, target, 1024 * 1024)


def _transfer(destination, members):
    with (
        gzip.GzipFile(filename="", mode="wb", fileobj=destination, mtime=0) as encoded,
        tarfile.open(fileobj=encoded, mode="w|") as packed,
    ):
        for name, source, size in members:
            entry = tarfile.TarInfo(name)
            entry.size = size
            if source is None:
                entry.type = tarfile.DIRTYPE
                entry.mode = 0o755
            packed.addfile(entry, source)


class _Writer:
    """Hash the same non-seekable byte stream during publication and replay."""

    def __init__(self, stream):
        self.stream = stream
        self.digest = hashlib.sha256()
        self.size = 0

    def write(self, data):
        if self.stream is not None:
            self.stream.write(data)
        self.digest.update(data)
        self.size += len(data)
        return len(data)

    def flush(self):
        if self.stream is not None:
            self.stream.flush()


def _prepare(output, entries, destination, pack, pending):
    """Replay the canonical compressed bytes even if an outer checksum exists."""
    path = pending.get(destination, destination)
    with path.open("xb") if destination in pending else nullcontext() as stream:
        writer = _Writer(stream)
        pack(writer, _members(output, entries))
    digest = writer.digest.hexdigest()
    if _digest(path) != digest:
        raise ValueError(f"Archive differs from run data: {path}")
    sidecar = destination.with_name(destination.name + ".sha256")
    expected = f"{digest}  {destination.name}\n".encode()
    if sidecar in pending:
        with pending[sidecar].open("xb") as stream:
            stream.write(expected)
    actual = pending.get(sidecar, sidecar)
    with _regular(actual) as stream:
        if stream.read(len(expected) + 1) != expected:
            raise ValueError(f"Invalid archive checksum: {actual}")
    return {"name": destination.name, "sha256": digest, "bytes": writer.size}


def archive(output: Path, *, write: bool) -> dict:
    """Run under the controller lock after scientific verification.

    Rebuild missing products only. Validate all existing files before publishing
    any new one. Each link installs a complete file atomically without replacing
    another file. An interrupted sequence can be resumed from the same run.
    """
    output = Path(output).absolute()
    if not output.name or output != output.resolve() or not output.is_dir():
        raise ValueError("Expected a run directory without symbolic links.")
    full = output.with_name(output.name + ".zip")
    transfer = output.with_name(output.name + "-auswertung.tar.gz")
    missing = []
    for path in (full, transfer):
        for product in (path, path.with_name(path.name + ".sha256")):
            if not os.path.lexists(product):
                if not write:
                    raise FileNotFoundError(product)
                missing.append(product)
            elif not stat.S_ISREG(product.lstat().st_mode):
                raise ValueError(f"Expected a regular archive product: {product}")

    entries = _inventory(output)
    summary = {
        name: digest
        for name, digest in entries.items()
        if name == "registration.json" or name.startswith("final/")
    }
    with (
        tempfile.TemporaryDirectory(dir=output.parent, prefix=".window-archive-")
        if missing
        else nullcontext()
    ) as stage:
        pending = {p: Path(stage) / p.name for p in missing}
        report = {
            "full": _prepare(output, entries, full, _zip, pending),
            "transfer": _prepare(output, summary, transfer, _transfer, pending),
        }
        if entries != _inventory(output):
            raise ValueError("Window run changed during archiving.")
        for source in pending.values():
            _fsync(source)
        for target, source in pending.items():
            os.link(source, target)
            source.unlink()
            _fsync(output.parent)
    return report
