# SPDX-License-Identifier: GPL-3.0-or-later
"""Restrict a production Spikeling documentation build to its audited English search assets.

No source files are modified. A nonmatching theme, language configuration,
unexpected file, or direct link aborts the build before any planned unlink.
A normal local mkdocs serve preview is deliberately left unchanged.
"""
import hashlib
import json
import logging
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

# Exact Material 9.7.7 output identities from the S03.5 staged build.
EXPECTED = {
    "assets/javascripts/lunr/min/lunr.ar.min.js": "89a1dcb094a8491d968c151ab254a03195c87ff2adaa2408c769928284847125",
    "assets/javascripts/lunr/min/lunr.da.min.js": "2a12734048eae74e0a05e5c108fdf24c2b71dfcd8da712336ca9e3d27ab92956",
    "assets/javascripts/lunr/min/lunr.de.min.js": "bcaa7c5c19bc730c05bb91e22ae0e386e1ac4a0580c42b7d94f9b8757aadadab",
    "assets/javascripts/lunr/min/lunr.du.min.js": "452da04fe449b9c65c61384fec582dc63824bd4e559fae2c3926a7790b68e976",
    "assets/javascripts/lunr/min/lunr.el.min.js": "a6fd5cbbb21d127407bc31c6c4298bf92ec7e1496a1ea83d5e4add14325a0c21",
    "assets/javascripts/lunr/min/lunr.es.min.js": "dec4ec90bd6f478ca3e65636a8e3fedf512b23d01a51a01d7e7822f67ebbaaf8",
    "assets/javascripts/lunr/min/lunr.fi.min.js": "681541fcf5b1987ad8b00766e9c06389ecf99c3d7ae817fa891f923f691b8668",
    "assets/javascripts/lunr/min/lunr.fr.min.js": "4dd56aa2551e770ad26ef4b85092cd31447671e0e84b39514278547f54177377",
    "assets/javascripts/lunr/min/lunr.he.min.js": "3f7d5c28ada94d78c9bc8041e271c355800ba36dbab98ad95d57b6bc25993621",
    "assets/javascripts/lunr/min/lunr.hi.min.js": "631fff52e3623f2dfba35af076c6b8b5a450eeffe30a5cfac7458dab77cbe0a6",
    "assets/javascripts/lunr/min/lunr.hu.min.js": "876c969bbf4a2b84738f4e0a14922ee331cb7c2193a621f65db7f836fdd33a38",
    "assets/javascripts/lunr/min/lunr.hy.min.js": "0efbcb902bdb7ec0dddffa5e2ba347b74c49ffc5f43fd73ffed83528eba12e95",
    "assets/javascripts/lunr/min/lunr.it.min.js": "00a5073df2e922e5fded1c5a4d4011aec02472ab9d9182a7c6508d60b625c453",
    "assets/javascripts/lunr/min/lunr.ja.min.js": "c4fded308f633681a6ed53b6c10d8ca5916fdfd50f6b82ec914d725be0cb8bd6",
    "assets/javascripts/lunr/min/lunr.jp.min.js": "04114edc36dc114edce5afbb3c7f795f45c77d8673c1edcdca5675ddab5d5199",
    "assets/javascripts/lunr/min/lunr.kn.min.js": "a064d0d7438334957a442b626140fb72f4ede8ebe17eb5c4e25682d87c88bbf8",
    "assets/javascripts/lunr/min/lunr.ko.min.js": "73d1bdb1de4aef6c5920f516924c5ab1c440db50a6f5c6126bd0fb7cf5d37664",
    "assets/javascripts/lunr/min/lunr.multi.min.js": "9761f475ae79f36420ff714df9950efb264effcf9230efd55b511a0de899e979",
    "assets/javascripts/lunr/min/lunr.nl.min.js": "399ef26d61ed2d5806f58ea723dfaca09f4a7c9b51e315bdd17482c8e3013a3e",
    "assets/javascripts/lunr/min/lunr.no.min.js": "57f9db9290f9ed36080755f53ee342a04f55a5954e4add915d1c301a37464573",
    "assets/javascripts/lunr/min/lunr.pt.min.js": "3a25d2abaa23063cf13fc56c19ae4cc5050cb6215115e9d08f4a6f4b78780067",
    "assets/javascripts/lunr/min/lunr.ro.min.js": "cfa26a8ea4293d81e8547ba2321d703a0fe9881f0721fca5f33a3f80bf156ee9",
    "assets/javascripts/lunr/min/lunr.ru.min.js": "50ef3c0fab4a3f2d260e8973c63363aa0dcf02b559ea9d11d5f02b6197585c17",
    "assets/javascripts/lunr/min/lunr.sa.min.js": "41c558a4355c3eae8f0a27ae870712738f14b0bd88038042ac8ab8b411e5817f",
    "assets/javascripts/lunr/min/lunr.stemmer.support.min.js": "2e7213605846a18014ec750910cb18a8a4c60bb23200103b3fad9ef27b10c705",
    "assets/javascripts/lunr/min/lunr.sv.min.js": "942b165bcc8218e3246fc4735af9b1c2f66514366d0000be051bf1bb896d413e",
    "assets/javascripts/lunr/min/lunr.ta.min.js": "17a32dc49c27c9d27945625a7e8d066d42f64ea1ce5a5b34de427723fbf9ae2a",
    "assets/javascripts/lunr/min/lunr.te.min.js": "079c8fcf028aeef388e98ec8607c8ea50ba9660c46797c8a119d05f8f8205838",
    "assets/javascripts/lunr/min/lunr.th.min.js": "348461266843e316b26820004a96d3fd87a1579829d244ce510c17293eef0439",
    "assets/javascripts/lunr/min/lunr.tr.min.js": "e8bf57b1033b8bd92ea04a94c533015aa1a7f0a8d6830194b974e94e1e4aca3c",
    "assets/javascripts/lunr/min/lunr.vi.min.js": "2e39c3fd7305f6e66fc0424796a7696cb8e36dc0f5c3a83ea1bc44dfe3fecb56",
    "assets/javascripts/lunr/min/lunr.zh.min.js": "d8c5b72c36ec9c3197602546e9ba5b57ada3f725d564a551bf16eabafb548e88",
    "assets/javascripts/lunr/tinyseg.js": "1b044c239610ef65fceff6039567442bb1692d413f5ee8686fee81b1a3067761",
    "assets/javascripts/lunr/wordcut.js": "3d38fde68af348915288e45eeb338af8256c8611fa2cfef307e6ab95808b3567"
}
WORKER = {
    "assets/javascripts/workers/search.2c215733.min.js": "cfb35333fafd6d2eb148eba21452849fb7fbde32fdfbf986836573f963106188",
    "assets/javascripts/workers/search.2c215733.min.js.map": "780dccece24891aa19da6285715e2c7d0cd884237a87a3a9be6684823584921f"
}
LANG_ROOT = "assets/javascripts/lunr/"
_ORIGIN = "https://spikeling-build.invalid/"
_command = None
_dirty = False

