"""Build portable release ZIPs from committed data and assemble their manifest.

No Qt or PyInstaller dependency: the executable header, not the runner label,
provides the architecture. This tool never publishes or changes source files.
"""
from __future__ import annotations

import argparse
import hashlib
import platform
import re
import shutil
import stat
import struct
import subprocess
import sys
import tarfile
import tempfile
import unicodedata
import zipfile
from pathlib import Path

GUI = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GUI))
from spikeling_gui.updates.releases import architecture, matches_archive, parse_version
from spikeling_gui.version import __version__

PLATFORMS = {"Windows": "Windows", "Linux": "Linux", "macOS": "Darwin"}
ROOTS = {"Neurons", "Stimuli", "Tutorials", "Recordings"}
MAX_ZIP = 2**31 - 1


def check_version(label, *, tagged=False):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}", label):
        raise ValueError("Invalid portable release label")
    if tagged and (parse_version(label) is None or label != __version__):
        raise ValueError(f"Tag {label!r} must match embedded version {__version__!r}")


def binary_architecture(stream, target):
    """Recognise supported 64-bit executable headers; not a signature check."""
    header = stream.read(64)
    if len(header) < 64:
        raise ValueError("Truncated executable header")
    if target == "Windows" and header[:2] == b"MZ":
        offset = struct.unpack_from("<I", header, 60)[0]
        if not 64 <= offset <= 16 * 1024**2:
            raise ValueError("Invalid PE header offset")
        stream.seek(offset)
        pe = stream.read(26)
        if len(pe) == 26 and pe[:4] == b"PE\0\0":
            machine = struct.unpack_from("<H", pe, 4)[0]
            flags = struct.unpack_from("<H", pe, 22)[0]
            if (struct.unpack_from("<H", pe, 24)[0] == 0x20b
                    and flags & 2 and not flags & 0x2000):
                result = {0x8664: "x86_64", 0xaa64: "arm64"}.get(machine)
                if result:
                    return result
    elif target == "Linux" and header[:6] == b"\x7fELF\x02\x01":
        kind, machine = struct.unpack_from("<HH", header, 16)
        if kind in (2, 3):
            result = {62: "x86_64", 183: "arm64"}.get(machine)
            if result:
                return result
    elif target == "macOS" and header[:4] == b"\xcf\xfa\xed\xfe":
        cpu, _, kind = struct.unpack_from("<III", header, 4)
        if kind == 2:
            result = {0x01000007: "x86_64", 0x0100000c: "arm64"}.get(cpu)
            if result:
                return result
    raise ValueError(f"Unsupported {target} executable header or architecture")


def _portable(parts):
    reserved = {"CON", "PRN", "AUX", "NUL", "CONIN$", "CONOUT$"} | {
        f"{prefix}{n}" for prefix in ("COM", "LPT") for n in "123456789¹²³"}
    if (len(parts) > 32 or len("/".join(parts)) > 1024 or any(
            p in ("", ".", "..") or len(p.encode("utf-8")) > 255
            or p.endswith((".", " ")) or any(c in '\\<>:"|?*' or ord(c) < 32 or ord(c) == 127 for c in p)
            or p.split(".", 1)[0].rstrip(" .").upper() in reserved for p in parts)):
        raise ValueError(f"Non-portable archive path: {parts!r}")


def _zip_info(name, directory=False, executable=False):
    info = zipfile.ZipInfo(name + ("/" if directory else ""))
    info.create_system = 3
    mode = (stat.S_IFDIR | 0o755) if directory else (stat.S_IFREG | (0o755 if executable else 0o644))
    info.external_attr = (mode << 16) | (0x10 if directory else 0)
    info.compress_type = zipfile.ZIP_DEFLATED
    return info


def _copy(bundle, name, source, executable=False):
    with bundle.open(_zip_info(name, executable=executable), "w", force_zip64=True) as output:
        shutil.copyfileobj(source, output, length=1024**2)


