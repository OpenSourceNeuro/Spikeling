"""Read-only D8K.4 checks of a freshly built MkDocs site and teaching ZIPs.

Uses only the Python standard library. Run after a successful strict build.
External URLs, CSS url(), JavaScript-generated links and remote availability
are outside scope. Exit nonzero on missing local targets, HTML fragments or
required teaching artefacts; never change the source or site files.
"""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urljoin, urlsplit
from zipfile import BadZipFile, ZipFile

SITE_URL = 'https://opensourceneuro.github.io/Spikeling/'
EXAMPLES = Path('assets/downloads/example-data')
TEACHING = Path('assets/downloads/teaching-resources')
DATASETS = {
    'cc-analysis-fixture': ('598dbdde002a373aa43ca1c1ab9f906d6cac9965279ba4662d056e64c3c451bc', 9),
    'imaging-analysis-fixture': ('fba3badff23484cfffd590db164dde29b0423fb96f41ed2b403909e989ba5270', 13),
    'ext-car-fixture': ('da3fdc8d10fbfe39e8088f1e40e31ff861d49944d8a2eedbbc429097aa62265b', 9),
}
ARCHIVE_SHA256 = {
    'spikeling-cc-analysis-fixture-v1.zip': 'dec0c17902765e17e3c781b002de7e4e420a4a016bbc247dc80f84cf33f3ee5a',
    'spikeling-imaging-analysis-fixture-v1.zip': '34235e24e966d9cf4f5313ff1b509ef11ae1e0bbabede9a244a9a4f117ac070b',
    'spikeling-ext-car-fixture-v1.zip': '11aeef58088f4ba0fe20b8a0b35f8d2af066c2f2c76a06f28a9f3f2d8bf9d869',
    'spikeling-teaching-notebooks-v1.zip': '2021ed9bc441d7f110edd94e384103ba29a195abfd45cd8eb79f7489d2eea179',
    'spikeling-teaching-resources-v1.zip': '534549af75cb771f68663dc0e8c554333d06b0f85ac176c4014fd7dad3eba565',
}
FAMILIES = {
    'foundations': ('fnd', 4), 'neurophysiology': ('nph', 7),
    'electrophysiology': ('eph', 6), 'synapses': ('syn', 6),
    'sensory-neuroscience': ('sen', 5), 'networks': ('net', 7),
    'computational-neuroscience': ('cmp', 9), 'data-analysis': ('dat', 8),
    'statistics': ('sta', 6), 'calcium-imaging': ('img', 5),
    'extracellular-recording': ('ext', 5), 'experimental-methodology': ('met', 6),
    'epistemology': ('epi', 4), 'educator-practice': ('osc', 2),
}
NOTEBOOKS = ('01-current-clamp.ipynb', '02-calcium-imaging.ipynb', '03-extracellular-car.ipynb')
FORMS = ('README.md', '01-protocol.md', '02-observation.md', '03-challenge-cards.md',
         '04-station-checklist.md', '05-assessment.md', '06-reproducibility.md',
         'trial-log.csv', 'station-log.csv', 'assessment-log.csv')


def digest(data):
    return sha256(data).hexdigest()


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__(convert_charrefs=True)
        self.anchors = set()
        self.links = []
        self.base = None
        self.feed(path.read_text(encoding='utf-8'))
        self.close()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        for name in ('id', 'name' if tag == 'a' else 'id'):
            if a.get(name):
                self.anchors.add(a[name])
        if tag == 'base' and a.get('href'):
            self.base = a['href']
        for attr in ('href', 'src', 'poster'):
            if ((attr == 'href' and tag in ('a', 'area', 'link'))
                    or (attr == 'src' and tag in ('img', 'script', 'iframe', 'source', 'audio', 'video'))
                    or (attr == 'poster' and tag == 'video')) and a.get(attr):
                self.links.append((self.getpos()[0], a[attr]))

    handle_startendtag = handle_starttag


def safe_relative(name):
    p = PurePosixPath(name)
    if not name or p.is_absolute() or '..' in p.parts or '\\' in name or ':' in name:
        raise ValueError(f'Unsafe relative path: {name}')
    return p


def resolve_target(site, target, prefix):
    path = unquote(target.path)
    if path == prefix.rstrip('/'):
        rel = ''
    elif path.startswith(prefix):
        rel = path[len(prefix):]
    else:
        return None  # Same host, but outside this deployed project.
    if rel:
        safe_relative(rel)
    dest = site / rel
    if not dest.resolve().is_relative_to(site):
        raise ValueError(f'Path outside site: {path}')
    if dest.is_dir():
        dest /= 'index.html'
    elif not dest.is_file() and not dest.suffix:
        dest = dest / 'index.html'
    return dest