def _sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def _path(root, rel):
    # Reject symlinks at every in-tree path segment before any file operation.
    target = root.joinpath(*rel.split("/"))
    p = target
    while p != root:
        if p.is_symlink():
            raise RuntimeError(f"S03.7: symlink not permitted at {rel}")
        p = p.parent
    if not target.resolve().is_relative_to(root):
        raise RuntimeError(f"S03.7: path escapes generated site: {rel}")
    return target

class _Links(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.refs = []
    def handle_starttag(self, tag, attrs):
        self.refs.extend(v for k, v in attrs if k in ("href", "src") and v)
    handle_startendtag = handle_starttag

def _local_link(rel, value):
    u = urlsplit(urljoin(_ORIGIN + rel, value))
    if u.scheme not in ("http", "https"):
        return None
    if u.netloc == "opensourceneuro.github.io":
        if not u.path.startswith("/Spikeling/"):
            return None
    elif u.netloc != "spikeling-build.invalid":
        return None
    target = unquote(u.path).lstrip("/")
    if target.startswith("Spikeling/"):
        target = target[len("Spikeling/"):]
    return target

def inspect_site(site_dir):
    """Read-only preflight. Returns exact files to exclude; raises on drift."""
    original = Path(site_dir)
    if original.is_symlink():
        raise RuntimeError("S03.7: generated site root is a symlink")
    root = original.resolve(strict=True)
    if not root.is_dir():
        raise RuntimeError("S03.7: generated site is not a directory")
    for rel, expected in WORKER.items():
        p = _path(root, rel)
        if not p.is_file() or _sha(p) != expected:
            raise RuntimeError(f"S03.7: pinned Material search worker/map changed: {rel}")
    index = _path(root, "search/search_index.json")
    if json.loads(index.read_text(encoding="utf-8")).get("config", {}).get("lang") != ["en"]:
        raise RuntimeError("S03.7: generated search index is not English-only; review required")
    base = _path(root, LANG_ROOT.rstrip("/"))
    if not base.is_dir():
        raise RuntimeError("S03.7: expected language directory absent; review required")
    found = set()
    for entry in base.rglob("*"):
        rel = entry.relative_to(root).as_posix()
        if entry.is_symlink():
            raise RuntimeError(f"S03.7: symlink in language directory: {rel}")
        if entry.is_file():
            found.add(rel)
        elif not entry.is_dir():
            raise RuntimeError(f"S03.7: unexpected non-regular entry: {rel}")
    if found != set(EXPECTED):
        raise RuntimeError(f"S03.7: language file set changed (missing={sorted(set(EXPECTED)-found)}, extra={sorted(found-set(EXPECTED))})")
    for rel, expected in EXPECTED.items():
        if _sha(_path(root, rel)) != expected:
            raise RuntimeError(f"S03.7: language asset bytes changed: {rel}")
    # Generated pages and CSS must not directly refer to these optional paths.
    # The pinned search worker is the sole dynamic loader, guarded by index.lang.
    for p in root.rglob("*"):
        if not p.is_file() or p.suffix.lower() not in (".html", ".css"):
            continue
        rel = p.relative_to(root).as_posix()
        safe = _path(root, rel)
        body = safe.read_text(encoding="utf-8")
        if p.suffix.lower() == ".html":
            parser = _Links()
            parser.feed(body)
            refs = parser.refs
            refs.extend(m.group(1).strip("\x22\x27") for m in re.finditer(r"url\(\s*([^)]*?)\s*\)", body, flags=re.I))
        else:
            refs = [m.group(1).strip("\x22\x27") for m in re.finditer(r"url\(\s*([^)]*?)\s*\)", body, flags=re.I)]
        for ref in refs:
            if _local_link(rel, ref) in EXPECTED:
                raise RuntimeError(f"S03.7: generated page/style refers to an excluded asset: {rel}")
    return [root / rel for rel in sorted(EXPECTED)]

def exclude_language_assets(site_dir):
    paths = inspect_site(site_dir)
    # No unlink takes place until every preflight check has passed.
    for p in paths:
        p.unlink()
    if any(p.exists() or p.is_symlink() for p in paths):
        raise RuntimeError("S03.7: language exclusion incomplete; do not deploy")
    logging.getLogger("mkdocs").info("S03.7: excluded %d audited unused non-English search assets", len(paths))

def on_startup(command, dirty):
    global _command, _dirty
    _command, _dirty = command, dirty

# MkDocs 1.6.1 event_priority(-100) runs after the normal search output event.
# This import is only needed by MkDocs, so the exact guard can also be inspected
# with the existing Python interpreter and no package installation.
try:
    from mkdocs.plugins import event_priority
except ImportError:
    def event_priority(priority):
        return lambda f: f

@event_priority(-100)
def on_post_build(config):
    if _command == "serve":
        return
    if _dirty:
        raise RuntimeError("S03.7: production documentation requires a clean build")
    exclude_language_assets(config.site_dir)