def package(binary, target, label, output, *, gui=GUI, tagged=False, host=None):
    check_version(label, tagged=tagged)
    if target not in PLATFORMS:
        raise ValueError("Unsupported platform")
    binary = Path(binary)
    output = Path(output).resolve()
    expected = "Spikeling.exe" if target == "Windows" else "Spikeling"
    if binary.name != expected or not binary.is_file() or binary.is_symlink():
        raise ValueError("Unexpected executable path")
    with binary.open("rb") as stream:
        arch = binary_architecture(stream, target)
    if host is not None and arch != host:
        raise ValueError(f"Executable architecture {arch} does not match build host {host}")
    output.mkdir(parents=True, exist_ok=True)
    final = output / f"Spikeling-{label}-{target}-{arch}.zip"
    if final.exists():
        raise FileExistsError(final)
    # The source of distributed data is HEAD, never the dirty working tree.
    repo = subprocess.check_output(["git", "-C", str(gui), "rev-parse", "--show-toplevel"], text=True).strip()
    prefix = Path(gui).resolve().relative_to(Path(repo).resolve()).as_posix()
    tree = "HEAD:" + (prefix + "/" if prefix != "." else "") + "Data"
    with tempfile.TemporaryDirectory(dir=output) as temp:
        archive = Path(temp) / "data.tar"
        subprocess.run(["git", "-C", repo, "archive", "--format=tar", "--output=" + str(archive), tree], check=True)
        candidate = Path(temp) / final.name
        with zipfile.ZipFile(candidate, "w", compression=zipfile.ZIP_DEFLATED) as bundle:
            with binary.open("rb") as source:
                _copy(bundle, expected, source, executable=True)
            for name in ["Data", *(f"Data/{root}" for root in sorted(ROOTS))]:
                bundle.writestr(_zip_info(name, directory=True), b"")
            with tarfile.open(archive, "r:") as data:
                for member in data:
                    parts = member.name.rstrip("/").split("/")
                    # Even tracked recordings are user-owned, never distributed here.
                    if parts[0].casefold() == "recordings" or parts[-1] == ".gitignore":
                        continue
                    if parts[0] not in ROOTS:
                        raise ValueError(f"Unexpected distributed data: {member.name}")
                    _portable(["Data", *parts])
                    if len(parts) == 1:
                        if not member.isdir():
                            raise ValueError(f"Managed root is not a directory: {member.name}")
                        continue
                    name = "Data/" + "/".join(parts)
                    if member.isdir():
                        bundle.writestr(_zip_info(name, directory=True), b"")
                    elif member.isfile():
                        with data.extractfile(member) as source:
                            _copy(bundle, name, source)
                    else:
                        raise ValueError(f"Unsupported distributed data member: {member.name}")
        validate_archive(candidate, label, target)
        candidate.replace(final)
    return final


def validate_archive(path, label, target):
    path = Path(path)
    if not 0 < path.stat().st_size <= MAX_ZIP:
        raise ValueError("Release ZIP exceeds updater download limit")
    with zipfile.ZipFile(path) as bundle:
        binary = "Spikeling.exe" if target == "Windows" else "Spikeling"
        members = bundle.infolist()
        if not 0 < len(members) <= 50_000 or sum(m.file_size for m in members) > 2 * 1024**3:
            raise ValueError("Release ZIP exceeds updater expansion limits")
        seen = {}
        explicit = set()
        for member in members:
            parts = member.filename.rstrip("/").split("/")
            _portable(parts)
            if parts != [binary] and (parts[0] != "Data" or
                    (len(parts) > 1 and parts[1] not in ROOTS) or
                    (len(parts) > 2 and parts[1] == "Recordings") or
                    (len(parts) <= 2 and not member.is_dir())):
                raise ValueError(f"Unexpected archive member: {member.filename}")
            if parts == [binary] and (member.is_dir() or not (member.external_attr >> 16) & 0o111):
                raise ValueError("Executable member is not executable")
            mode = stat.S_IFMT(member.external_attr >> 16)
            if (member.orig_filename != member.filename or member.filename.endswith("//") or member.flag_bits & 1
                    or member.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)
                    or mode != (stat.S_IFDIR if member.is_dir() else stat.S_IFREG)
                    or (member.is_dir() and member.file_size)):
                raise ValueError(f"Unsupported ZIP member: {member.filename}")
            for depth in range(1, len(parts) + 1):
                prefix = tuple(parts[:depth])
                key = tuple(unicodedata.normalize("NFC", p).casefold() for p in prefix)
                item = (prefix, depth < len(parts) or member.is_dir())
                if key in seen and seen[key] != item:
                    raise ValueError(f"Conflicting archive path: {member.filename}")
                seen[key] = item
            if key in explicit:
                raise ValueError(f"Duplicate archive member: {member.filename}")
            explicit.add(key)
        required = {binary, "Data/", *(f"Data/{root}/" for root in ROOTS)}
        if not required <= set(bundle.namelist()):
            raise ValueError("Missing required release members")
        with bundle.open(binary) as stream:
            arch = binary_architecture(stream, target)
        if path.name != f"Spikeling-{label}-{target}-{arch}.zip":
            raise ValueError("Archive filename does not match binary architecture")
        if parse_version(label) is not None and not matches_archive(path.name, label, PLATFORMS[target], arch, 64):
            raise ValueError("Archive filename is not compatible with updater")
        bad = bundle.testzip()
        if bad:
            raise ValueError(f"Corrupt archive member: {bad}")
    return arch


