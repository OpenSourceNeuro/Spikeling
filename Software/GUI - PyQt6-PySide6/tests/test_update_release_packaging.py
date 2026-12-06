"""Portable release contract tests without native builds or GitHub access."""
import hashlib
import io
from pathlib import Path
import struct
import subprocess
import zipfile

import pytest
from tools import package_release as pack
from spikeling_gui.version import __version__


def executable(target, arch="x86_64"):
    raw = bytearray(128)
    if target == "Windows":
        raw[:2] = b"MZ"
        struct.pack_into("<I", raw, 60, 64)
        raw[64:68] = b"PE\0\0"
        struct.pack_into("<H", raw, 68, 0x8664 if arch == "x86_64" else 0xaa64)
        struct.pack_into("<HH", raw, 86, 2, 0x20b)
    elif target == "Linux":
        raw[:6] = b"\x7fELF\x02\x01"
        struct.pack_into("<HH", raw, 16, 3, 62 if arch == "x86_64" else 183)
    else:
        raw[:4] = b"\xcf\xfa\xed\xfe"
        struct.pack_into("<III", raw, 4, 0x01000007 if arch == "x86_64" else 0x0100000c, 0, 2)
    return bytes(raw)


@pytest.mark.parametrize("target", pack.PLATFORMS)
@pytest.mark.parametrize("arch", ["x86_64", "arm64"])
def test_binary_architecture(target, arch):
    assert pack.binary_architecture(io.BytesIO(executable(target, arch)), target) == arch


@pytest.mark.parametrize("target,raw", [("Windows", b"MZ"), ("Linux", executable("Windows")),
                                        ("macOS", b"\xca\xfe\xba\xbe" + bytes(124))])
def test_unsupported_header(target, raw):
    with pytest.raises(ValueError):
        pack.binary_architecture(io.BytesIO(raw), target)


@pytest.mark.parametrize("label", ["../escape", "v3.2.0+build", "a b", "--bad"])
def test_unsafe_label(label):
    with pytest.raises(ValueError):
        pack.check_version(label)


def test_tag_identity():
    pack.check_version(__version__, tagged=True)
    pack.check_version("dev-123")
    with pytest.raises(ValueError, match="embedded version"):
        pack.check_version("v999.0.0", tagged=True)


@pytest.fixture
def gui(tmp_path):
    root = tmp_path / "repository with spaces"
    root.mkdir()
    gui = root / "Software" / "GUI - PyQt6-PySide6"
    data = gui / "Data"
    for rel, contents in {"Neurons/example.csv": b"committed", "Stimuli/pulse.csv": b"pulse",
                          "Tutorials/example/readme.txt": b"lesson", "Recordings/secret.csv": b"private",
                          "Recordings/capture.spikeling.partial/data": b"partial", ".gitignore": b""}.items():
        path = data / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(contents)
    def git(*args):
        subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True)
    git("init", "-q")
    git("add", ".")
    git("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "fixture")
    (data / "Neurons/example.csv").write_bytes(b"dirty")
    (data / "Recordings/local.csv").write_bytes(b"private local")
    return gui


def build(gui, out, target, arch="x86_64", **kwargs):
    binary = gui / ("Spikeling.exe" if target == "Windows" else "Spikeling")
    binary.write_bytes(executable(target, arch))
    return pack.package(binary, target, __version__, out, gui=gui, tagged=True, **kwargs)


@pytest.mark.parametrize("target", pack.PLATFORMS)
def test_package_committed_data_only(gui, tmp_path, target):
    path = build(gui, tmp_path / "out", target)
    assert path.name == f"Spikeling-{__version__}-{target}-x86_64.zip"
    with zipfile.ZipFile(path) as bundle:
        assert bundle.read("Data/Neurons/example.csv") == b"committed"
        assert bundle.read("Data/Tutorials/example/readme.txt") == b"lesson"
        assert [n for n in bundle.namelist() if n.startswith("Data/Recordings/")] == ["Data/Recordings/"]
        assert "Data/.gitignore" not in bundle.namelist()
    assert (gui / "Data/Recordings/secret.csv").read_bytes() == b"private"


def test_host_mismatch(gui, tmp_path):
    with pytest.raises(ValueError, match="build host"):
        build(gui, tmp_path / "out", "Windows", host="arm64")


def build_recovery(gui, out, arch="x86_64", **kwargs):
    binary = gui / "Spikeling-Recovery.exe"
    binary.write_bytes(executable("Windows", arch))
    return pack.package_recovery(binary, __version__, out, tagged=True, **kwargs)


def test_complete_manifest(gui, tmp_path):
    out = tmp_path / "out"
    archives = [build(gui, out, target, "arm64" if target == "macOS" else "x86_64") for target in pack.PLATFORMS]
    archives.append(build_recovery(gui, out))
    manifest = pack.manifest(out, __version__, tagged=True)
    assert manifest.read_bytes() == "".join(
        f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.name}\n"
        for path in sorted(archives, key=lambda path: path.name)
    ).encode("ascii")


