"""Recover exact released D8J.2–4 teaching payloads after CRLF conversion.

Run from the Spikeling repository root. No manifest digest is changed.
"""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path

MANIFESTS = {
    'cc-analysis-fixture': '598dbdde002a373aa43ca1c1ab9f906d6cac9965279ba4662d056e64c3c451bc',
    'imaging-analysis-fixture': 'fba3badff23484cfffd590db164dde29b0423fb96f41ed2b403909e989ba5270',
    'ext-car-fixture': 'da3fdc8d10fbfe39e8088f1e40e31ff861d49944d8a2eedbbc429097aa62265b',
}
RELATIVE = Path('Documentation/docs/assets/downloads/example-data')
ATTRIBUTES = b'''# D8J teaching data: exact LF bytes are required by the published SHA-256 manifests.
# Scope: text resources in this directory and its descendants; binary data unaffected.
.gitattributes text eol=lf
*.md text eol=lf
*.csv text eol=lf
*.json text eol=lf
*.py text eol=lf
*.ipynb text eol=lf
'''


def canonical(path, expected, size=None):
    if not path.is_file() or path.is_symlink():
        raise ValueError(f'Missing or unsafe file: {path}')
    data = path.read_bytes()
    for candidate in (data, data.replace(b'\r\n', b'\n')):
        if (size is None or len(candidate) == size) and sha256(candidate).hexdigest() == expected:
            return data, candidate
    raise ValueError(f'Cannot recover released bytes by LF normalization: {path}. No files changed.')


def run(root, check_only):
    root = root.resolve()
    base = root / RELATIVE
    if not (root / '.git').exists() or not base.is_dir():
        raise ValueError('Run from the Spikeling repository root, or supply --repo.')
    attributes = base / '.gitattributes'
    if attributes.exists() and (attributes.is_symlink() or attributes.read_bytes().replace(b'\r\n', b'\n') != ATTRIBUTES):
        raise ValueError(f'Existing {attributes} differs from proposed rules; inspect and merge manually. No files changed.')
    edits = []
    totals = []
    for name, manifest_hash in MANIFESTS.items():
        folder = base / name / 'v1'
        manifest = folder / 'manifest.json'
        if not folder.resolve().is_relative_to(base.resolve()):
            raise ValueError(f'Unsafe package directory: {folder}')
        old, new = canonical(manifest, manifest_hash)
        plan = [(manifest, old, new)]
        metadata = json.loads(new)
        seen = set()
        for entry in metadata['files']:
            rel = Path(entry['path'])
            target = folder / rel
            if rel.is_absolute() or '..' in rel.parts or not target.resolve().is_relative_to(folder.resolve()) or rel in seen:
                raise ValueError(f'Invalid payload path: {rel}')
            seen.add(rel)
            before, after = canonical(target, entry['sha256'], entry['bytes'])
            plan.append((target, before, after))
        edits.extend((path, after) for path, before, after in plan if before != after)
        totals.append((name, len(plan)-1, sum(before != after for _, before, after in plan)))
    # All manifests and all payloads were verified before any write.
    for name, payloads, repairs in totals:
        print(f'{name}: {payloads} payloads + manifest verified; {repairs} LF repairs required')
    if check_only:
        print(f'CHECK: {len(edits)} file(s) need LF restoration; no changes made.')
        return
    for path, data in edits:
        path.write_bytes(data)
    if not attributes.exists() or attributes.read_bytes() != ATTRIBUTES:
        attributes.write_bytes(ATTRIBUTES)
    # Re-read physical bytes; do not normalize in this final verification.
    for name, expected in MANIFESTS.items():
        folder = base / name / 'v1'
        raw = (folder / 'manifest.json').read_bytes()
        if sha256(raw).hexdigest() != expected:
            raise RuntimeError(f'Manifest verification failed after repair: {name}')
        for e in json.loads(raw)['files']:
            data = (folder / e['path']).read_bytes()
            if len(data) != e['bytes'] or sha256(data).hexdigest() != e['sha256']:
                raise RuntimeError(f'Payload verification failed after repair: {name}/{e["path"]}')
    print(f'PASS: 3 original manifests and 31 payloads verified byte-for-byte; restored {len(edits)} file(s).')
    print(f'LF policy: {attributes.relative_to(root)}')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, default=Path.cwd())
    parser.add_argument('--check', action='store_true', help='Verify recoverability without writing anything')
    args = parser.parse_args()
    run(args.repo, args.check)
