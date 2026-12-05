"""Pure release-policy tests, independent of Qt and live GitHub responses."""
import pytest
from spikeling_gui.updates.releases import (
    architecture, is_newer, matches_archive, parse_version, release_from_payload,
    select_release,
)

TAG = "v3.3.0"
LIMITS = dict(archive_limit=2**31 - 1, manifest_limit=1024**2)


def asset(name, size=42, url="https://github.com/example/releases/download/v3.3.0/file"):
    return dict(name=name, size=size, browser_download_url=url)


def payload(tag=TAG, assets=(), **kwargs):
    return dict(tag_name=tag, assets=list(assets), **kwargs)


def parse(value, system="Windows", machine="AMD64", bits=64):
    return release_from_payload(value, system, machine, bits, **LIMITS)


def select(values, include=False):
    return select_release(values, include, "Windows", "AMD64", 64, **LIMITS)


def test_semver_order():
    tags = ["v1.0.0-alpha", "v1.0.0-alpha.1", "v1.0.0-alpha.beta",
            "v1.0.0-beta", "v1.0.0-beta.2", "v1.0.0-beta.11", "v1.0.0-rc.1", "v1.0.0"]
    assert sorted(reversed(tags), key=parse_version) == tags
    assert parse_version("v1.0.0+build.2") == parse_version("v1.0.0")
    assert parse_version("v1.0.0-rc.1+build.9") == parse_version("v1.0.0-rc.1")
    assert not is_newer("v1.0.0+build.2", "v1.0.0+build.1")
    assert is_newer("v1.0.0", "v1.0.0-rc.9")
    assert parse_version("v1.0.0-A") < parse_version("v1.0.0-a")
    assert parse_version("v1.0.0-alpha-2") > parse_version("v1.0.0-alpha-11")
    assert parse_version("v3.2") == parse_version("v3.2.0")


@pytest.mark.parametrize("tag", [None, 42, "v01.2.3", "v1.02.3", "v1.2.03", "v1.2.3-01",
                                  "v1.2.3-", "v1.2.3+", "v1.2.3-rc..1", "v1.2.3+bad+more",
                                  "v1.2.3-rc_1", "v1.2.3.4", "v" + "9"*129])
def test_invalid_versions(tag):
    assert parse_version(tag) is None
    assert not is_newer(tag, "v1.0.0")


@pytest.mark.parametrize("system,machine,bits,filename,expected", [
    ("Windows", "AMD64", 64, "Windows-x86_64", True),
    ("Windows", "x86_64", 64, "win-x64", True),
    ("Windows", "ARM64", 64, "Windows-arm64", True),
    ("Windows", "ARM64", 64, "Windows-x86_64", False),
    ("Windows", "AMD64", 32, "Windows-x86_64", False),
    ("Darwin", "arm64", 64, "macOS-aarch64", True),
    ("Darwin", "x86_64", 64, "macOS-arm64", False),
    ("Darwin", "arm64", 64, "macOS-universal2", False),
    ("Linux", "aarch64", 64, "Linux-arm64", True),
    ("Linux", "x86_64", 64, "Linux-AMD64", True),
    ("Linux", "riscv64", 64, "Linux-x64", False),
    ("FreeBSD", "x86_64", 64, "Linux-x86_64", False),
    ("Windows", "AMD64", 64, "Darwin-x86_64", False),
    ("Windows", "AMD64", 64, "notWindows-x86_64", False),
    ("Windows", "AMD64", 64, "Windows-x86_64-debug", False),
    ("Windows", "AMD64", 64, "Windows", False),
])
def test_exact_compatibility(system, machine, bits, filename, expected):
    assert matches_archive(f"Spikeling-{TAG}-{filename}.zip", TAG, system, machine, bits) is expected


def test_wrong_product_tag_and_build_metadata():
    for name in ["Other-v3.3.0-Windows-x86_64.zip", "Spikeling-v3.2.0-Windows-x86_64.zip",
                 "Spikeling-v3.3.0-Windows-x86_64.zip.exe", "../Spikeling-v3.3.0-Windows-x86_64.zip"]:
        assert not matches_archive(name, TAG, "Windows", "AMD64", 64)
    assert not matches_archive("Spikeling-v3.3.0+build-Windows-x86_64.zip", "v3.3.0+build",
                               "Windows", "AMD64", 64)


def test_release_selection_and_manifest():
    compatible = asset(f"Spikeling-{TAG}-Windows-x86_64.zip")
    manifest = asset("SHA256SUMS.txt")
    release = parse(payload(assets=[asset(f"Spikeling-{TAG}-macOS-x86_64.zip"),
                                    asset(f"Spikeling-{TAG}-Windows-arm64.zip"), compatible, manifest]))
    assert release.asset.name == compatible["name"]
    assert release.checksums.name == manifest["name"]


def test_ambiguous_assets_refused():
    one = asset(f"Spikeling-{TAG}-Windows-x86_64.zip")
    two = asset(f"Spikeling-{TAG}-Windows-amd64.zip")
    release = parse(payload(assets=[one, two, asset("SHA256SUMS"), asset("SHA256SUMS.txt")]))
    assert release.asset is None and release.checksums is None
    assert parse(payload(assets=[one, one])).asset is None


@pytest.mark.parametrize("size", [None, "42", True, 0, -1, 2**31, 1.5])
def test_invalid_asset_size(size):
    assert parse(payload(assets=[asset(f"Spikeling-{TAG}-Windows-x86_64.zip", size)])).asset is None


@pytest.mark.parametrize("url", [None, "", "http://example.org/a", "https:///a", "https://user:pass@example.org/a",
                                 "https://example.org:99999/a", "https://example.org/a\n"])
def test_invalid_asset_url(url):
    assert parse(payload(assets=[asset(f"Spikeling-{TAG}-Windows-x86_64.zip", url=url)])).asset is None


def test_manifest_limit():
    assert parse(payload(assets=[asset("SHA256SUMS", 1024**2 + 1)])).checksums is None


@pytest.mark.parametrize("value", [None, {}, [None], ["bad"], [dict(tag_name=42)],
                                   [dict(tag_name=TAG, assets={})], [dict(tag_name=TAG, assets=[None])],
                                   [dict(tag_name=TAG, assets=[{}])], [dict(tag_name=TAG, draft="false")],
                                   [dict(tag_name=TAG, prerelease="false")]])
def test_malformed_release_payload(value):
    with pytest.raises(ValueError):
        select(value)


def test_stable_filter_uses_tag_and_flag():
    values = [payload("v3.9.0", draft=True), payload("v3.8.0", prerelease=True),
              payload("v3.7.0-rc.1", prerelease=False), payload("v3.6.0+build.8"), payload("v3.6.0")]
    assert select(values).tag == "v3.6.0"
    assert select(values, True).tag == "v3.8.0"
    assert parse(values[2]).prerelease


def test_newest_incompatible_reported_without_silent_downgrade():
    older = payload("v3.3.0", [asset("Spikeling-v3.3.0-Windows-x86_64.zip")])
    newer = payload("v3.4.0", [asset("Spikeling-v3.4.0-Windows-arm64.zip")])
    result = select([older, newer])
    assert result.tag == "v3.4.0" and result.asset is None
    assert select([]) is None