def test_manifest_order_ignores_path_comparison(gui, tmp_path, monkeypatch):
    out = tmp_path / "out"
    archives = [build(gui, out, target) for target in pack.PLATFORMS]
    archives.append(build_recovery(gui, out))

    class CaseInsensitivePath(type(out)):
        def __lt__(self, other):
            return str(self).casefold() < str(other).casefold()

    # Exercise Windows-style path comparison even on a POSIX test runner.
    paths = list(CaseInsensitivePath(out).iterdir())
    assert all(isinstance(path, CaseInsensitivePath) for path in paths)
    assert [path.name for path in sorted(paths)] != sorted(path.name for path in paths)
    monkeypatch.setattr(pack, "Path", CaseInsensitivePath)
    expected = "".join(
        f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.name}\n"
        for path in sorted(archives, key=lambda path: path.name)
    ).encode("ascii")
    assert pack.manifest(out, __version__, tagged=True).read_bytes() == expected


def test_incomplete_manifest(gui, tmp_path):
    out = tmp_path / "out"
    build(gui, out, "Windows")
    with pytest.raises(ValueError):
        pack.manifest(out, __version__)
    assert not (out / "SHA256SUMS.txt").exists()


def test_duplicate_platform(gui, tmp_path):
    out = tmp_path / "out"
    build(gui, out, "Windows")
    build(gui, out, "Windows", "arm64")
    build(gui, out, "Linux")
    build_recovery(gui, out)
    with pytest.raises(ValueError, match="duplicate"):
        pack.manifest(out, __version__)


def test_wrong_architecture_label(gui, tmp_path):
    path = build(gui, tmp_path / "out", "Windows")
    wrong = path.with_name(path.name.replace("x86_64", "arm64"))
    path.rename(wrong)
    with pytest.raises(ValueError, match="architecture"):
        pack.validate_archive(wrong, __version__, "Windows")


def test_recordings_injected_into_zip(gui, tmp_path):
    path = build(gui, tmp_path / "out", "Windows")
    with zipfile.ZipFile(path, "a") as bundle:
        bundle.writestr(pack._zip_info("Data/Recordings/injected.csv"), b"not allowed")
    with pytest.raises(ValueError, match="Unexpected archive member"):
        pack.validate_archive(path, __version__, "Windows")


def test_case_collision_in_zip(gui, tmp_path):
    path = build(gui, tmp_path / "out", "Windows")
    with zipfile.ZipFile(path, "a") as bundle:
        bundle.writestr(pack._zip_info("Data/Neurons/EXAMPLE.csv"), b"collision")
    with pytest.raises(ValueError, match="Conflicting archive path"):
        pack.validate_archive(path, __version__, "Windows")


@pytest.mark.parametrize("arch", ["x86_64", "arm64"])
def test_recovery_asset_copy(gui, tmp_path, arch):
    out = tmp_path / "out"
    result = build_recovery(gui, out, arch, host=arch)
    assert result.name == f"Spikeling-Recovery-{__version__}-Windows-{arch}.exe"
    assert result.read_bytes() == (gui / "Spikeling-Recovery.exe").read_bytes()
    assert pack.validate_recovery(result, __version__) == arch


def test_recovery_host_mismatch(gui, tmp_path):
    with pytest.raises(ValueError, match="build host"):
        build_recovery(gui, tmp_path / "out", host="arm64")
    assert not (tmp_path / "out").exists()


def test_recovery_existing_asset_preserved(gui, tmp_path):
    out = tmp_path / "out"
    asset = build_recovery(gui, out)
    previous = asset.read_bytes()
    with pytest.raises(FileExistsError):
        build_recovery(gui, out)
    assert asset.read_bytes() == previous


