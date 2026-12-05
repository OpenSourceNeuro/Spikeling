"""Restore D8J.6 teaching-resource masters to the verified original v1 ZIP bytes.

Run from the repository root or Documentation directory, or specify --repo.
Only CRLF-to-LF differences are repaired. No archive or audit code is changed.
"""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

REL = Path('Documentation/docs/assets/downloads/teaching-resources')
ARCHIVE = 'spikeling-teaching-resources-v1.zip'
DIGEST = '534549af75cb771f68663dc0e8c554333d06b0f85ac176c4014fd7dad3eba565'
FORMS = ('README.md', '01-protocol.md', '02-observation.md', '03-challenge-cards.md',
         '04-station-checklist.md', '05-assessment.md', '06-reproducibility.md',
         'trial-log.csv', 'station-log.csv', 'assessment-log.csv')
ATTR = (b'# Preserve editable masters exactly as distributed in the ZIP.\n'
        b'*.md text eol=lf\n*.csv text eol=lf\n*.zip binary\n')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def run(root, check=False):
    root = root.resolve()
    if root.name == 'Documentation' and (root.parent / '.git').exists():
        root = root.parent
    base = root / REL
    require((root / '.git').exists() and base.is_dir(), 'Use the Spikeling repository root or --repo.')
    require(base.resolve() == base and (base / 'v1').resolve() == base / 'v1', 'Unsafe package directory')
    archive = base / ARCHIVE
    require(archive.is_file() and not archive.is_symlink(), 'Missing or unsafe original ZIP')
    require(sha256(archive.read_bytes()).hexdigest() == DIGEST, 'Original ZIP SHA-256 mismatch; no files changed')
    attributes = base / '.gitattributes'
    require(attributes.is_file() and not attributes.is_symlink(), 'Missing D8J.6 .gitattributes; no files changed')
    require(attributes.read_bytes().replace(b'\r\n', b'\n') == ATTR, 'Unexpected .gitattributes; inspect manually; no files changed')
    plan = []
    prefix = 'spikeling-teaching-resources-v1/'
    with ZipFile(archive) as z:
        members = [i.filename for i in z.infolist() if not i.is_dir()]
        require(len(members) == len(FORMS) and set(members) == {prefix + n for n in FORMS}, 'Unexpected ZIP inventory')
        for name in FORMS:
            path = base / 'v1' / name
            require(path.is_file() and not path.is_symlink(), f'Missing or unsafe master: {path}')
            current, original = path.read_bytes(), z.read(prefix + name)
            require(current == original or current.replace(b'\r\n', b'\n') == original,
                    f'Non-line-ending difference: {name}; no files changed')
            plan.append((path, current, original))
    # Preflight all ten files before any write. Preserve all non-EOL edits by refusing them.
    edits = [(p, original) for p, current, original in plan if current != original]
    for path, _ in edits:
        print(f'CRLF restoration required: {path.name}')
    if check:
        print(f'CHECK: 10 masters recoverable; {len(edits)} need repair; no files changed.')
        return
    for path, original in edits:
        path.write_bytes(original)
    for path, _, original in plan:
        require(path.read_bytes() == original, f'Post-repair mismatch: {path}')
    require(sha256(archive.read_bytes()).hexdigest() == DIGEST, 'ZIP changed during repair')
    print(f'PASS: 10 teaching resource masters match the original ZIP; restored {len(edits)} file(s).')


if __name__ == '__main__':
    p = ArgumentParser(description=__doc__)
    p.add_argument('--repo', type=Path, default=Path.cwd())
    p.add_argument('--check', action='store_true', help='Preflight without writing')
    args = p.parse_args()
    try:
        run(args.repo, args.check)
    except (OSError, ValueError, RuntimeError) as exc:
        p.exit(1, f'FAIL: {exc}\n')
