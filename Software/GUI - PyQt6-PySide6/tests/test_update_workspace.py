"""Regression tests for isolated updater workspaces (no live installation)."""
import zipfile
from pathlib import Path

import pytest

from spikeling_gui.updates import installer


@pytest.fixture
def install(tmp_path, monkeypatch):
    monkeypatch.setattr(installer, "is_frozen", lambda: True)
    monkeypatch.setattr(installer, "host_platform_key", lambda: "Windows")
    directory = tmp_path / "installation"
    directory.mkdir()
    (directory / "Spikeling.exe").write_bytes(b"old executable")
    return directory


def archive_at(path, *, binary=True):
    with zipfile.ZipFile(path, "w") as archive:
        if binary:
            archive.writestr("release/Spikeling.exe", b"new executable")
        archive.writestr("release/Data/Recordings/session.csv", b"shipped data")
        archive.writestr("release/Data/Neurons/new.csv", b"new neuron")
    return path


def test_download_directories_are_unique(install):
    first = installer.new_download_directory(install)
    second = installer.new_download_directory(install)
    assert first != second
    assert first.parent == second.parent == install / installer.STAGING_DIRNAME
    assert first.is_dir() and second.is_dir()


def test_staging_keeps_download_and_previous_state(install):
    download = installer.new_download_directory(install)
    archive = archive_at(download / "candidate.zip")
    before = archive.read_bytes()
    root = install / installer.STAGING_DIRNAME
    old_stage = root / "stage-previous"
    old_stage.mkdir()
    (old_stage / "recovery.txt").write_text("retain me")
    recording = install / "Data/Recordings/session.csv"
    recording.parent.mkdir(parents=True)
    recording.write_bytes(b"user data")

    plan = installer.stage_update(archive, install)
    assert archive.read_bytes() == before
    assert plan.staging_dir.parent == root
    assert plan.staging_dir not in (download, old_stage)
    assert plan.payload_dir.is_relative_to(plan.staging_dir)
    assert (plan.payload_dir / "Spikeling.exe").read_bytes() == b"new executable"
    assert not (plan.payload_dir / "Data/Recordings/session.csv").exists()
    assert Path("Data/Recordings/session.csv") in map(Path, plan.preserved)
    assert (plan.payload_dir / "Data/Neurons/new.csv").read_bytes() == b"new neuron"
    assert recording.read_bytes() == b"user data"
    assert (install / "Spikeling.exe").read_bytes() == b"old executable"
    assert (old_stage / "recovery.txt").read_text() == "retain me"
    second = installer.stage_update(archive, install)
    assert second.staging_dir != plan.staging_dir
    assert plan.payload_dir.is_dir()


def test_legacy_download_location_still_works(install):
    root = install / installer.STAGING_DIRNAME
    root.mkdir()
    archive = archive_at(root / "legacy.zip")
    plan = installer.stage_update(archive, install)
    assert archive.is_file()
    assert plan.staging_dir.parent == root


@pytest.mark.parametrize("kind", ["invalid", "missing_binary", "traversal", "missing_archive"])
def test_failed_staging_only_removes_its_own_workspace(install, kind):
    download = installer.new_download_directory(install)
    root = download.parent
    previous = root / "stage-previous"
    previous.mkdir()
    sentinel = previous / "journal.json"
    sentinel.write_text("previous state")
    archive = download / "candidate.zip"
    if kind == "invalid":
        archive.write_bytes(b"not a zip")
    elif kind == "missing_binary":
        archive_at(archive, binary=False)
    elif kind == "traversal":
        with zipfile.ZipFile(archive, "w") as bundle:
            bundle.writestr("release/Spikeling.exe", b"new executable")
            bundle.writestr("../../../../escape.txt", b"unsafe")
    before = archive.read_bytes() if archive.exists() else None
    children = set(root.iterdir())
    with pytest.raises(OSError if kind == "missing_archive" else installer.InstallError):
        installer.stage_update(archive, install)
    assert set(root.iterdir()) == children
    assert sentinel.read_text() == "previous state"
    assert (archive.read_bytes() if archive.exists() else None) == before
    assert (install / "Spikeling.exe").read_bytes() == b"old executable"
    assert not (install.parent / "escape.txt").exists()


def test_startup_cleanup_preserves_recovery_state(install):
    download = installer.new_download_directory(install)
    archive = archive_at(download / "candidate.zip")
    plan = installer.stage_update(archive, install)
    sentinel = plan.staging_dir / "transaction.json"
    sentinel.write_text("pending")
    installer.cleanup_staging(install)
    assert archive.is_file() and sentinel.read_text() == "pending"


def test_source_mode_cannot_create_workspace(install, monkeypatch):
    monkeypatch.setattr(installer, "is_frozen", lambda: False)
    with pytest.raises(installer.InstallError):
        installer.new_download_directory(install)
    installer.cleanup_staging(install)
    assert not (install / installer.STAGING_DIRNAME).exists()


def test_redirected_workspace_is_refused(install, tmp_path):
    outside = tmp_path / "outside"
    outside.mkdir()
    sentinel = outside / "keep.txt"
    sentinel.write_text("keep")
    root = install / installer.STAGING_DIRNAME
    try:
        root.symlink_to(outside, target_is_directory=True)
    except OSError:
        pytest.skip("Directory symlinks are unavailable on this host")
    with pytest.raises(installer.InstallError):
        installer.new_download_directory(install)
    assert list(outside.iterdir()) == [sentinel]
    assert sentinel.read_text() == "keep"
