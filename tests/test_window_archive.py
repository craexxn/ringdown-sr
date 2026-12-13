"""Verify the synthetic window archives independently of their writers."""

import hashlib
import os
import stat
import tarfile
import zipfile
from pathlib import Path

import pytest


@pytest.fixture
def bundle(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    import window_archive

    root = tmp_path / "run"
    (root / "final/plots").mkdir(parents=True)
    (root / "cases/attempt-01/empty").mkdir(parents=True)
    (root / "cases/attempt-02").mkdir()
    (root / "registration.json").write_bytes(b"{}")
    (root / "final/results.json").write_bytes(b'{"cases": []}')
    (root / "final/plots/Messgröße mit Einheit.csv").write_bytes(b"t,s\n0,1\n")
    (root / "cases/attempt-01/.partial").write_bytes(b"interrupted")
    (root / "cases/attempt-02/log").write_bytes(b"done")
    os.link(root / "cases/attempt-02/log", root / "cases/attempt-02/end")
    return window_archive, root


def _file_state(root):
    return {
        p: (p.stat().st_ino, p.stat().st_mtime_ns, p.stat().st_size)
        for p in root.rglob("*")
    }


def _assert_members(members, expected):
    lines = members.pop("run/SHA256SUMS").decode().splitlines()
    assert members == {"run/" + name: raw for name, raw in expected.items()}
    assert sorted(lines) == sorted(
        f"{hashlib.sha256(raw).hexdigest()}  {name}" for name, raw in expected.items()
    )


def test_complete_zip_and_evaluation_transfer(bundle, monkeypatch):
    module, root = bundle
    expected = {
        p.relative_to(root).as_posix(): p.read_bytes()
        for p in root.rglob("*")
        if p.is_file()
    }
    before = _file_state(root)
    with pytest.raises(FileNotFoundError):
        module.archive(root, write=False)
    assert list(root.parent.iterdir()) == [root]
    report = module.archive(root, write=True)
    assert _file_state(root) == before
    assert set(report) == {"full", "transfer"}
    for role, name in (("full", "run.zip"), ("transfer", "run-auswertung.tar.gz")):
        raw = (root.parent / name).read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        assert report[role] == {"name": name, "bytes": len(raw), "sha256": digest}
        assert (root.parent / (name + ".sha256")).read_bytes() == (
            f"{digest}  {name}\n".encode()
        )
    with zipfile.ZipFile(root.parent / "run.zip") as packed:
        assert "run/cases/attempt-01/empty/" in packed.namelist()
        assert len(packed.namelist()) == len(set(packed.namelist()))
        members = {}
        for entry in packed.infolist():
            if entry.is_dir():
                assert stat.S_ISDIR(entry.external_attr >> 16)
            else:
                assert stat.S_ISREG(entry.external_attr >> 16)
                members[entry.filename] = packed.read(entry)
        _assert_members(members, expected)
    with tarfile.open(root.parent / "run-auswertung.tar.gz", "r:gz") as packed:
        assert len(packed.getnames()) == len(set(packed.getnames()))
        assert {e.name for e in packed if e.isdir()} == {
            "run",
            "run/final",
            "run/final/plots",
        }
        assert all(e.isdir() or e.isfile() for e in packed)
        _assert_members(
            {e.name: packed.extractfile(e).read() for e in packed if e.isfile()},
            {
                name: raw
                for name, raw in expected.items()
                if name == "registration.json" or name.startswith("final/")
            },
        )
    # Replay does not need the original mtimes, writable files or scratch space.
    for p in root.rglob("*"):
        os.utime(p, (1, 1))
    frozen = _file_state(root.parent)

    def forbidden(*args, **kwargs):
        pytest.fail("unexpected write during replay")

    monkeypatch.setattr(module.tempfile, "TemporaryDirectory", forbidden)
    monkeypatch.setattr(module, "_fsync", forbidden)
    assert module.archive(root, write=False) == report
    assert module.archive(root, write=True) == report
    assert _file_state(root.parent) == frozen


@pytest.mark.parametrize("after", [1, 2, 3])
def test_interrupted_publication_preserves_completed_files(bundle, monkeypatch, after):
    module, root = bundle
    published = {}
    link = os.link

    def interrupt(source, target):
        if len(published) == after:
            raise InterruptedError
        link(source, target)
        published[target] = (target.stat().st_ino, target.read_bytes())

    with monkeypatch.context() as patch:
        patch.setattr(module.os, "link", interrupt)
        with pytest.raises(InterruptedError):
            module.archive(root, write=True)
    with pytest.raises(FileNotFoundError):
        module.archive(root, write=False)
    assert set(root.parent.iterdir()) == {root, *published}
    report = module.archive(root, write=True)
    for target, original in published.items():
        assert (target.stat().st_ino, target.read_bytes()) == original
    assert module.archive(root, write=False) == report


@pytest.mark.parametrize("filename", ["run.zip", "run-auswertung.tar.gz"])
def test_resealed_or_missing_product_and_mismatching_sidecar(bundle, filename):
    module, root = bundle
    report = module.archive(root, write=True)
    path = root.parent / filename
    sidecar = root.parent / (filename + ".sha256")
    path.unlink()
    with pytest.raises(FileNotFoundError):
        module.archive(root, write=False)
    assert module.archive(root, write=True) == report
    checksum = sidecar.read_bytes()
    sidecar.write_bytes(checksum.replace(filename.encode(), b"wrong"))
    with pytest.raises(ValueError, match="checksum"):
        module.archive(root, write=True)
    raw = path.read_bytes() + b"extra"
    path.write_bytes(raw)
    sidecar.write_bytes(f"{hashlib.sha256(raw).hexdigest()}  {filename}\n".encode())
    frozen = _file_state(root.parent)
    for write in (False, True):
        with pytest.raises(ValueError, match="differs"):
            module.archive(root, write=write)
    assert _file_state(root.parent) == frozen


def test_preexisting_archive_and_racing_publication_are_never_replaced(
    bundle, monkeypatch
):
    module, root = bundle
    destination = root.parent / "run-auswertung.tar.gz"
    destination.write_bytes(b"original")
    with pytest.raises(ValueError, match="differs"):
        module.archive(root, write=True)
    assert destination.read_bytes() == b"original"
    assert not (root.parent / "run.zip").exists()
    destination.unlink()
    link = os.link

    def competing_create(source, target):
        target.write_bytes(b"other writer")
        link(source, target)

    monkeypatch.setattr(module.os, "link", competing_create)
    with pytest.raises(FileExistsError):
        module.archive(root, write=True)
    assert (root.parent / "run.zip").read_bytes() == b"other writer"


@pytest.mark.parametrize(
    "relative",
    ["cases/attempt-01/.partial", "registration.json", "final/results.json"],
)
def test_changed_evidence_rejected_even_during_publication(
    bundle, monkeypatch, relative
):
    module, root = bundle
    transfer = module._transfer

    def change_after_packing(*args):
        transfer(*args)
        (root / relative).write_bytes(b"changed")

    with monkeypatch.context() as patch:
        patch.setattr(module, "_transfer", change_after_packing)
        with pytest.raises(ValueError, match="changed"):
            module.archive(root, write=True)
    assert list(root.parent.iterdir()) == [root]
    module.archive(root, write=True)
    (root / relative).unlink()
    with pytest.raises(ValueError):
        module.archive(root, write=False)


def test_transient_change_between_inventory_checks_is_rejected(bundle, monkeypatch):
    module, root = bundle
    transfer = module._transfer
    path = root / "final/results.json"
    original = path.read_bytes()

    def tamper_while_packing(*args):
        path.write_bytes(b"X" * len(original))
        try:
            transfer(*args)
        finally:
            path.write_bytes(original)

    monkeypatch.setattr(module, "_transfer", tamper_while_packing)
    with pytest.raises(ValueError, match="changed while packing"):
        module.archive(root, write=True)
    assert list(root.parent.iterdir()) == [root]


@pytest.mark.parametrize(
    "relative",
    ["run/alias", "run/final/link", "run.zip", "run-auswertung.tar.gz.sha256"],
)
def test_no_symbolic_links(bundle, relative):
    module, root = bundle
    path = root.parent / relative
    path.symlink_to(root if path.name == "alias" else root / "missing")
    with pytest.raises(ValueError):
        module.archive(root, write=True)
    assert path.is_symlink()


def test_reject_irregular_members_and_symlinked_run(bundle):
    module, root = bundle
    alias = root.parent / "alias"
    alias.symlink_to(root)
    with pytest.raises(ValueError, match="symbolic links"):
        module.archive(alias, write=True)
    alias.unlink()
    for name in ("SHA256SUMS", "line\nbreak", "back\\slash"):
        (root / name).touch()
        with pytest.raises(ValueError):
            module.archive(root, write=True)
        (root / name).unlink()
    os.mkfifo(root / "pipe")
    with pytest.raises(ValueError, match="regular"):
        module.archive(root, write=True)
    assert list(root.parent.iterdir()) == [root]