def audit_html(site, site_url):
    issues, stats = [], Counter()
    site = site.resolve()
    root = urlsplit(site_url.rstrip('/') + '/')
    if root.scheme not in ('http', 'https') or not root.netloc or root.query or root.fragment:
        raise ValueError('site_url must be an HTTP(S) deployment root')
    prefix = root.path
    files = {p.relative_to(site).as_posix() for p in site.rglob('*') if p.is_file()}
    pages = {p: Page(p) for p in sorted(site.rglob('*.html'))}
    stats['html_pages'] = len(pages)
    if not (site / 'index.html').is_file():
        issues.append('Missing rendered site index.html')
    for path, page in pages.items():
        rel = path.relative_to(site).as_posix()
        page_url = urljoin(site_url.rstrip('/') + '/', rel)
        base_url = urljoin(page_url, page.base) if page.base else page_url
        for line, value in page.links:
            try:
                url = urlsplit(urljoin(base_url, value))
                if url.scheme not in ('http', 'https') or url.netloc.lower() != root.netloc.lower():
                    stats['external_or_non_http_skipped'] += 1
                    continue
                dest = resolve_target(site, url, prefix)
                if dest is None:
                    stats['outside_deployment_skipped'] += 1
                    continue
                stats['local_references'] += 1
                if dest.relative_to(site).as_posix() not in files:
                    issues.append(f'{rel}:{line}: missing or case-mismatched target {value}')
                    continue
                if url.fragment and dest.suffix.lower() == '.html':
                    stats['html_fragments'] += 1
                    fragment = unquote(url.fragment)
                    # Text-fragment directives are browser searches, not anchor IDs.
                    fragment = fragment.partition(':~:text=')[0]
                    if fragment and fragment not in pages[dest].anchors:
                        issues.append(f'{rel}:{line}: missing anchor {value}')
            except (ValueError, KeyError) as exc:
                issues.append(f'{rel}:{line}: {value}: {exc}')
    # Independently require the module and course IDs to survive rendering.
    def expect(slug, ids):
        candidates = [site / slug / 'index.html', site / (slug + '.html')]
        dest = next((p for p in candidates if p in pages), None)
        if dest is None:
            issues.append(f'Missing expected rendered page: {slug}')
            return
        for anchor in ids:
            stats['required_anchors'] += 1
            if anchor not in pages[dest].anchors:
                issues.append(f'{slug}: missing required anchor {anchor}')
    for family, (code, count) in FAMILIES.items():
        expect('teaching-hub/modules/' + family, (f'{code}-{i:02}' for i in range(1, count+1)))
    expect('teaching-hub/course-module-outlines', ('bundle-' + c for c in 'abcdefghijklm'))
    expect('teaching-hub/teaching-resources', ('generated-teaching-data-packages',
           'guided-jupyter-teaching-notebooks', 'reusable-teaching-resources'))
    return stats, issues


def audit_archives(docs, site):
    issues, stats = [], Counter()
    jobs = []
    for name, (manifest_digest, count) in DATASETS.items():
        folder = EXAMPLES / name / 'v1'
        try:
            raw = (docs / folder / 'manifest.json').read_bytes()
            if digest(raw) != manifest_digest:
                raise ValueError('manifest digest differs from original v1')
            entries = json.loads(raw)['files']
            if len(entries) != count:
                raise ValueError('unexpected payload count')
            members = {(Path(name) / 'v1' / 'manifest.json').as_posix(): folder / 'manifest.json'}
            for e in entries:
                p = safe_relative(e['path'])
                src = folder / p
                data = (docs / src).read_bytes()
                if len(data) != e['bytes'] or digest(data) != e['sha256']:
                    raise ValueError(f'payload digest/size differs: {p}')
                key = (Path(name) / 'v1' / p).as_posix()
                if key in members:
                    raise ValueError(f'duplicate payload path: {p}')
                members[key] = src
                stats['dataset_payloads'] += 1
            stats['dataset_manifests'] += 1
            jobs.append((EXAMPLES / 'archives' / f'spikeling-{name}-v1.zip', members))
        except (OSError, ValueError, KeyError, TypeError) as exc:
            issues.append(f'{name}: {exc}')
    jobs.append((EXAMPLES / 'archives/spikeling-teaching-notebooks-v1.zip',
                 {n: EXAMPLES / 'notebooks' / n for n in NOTEBOOKS}))
    jobs.append((TEACHING / 'spikeling-teaching-resources-v1.zip',
                 {'spikeling-teaching-resources-v1/' + n: TEACHING / 'v1' / n for n in FORMS}))
    for rel, members in jobs:
        try:
            src, built = docs / rel, site / rel
            original = src.read_bytes()
            if digest(original) != ARCHIVE_SHA256[rel.name]:
                raise ValueError('source ZIP differs from original released archive')
            if original != built.read_bytes():
                raise ValueError('built ZIP is not byte-identical to source ZIP')
            with ZipFile(built) as z:
                names = [i.filename for i in z.infolist() if not i.is_dir()]
                if len(names) != len(set(names)) or set(names) != set(members):
                    raise ValueError('archive member list differs from expected inventory')
                for name, path in members.items():
                    if z.read(name) != (docs / path).read_bytes():
                        raise ValueError(f'archive member differs from source: {name}')
                    stats['archive_members'] += 1
            stats['archives'] += 1
        except (OSError, ValueError, KeyError, RuntimeError, BadZipFile, NotImplementedError) as exc:
            issues.append(f'{rel}: {type(exc).__name__}: {exc}')
    return stats, issues


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--site', type=Path, required=True)
    parser.add_argument('--docs', type=Path, default=Path(__file__).resolve().parents[1] / 'docs')
    parser.add_argument('--site-url', default=SITE_URL)
    args = parser.parse_args()
    if not args.site.is_dir() or not args.docs.is_dir():
        parser.error('Both site and docs must be existing directories')
    stats, issues = audit_html(args.site, args.site_url)
    a_stats, a_issues = audit_archives(args.docs, args.site)
    issues += a_issues
    print(json.dumps({**stats, **a_stats, 'errors': len(issues)}, indent=2))
    for issue in issues:
        print('FAIL:', issue)
    if issues:
        return 1
    print('PASS: rendered local references, required teaching anchors and original ZIP contents')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
