"""ZIP preflight and staging policy; no live installation."""
import stat
import warnings
import zipfile
from types import SimpleNamespace

import pytest
from spikeling_gui.updates import installer


@pytest.fixture
def install(tmp_path, monkeypatch):
    monkeypatch.setattr(installer, "is_frozen", lambda: True)
    monkeypatch.setattr(installer, "host_platform_key", lambda: "Windows")
    directory = tmp_path / "installation"
    directory.mkdir()
    (directory / "Spikeling.exe").write_bytes(b"previous")
    return directory


def make_archive(install, members):
    directory = installer.new_download_directory(install)
    archive = directory / "candidate.zip"
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message="Duplicate name:")
        with zipfile.ZipFile(archive, "w") as bundle:
            for name, contents in members:
                bundle.writestr(name, contents)
    return archive


def reject(install, members):
    archive = make_archive(install, members)
    root = archive.parent.parent
    children = set(root.iterdir())
    before = archive.read_bytes()
    with pytest.raises(installer.InstallError):
        installer.stage_update(archive, install)
    assert set(root.iterdir()) == children
    assert archive.read_bytes() == before
    assert (install / "Spikeling.exe").read_bytes() == b"previous"


@pytest.mark.parametrize("name", ["../escape", "/absolute", "C:/drive", "release\\escape",
                                  "release/Data//x", "release/Data/./x", "release/Data/../x",
                                  "release/Data/CON.txt", "release/Data/COM¹.txt",
                                  "release/Data/stream:ads", "release/Data/trailing.",
                                  "release/Data/trailing ", "release/Data/question?",
                                  "release/Data/CON .txt", "release/Data/" + "x"*256,
                                  "release/Data/" + "a/"*33 + "file"])
def test_unsafe_portable_paths(install, name):
    reject(install, [("release/Spikeling.exe", b"new"), (name, b"bad")])


@pytest.mark.parametrize("first,second", [
    ("release/Data/Neurons/a.csv", "release/Data/Neurons/a.csv"),
    ("release/Data/Neurons/A.csv", "release/Data/Neurons/a.csv"),
    ("release/Data/Neurons/café.csv", "release/Data/Neurons/cafe\u0301.csv"),
    ("release/Data/Neurons/a", "release/Data/Neurons/a/file"),
    ("release/Data/Neurons/a/file", "release/Data/Neurons/a"),
    ("release/Data/Neurons/a/file", "release/Data/Neurons/A/other"),
])
def test_colliding_members(install, first, second):
    reject(install, [("release/Spikeling.exe", b"new"), (first, b"one"), (second, b"two")])


@pytest.mark.parametrize("mode", [stat.S_IFLNK, stat.S_IFIFO, stat.S_IFCHR, stat.S_IFBLK])
def test_special_file_rejected(install, mode):
    member = zipfile.ZipInfo("release/Data/Neurons/special")
    member.create_system = 3
    member.external_attr = (mode | 0o755) << 16
    reject(install, [("release/Spikeling.exe", b"new"), (member, b"target")])


@pytest.mark.parametrize("name", ["release/.spikeling_update/transaction.json",
                                  "release/custom.txt", "release/Data/private.txt",
                                  "release/Data/Other/file.txt"])
def test_unmanaged_payload_rejected(install, name):
    reject(install, [("release/Spikeling.exe", b"new"), (name, b"bad")])


@pytest.mark.parametrize("limit", ["members", "bytes", "space"])
def test_resource_limits(install, monkeypatch, limit):
    if limit == "members":
        monkeypatch.setattr(installer, "MAX_ARCHIVE_MEMBERS", 1)
    elif limit == "bytes":
        monkeypatch.setattr(installer, "MAX_EXPANDED_BYTES", 2)
    else:
        monkeypatch.setattr(installer.shutil, "disk_usage", lambda _: SimpleNamespace(free=0))
    reject(install, [("release/Spikeling.exe", b"new"), ("release/Data/Neurons/a.csv", b"data")])


def test_empty_executable_rejected(install):
    reject(install, [("release/Spikeling.exe", b"")])


@pytest.mark.parametrize("prefix", ["", "release/"])
def test_valid_layout_and_sanitised_permissions(install, prefix):
    member = zipfile.ZipInfo(prefix + "Spikeling.exe")
    member.create_system = 3
    member.external_attr = (stat.S_IFREG | 0o7777) << 16
    archive = make_archive(install, [(member, b"new"),
                          (prefix + "Data/Neurons/a.csv", b"data"),
                          (prefix + "Data/Stimuli/", b"")])
    plan = installer.stage_update(archive, install)
    binary = plan.payload_dir / "Spikeling.exe"
    assert binary.read_bytes() == b"new"
    assert (plan.payload_dir / "Data/Neurons/a.csv").read_bytes() == b"data"
    assert (plan.payload_dir / "Data/Stimuli").is_dir()
    assert not binary.stat().st_mode & (stat.S_ISUID | stat.S_ISGID | stat.S_ISVTX)
    assert (install / "Spikeling.exe").read_bytes() == b"previous"


def test_crc_failure_rejects_staging(install):
    archive = make_archive(install, [("release/Spikeling.exe", b"unique-content")])
    archive.write_bytes(archive.read_bytes().replace(b"unique-content", b"broken-content"))
    children = set(archive.parent.parent.iterdir())
    with pytest.raises(installer.InstallError):
        installer.stage_update(archive, install)
    assert set(archive.parent.parent.iterdir()) == children
    assert (install / "Spikeling.exe").read_bytes() == b"previous"
