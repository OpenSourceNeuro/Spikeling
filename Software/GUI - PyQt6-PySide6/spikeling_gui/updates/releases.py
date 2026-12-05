"""Pure release metadata validation and compatibility policy.

An architecture-free legacy asset is visible on the release page but is not
selected for installation. Filename declarations are not binary inspection.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from urllib.parse import urlsplit

from spikeling_gui.version import __version__

_VERSION = re.compile(
    r"[vV]?(0|[1-9][0-9]*)(?:\.(0|[1-9][0-9]*))?(?:\.(0|[1-9][0-9]*))?"
    r"(?:-([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?"
    r"(?:\+([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?"
)


def parse_version(tag: str):
    """SemVer precedence, retaining legacy one/two-component numeric tags."""
    if not isinstance(tag, str) or len(tag) > 128:
        return None
    match = _VERSION.fullmatch(tag.strip())
    if match is None:
        return None
    major, minor, patch, pre, _build = match.groups()
    numbers = (int(major), int(minor or 0), int(patch or 0))
    if pre is None:
        return numbers + ((1,),)
    parts = []
    for value in pre.split("."):
        if value.isascii() and value.isdigit():
            if len(value) > 1 and value.startswith("0"):
                return None
            parts.append((0, int(value)))
        else:
            parts.append((1, value))
    return numbers + ((0, *parts),)


def is_newer(candidate: str, current: str) -> bool:
    candidate_key = parse_version(candidate)
    current_key = parse_version(current)
    return candidate_key is not None and (current_key is None or candidate_key > current_key)


_PLATFORMS = {
    "Windows": {"windows", "win"},
    "Darwin": {"macos", "darwin", "osx", "mac"},
    "Linux": {"linux"},
}
_ARCHITECTURES = {
    "x86_64": "x86_64", "amd64": "x86_64", "x64": "x86_64",
    "aarch64": "arm64", "arm64": "arm64",
}


def architecture(machine: str, bits: int) -> str | None:
    """Only explicitly supported 64-bit architectures are eligible."""
    return _ARCHITECTURES.get(machine.lower()) if bits == 64 else None


def matches_archive(name: str, tag: str, system: str, machine: str, bits: int) -> bool:
    """Match the complete product/tag/platform/architecture filename contract."""
    # Build metadata is valid in a tag, but '+' is not part of the current
    # portable archive/manifest basename grammar. Such releases remain manual.
    if parse_version(tag) is None or not re.fullmatch(r"[A-Za-z0-9._-]+", tag):
        return False
    target = architecture(machine, bits)
    if target is None or system not in _PLATFORMS:
        return False
    prefix = f"Spikeling-{tag}-"
    if not name.startswith(prefix) or not name.endswith(".zip"):
        return False
    suffix = name[len(prefix):-4].lower()
    for os_name in _PLATFORMS[system]:
        for alias, canonical in _ARCHITECTURES.items():
            if canonical == target and suffix == f"{os_name}-{alias}":
                return True
    return False


@dataclass(frozen=True)
class ReleaseAsset:
    name: str
    url: str
    size: int


@dataclass(frozen=True)
class ReleaseInfo:
    tag: str
    title: str
    notes: str
    url: str
    published_at: str
    prerelease: bool
    asset: ReleaseAsset | None
    checksums: ReleaseAsset | None

    @property
    def is_newer_than_running(self) -> bool:
        return is_newer(self.tag, __version__)


def _asset(entry: dict, max_bytes: int) -> ReleaseAsset | None:
    name, url, size = (entry.get(k) for k in ("name", "browser_download_url", "size"))
    if not isinstance(name, str) or not isinstance(url, str):
        return None
    if type(size) is not int or not 0 < size <= max_bytes:
        return None
    try:
        parsed = urlsplit(url)
        if (parsed.scheme != "https" or not parsed.hostname
                or parsed.username is not None or parsed.password is not None
                or any(c.isspace() or ord(c) < 32 for c in url)):
            return None
        _ = parsed.port  # reject malformed/out-of-range ports
    except ValueError:
        return None
    return ReleaseAsset(name, url, size)


def _unique_asset(entries, predicate, max_bytes):
    candidates = [entry for entry in entries if predicate(entry["name"])]
    # Never choose arbitrarily between two declarations for the same target.
    return _asset(candidates[0], max_bytes) if len(candidates) == 1 else None


def _text(payload, key, default=""):
    value = payload.get(key)
    if value is None:
        return default
    if not isinstance(value, str):
        raise ValueError(f"Invalid release field: {key}")
    return value or default


def _flag(payload, key):
    value = payload.get(key, False)
    if type(value) is not bool:
        raise ValueError(f"Invalid release flag: {key}")
    return value


def release_from_payload(payload, system, machine, bits, *, archive_limit, manifest_limit):
    if not isinstance(payload, dict):
        raise ValueError("Invalid release object")
    tag = _text(payload, "tag_name")
    assets = payload.get("assets", [])
    if not isinstance(assets, list) or any(
        not isinstance(entry, dict) or not isinstance(entry.get("name"), str)
        for entry in assets
    ):
        raise ValueError("Invalid release asset list")
    key = parse_version(tag)
    prerelease = _flag(payload, "prerelease") or (key is not None and key[-1][0] == 0)
    return ReleaseInfo(
        tag=tag, title=_text(payload, "name", tag), notes=_text(payload, "body"),
        url=_text(payload, "html_url"), published_at=_text(payload, "published_at"),
        prerelease=prerelease,
        asset=_unique_asset(assets, lambda name: matches_archive(name, tag, system, machine, bits),
                            archive_limit),
        checksums=_unique_asset(assets, lambda name: name in {"SHA256SUMS", "SHA256SUMS.txt"},
                                manifest_limit),
    )


def select_release(payload, include_prereleases, system, machine, bits, *, archive_limit, manifest_limit):
    if not isinstance(payload, list):
        raise ValueError("Invalid release list")
    releases = []
    for entry in payload:
        if not isinstance(entry, dict):
            raise ValueError("Invalid release object")
        if _flag(entry, "draft"):
            continue
        release = release_from_payload(entry, system, machine, bits,
                                       archive_limit=archive_limit, manifest_limit=manifest_limit)
        if parse_version(release.tag) is not None and (include_prereleases or not release.prerelease):
            releases.append(release)
    # Report the newest release even when its compatible asset is absent;
    # do not silently substitute an older release. Prefer a plain tag at
    # equal SemVer precedence, rather than claiming metadata is an upgrade.
    return max(releases, key=lambda r: (parse_version(r.tag), "+" not in r.tag), default=None)