@pytest.mark.parametrize("name,contents", [("Spikeling.exe", executable("Windows")),
                                          ("Spikeling-Recovery.exe", b"MZ"),
                                          ("Spikeling-Recovery.exe", executable("Linux"))])
def test_invalid_recovery_source(tmp_path, name, contents):
    binary = tmp_path / name
    binary.write_bytes(contents)
    with pytest.raises(ValueError):
        pack.package_recovery(binary, __version__, tmp_path / "out")
    assert not (tmp_path / "out").exists()


def test_recovery_copy_failure(gui, tmp_path, monkeypatch):
    out = tmp_path / "out"
    def interrupted(source, dest, length):
        dest.write(b"partial")
        raise OSError("copy interrupted")
    monkeypatch.setattr(pack.shutil, "copyfileobj", interrupted)
    with pytest.raises(OSError, match="interrupted"):
        build_recovery(gui, out)
    assert not list(out.iterdir())
    assert (gui / "Spikeling-Recovery.exe").read_bytes() == executable("Windows")


def complete_archives(gui, out, windows_arch="x86_64"):
    return [build(gui, out, target, windows_arch if target == "Windows" else "x86_64")
            for target in pack.PLATFORMS]


def test_manifest_requires_recovery(gui, tmp_path):
    out = tmp_path / "out"
    complete_archives(gui, out)
    with pytest.raises(ValueError, match="recovery"):
        pack.manifest(out, __version__)
    assert not (out / "SHA256SUMS.txt").exists()


def test_manifest_recovery_architecture_mismatch(gui, tmp_path):
    out = tmp_path / "out"
    complete_archives(gui, out)
    build_recovery(gui, out, "arm64")
    with pytest.raises(ValueError, match="does not match Windows application"):
        pack.manifest(out, __version__)
    assert not (out / "SHA256SUMS.txt").exists()


@pytest.mark.parametrize("replacement", ["arm64", "wrong-version"])
def test_manifest_recovery_filename_mismatch(gui, tmp_path, replacement):
    out = tmp_path / "out"
    complete_archives(gui, out)
    asset = build_recovery(gui, out)
    name = asset.name.replace("x86_64", "arm64") if replacement == "arm64" else asset.name.replace(__version__, "wrong-version")
    asset.rename(asset.with_name(name))
    with pytest.raises(ValueError):
        pack.manifest(out, __version__)
    assert not (out / "SHA256SUMS.txt").exists()


def test_manifest_duplicate_recovery(gui, tmp_path):
    out = tmp_path / "out"
    build(gui, out, "Windows")
    build(gui, out, "Linux")
    build_recovery(gui, out)
    build_recovery(gui, out, "arm64")
    with pytest.raises(ValueError, match="Duplicate recovery"):
        pack.manifest(out, __version__)


def test_manifest_recovery_arm64_matches(gui, tmp_path):
    out = tmp_path / "out"
    complete_archives(gui, out, "arm64")
    build_recovery(gui, out, "arm64")
    assert len(pack.manifest(out, __version__).read_text().splitlines()) == 4


def test_recovery_not_allowed_inside_application_archive(gui, tmp_path):
    path = build(gui, tmp_path / "out", "Windows")
    with zipfile.ZipFile(path, "a") as bundle:
        bundle.writestr(pack._zip_info("Spikeling-Recovery.exe", executable=True), executable("Windows"))
    with pytest.raises(ValueError, match="Unexpected archive member"):
        pack.validate_archive(path, __version__, "Windows")


def test_release_selection_ignores_recovery_asset(gui, tmp_path):
    from spikeling_gui.updates.releases import release_from_payload
    out = tmp_path / "out"
    archives = complete_archives(gui, out)
    recovery = build_recovery(gui, out)
    manifest = pack.manifest(out, __version__)
    assets = [dict(name=p.name, size=p.stat().st_size,
                   browser_download_url="https://example.invalid/" + p.name)
              for p in [*archives, recovery, manifest]]
    release = release_from_payload(dict(tag_name=__version__, assets=assets),
                                   "Windows", "AMD64", 64,
                                   archive_limit=pack.MAX_ZIP, manifest_limit=1024**2)
    assert release.asset.name == archives[0].name
    assert release.checksums.name == manifest.name
