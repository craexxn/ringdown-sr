"""Verify publication, independent ZIP replay and crash boundaries of the matrix."""

import hashlib
import importlib
import zipfile
from pathlib import Path

import pytest

from ringdown_sr import assessment_publication as publication
from ringdown_sr import assessment_sources as sources


@pytest.fixture
def bundle(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    module = importlib.import_module("matrix_supplement_archive")
    root = tmp_path / "matrix"
    root.mkdir()
    for name in (
        "registration.json",
        "execution.json",
        "inputs.json",
        "run_state.json",
    ):
        (root / name).write_bytes(sources.json_bytes({"source": name}))
    technical = root / "technical"
    technical.mkdir()
    (technical / "checksums.json").write_text("witness")
    slot = root / "slots" / "first" / "attempt-01"
    (slot / "missing-output").mkdir(parents=True)
    (slot / "worker.log").write_text("interrupted")
    report = {"format": "test-matrix", "results": [1], "required_original": "f" * 64}
    calls = []

    def gallery(directory, *, verify_only):
        calls.append(verify_only)
        originals = {"index.html": b"<p>index</p>", "case/points.csv": b"t,s\n0,1\n"}
        if not verify_only:
            (directory / "case").mkdir(parents=True)
            for name, contents in originals.items():
                (directory / name).write_bytes(contents)
        for name, expected in originals.items():
            assert (directory / name).read_bytes() == expected
        return {
            name: hashlib.sha256(raw).hexdigest() for name, raw in originals.items()
        }

    return module, root, report, gallery, calls


def guard():
    return publication.Consumption(publication.Deadline(120))


def test_publish_exact_archive_and_read_only_replay(bundle, monkeypatch):
    module, root, report, gallery, calls = bundle
    with pytest.raises(ValueError, match="No completed"):
        module.publish(root, report, gallery, verify_only=True, guard=guard())
    assert not (root / "final").exists()
    assert module.publish(root, report, gallery, guard=guard()) == report
    assert calls == [False, True]
    archive = root / "final" / module.ARCHIVE
    with zipfile.ZipFile(archive) as packed:
        assert set(packed.namelist()) == {
            "registration.json",
            "execution.json",
            "inputs.json",
            "technical/",
            "technical/checksums.json",
            "slots/",
            "slots/first/",
            "slots/first/attempt-01/",
            "slots/first/attempt-01/missing-output/",
            "slots/first/attempt-01/worker.log",
            "final/results.json",
            "final/plots/",
            "final/plots/index.html",
            "final/plots/case/",
            "final/plots/case/points.csv",
        }
        assert packed.read("final/results.json") == sources.json_bytes(report)
        assert packed.read("slots/first/attempt-01/worker.log") == b"interrupted"
    checksum = archive.with_name(archive.name + ".sha256")
    assert (
        checksum.read_text()
        == f"{hashlib.sha256(archive.read_bytes()).hexdigest()}  {module.ARCHIVE}\n"
    )
    times = {path: path.stat().st_mtime_ns for path in root.rglob("*")}
    monkeypatch.setattr(
        module, "_fsync", lambda *args: pytest.fail("verify performed a write barrier")
    )
    frozen = guard()
    assert (
        module.publish(root, report, gallery, verify_only=True, guard=frozen) == report
    )
    assert calls == [False, True, True]
    assert times == {path: path.stat().st_mtime_ns for path in root.rglob("*")}
    (root / "technical" / "checksums.json").write_text("late modification")
    with pytest.raises(ValueError, match="scientific sources changed"):
        frozen.check()


def test_resealed_zip_with_changed_evidence_is_rejected(bundle):
    module, root, report, gallery, _ = bundle
    module.publish(root, report, gallery, guard=guard())
    archive = root / "final" / module.ARCHIVE
    edited = root / "resealed.zip"
    with zipfile.ZipFile(archive) as original, zipfile.ZipFile(edited, "x") as changed:
        for entry in original.infolist():
            contents = original.read(entry)
            if entry.filename == "slots/first/attempt-01/worker.log":
                contents = b"wrong"
            changed.writestr(entry, contents)
    edited.replace(archive)
    archive.with_name(archive.name + ".sha256").write_text(
        f"{hashlib.sha256(archive.read_bytes()).hexdigest()}  {module.ARCHIVE}\n"
    )
    with pytest.raises(ValueError, match="Changed matrix archive member"):
        module.publish(root, report, gallery, verify_only=True, guard=guard())


def test_scientific_evidence_mutated_during_publication_prevents_release(
    bundle, monkeypatch
):
    module, root, report, gallery, _ = bundle
    original_sync = module.sync_tree

    def race(staging):
        original_sync(staging)
        (root / "slots" / "first" / "attempt-01" / "worker.log").write_text("edited")

    monkeypatch.setattr(module, "sync_tree", race)
    with pytest.raises(ValueError, match="scientific sources changed"):
        module.publish(root, report, gallery, guard=guard())
    assert not (root / "final").exists()
    assert (root / "slots" / "first" / "attempt-01" / "worker.log").is_file()


def test_failed_export_can_resume_and_symlinked_source_is_rejected(bundle, monkeypatch):
    module, root, report, gallery, _ = bundle

    def interrupt(*args, **kwargs):
        raise InterruptedError("power interruption during staged export")

    with monkeypatch.context() as ctx:
        ctx.setattr(module, "_verify_archive", interrupt)
        with pytest.raises(InterruptedError):
            module.publish(root, report, gallery, guard=guard())
    assert not (root / "final").exists()
    link = root / "slots" / "external"
    link.symlink_to(root / "registration.json")
    with pytest.raises(ValueError, match="Irregular archive member"):
        module.publish(root, report, gallery, guard=guard())
    link.unlink()
    module.publish(root, report, gallery, guard=guard())
    assert (root / "final" / module.ARCHIVE).is_file()