def validate_recovery(path, label):
    """The independent Windows executable is never part of an update ZIP."""
    path = Path(path)
    if path.is_symlink() or not path.is_file() or not 0 < path.stat().st_size <= MAX_ZIP:
        raise ValueError("Invalid recovery executable")
    with path.open("rb") as stream:
        arch = binary_architecture(stream, "Windows")
    if path.name != f"Spikeling-Recovery-{label}-Windows-{arch}.exe":
        raise ValueError("Recovery filename does not match version or binary architecture")
    return arch


def package_recovery(binary, label, output, *, tagged=False, host=None):
    check_version(label, tagged=tagged)
    binary = Path(binary)
    if (binary.name != "Spikeling-Recovery.exe" or binary.is_symlink()
            or not binary.is_file() or not 0 < binary.stat().st_size <= MAX_ZIP):
        raise ValueError("Unexpected recovery executable path or size")
    with binary.open("rb") as stream:
        arch = binary_architecture(stream, "Windows")
    if host is not None and arch != host:
        raise ValueError("Recovery executable architecture does not match build host")
    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=True)
    final = output / f"Spikeling-Recovery-{label}-Windows-{arch}.exe"
    # Exclusive creation protects existing release assets. Remove only our own
    # incomplete output if copying or validation fails.
    with binary.open("rb") as source, final.open("xb") as destination:
        try:
            shutil.copyfileobj(source, destination, length=1024**2)
            destination.flush()
            validate_recovery(final, label)
        except BaseException:
            destination.close()
            final.unlink()
            raise
    return final


def manifest(directory, label, *, tagged=False):
    check_version(label, tagged=tagged)
    directory = Path(directory)
    # Sort filename strings, not platform-dependent Path objects.
    files = sorted(directory.iterdir(), key=lambda path: path.name)
    if len(files) != len(PLATFORMS) + 1 or any(not p.is_file() or p.is_symlink() for p in files):
        raise ValueError("Expected exactly one archive per platform and one Windows recovery executable")
    targets = {}
    recovery_arch = None
    lines = []
    for path in files:
        if path.name.startswith(f"Spikeling-Recovery-{label}-Windows-"):
            if recovery_arch is not None:
                raise ValueError("Duplicate recovery executable")
            recovery_arch = validate_recovery(path, label)
        else:
            target = next((name for name in PLATFORMS if path.name.startswith(f"Spikeling-{label}-{name}-")), None)
            if target is None or target in targets:
                raise ValueError(f"Unexpected or duplicate platform asset: {path.name}")
            targets[target] = validate_archive(path, label, target)
        with path.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        lines.append(f"{digest}  {path.name}\n")
    if set(targets) != set(PLATFORMS) or recovery_arch is None:
        raise ValueError("Missing platform archive or recovery executable")
    if recovery_arch != targets["Windows"]:
        raise ValueError("Recovery architecture does not match Windows application")
    result = directory / "SHA256SUMS.txt"
    with result.open("x", encoding="ascii", newline="\n") as stream:
        stream.writelines(lines)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="command", required=True)
    for name in ("check", "package", "package-recovery", "manifest"):
        sub = subs.add_parser(name)
        sub.add_argument("--version", required=True)
        sub.add_argument("--tagged", action="store_true")
        if name == "package":
            sub.add_argument("--platform", required=True, choices=PLATFORMS)
            sub.add_argument("--binary", type=Path, required=True)
            sub.add_argument("--output", type=Path, required=True)
        elif name == "package-recovery":
            sub.add_argument("--binary", type=Path, required=True)
            sub.add_argument("--output", type=Path, required=True)
        elif name == "manifest":
            sub.add_argument("--directory", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "check":
        check_version(args.version, tagged=args.tagged)
    elif args.command == "package":
        if platform.system() != PLATFORMS[args.platform]:
            raise ValueError("Build platform mismatch")
        host = architecture(platform.machine(), struct.calcsize("P") * 8)
        if host is None:
            raise ValueError("Unsupported build host")
        print(package(args.binary, args.platform, args.version, args.output, tagged=args.tagged, host=host))
    elif args.command == "package-recovery":
        if platform.system() != "Windows":
            raise ValueError("Recovery build platform mismatch")
        host = architecture(platform.machine(), struct.calcsize("P") * 8)
        if host is None:
            raise ValueError("Unsupported build host")
        print(package_recovery(args.binary, args.version, args.output, tagged=args.tagged, host=host))
    else:
        print(manifest(args.directory, args.version, tagged=args.tagged))


if __name__ == "__main__":
    main()
