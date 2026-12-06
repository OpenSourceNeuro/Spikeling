"""Incrementally update the offline Tengwar catalogue using exact message keys."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET

if __package__:
    from . import tengwar_catalogue as base
else:
    import tengwar_catalogue as base

MANIFEST = 'tengwar-incremental-plan.json'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read_existing(raw):
    root = ET.fromstring(raw)
    existing = {}
    seen = set()
    for context in root.findall('context'):
        for message in context.findall('message'):
            key = (context.findtext('name'), message.findtext('source'),
                   message.findtext('comment', ''))
            target = message.find('translation')
            if target is not None and target.get('type') in {'obsolete', 'vanished'}:
                continue
            if key in seen:
                raise ValueError(f'Duplicate active Tengwar message: {key!r}')
            seen.add(key)
            if (target is not None and not target.attrib and not len(target)
                    and message.get('numerus') != 'yes' and target.text
                    and base.GLYPHS.search(target.text)):
                existing[key] = target.text
    return existing


def prepare(translations):
    raw = (translations / (base.STEM + '.ts')).read_bytes()
    existing = read_existing(raw)
    full = base.transcription_plan(base.source_rows(translations))
    keys = {tuple(m[:3]) for m in full['messages']}
    pending = [m for m in full['messages'] if tuple(m[:3]) not in existing]
    needed = sorted({part for m in pending for part in m[3] if isinstance(part, int)})
    index = {old: new for new, old in enumerate(needed)}
    lines = [full['lines'][i] for i in needed]
    messages = []
    for context, source, comment, parts in full['messages']:
        key = (context, source, comment)
        if key in existing:
            # A complete previously approved target is a literal, never a segment ID.
            parts = [existing[key]]
        else:
            parts = [index[p] if isinstance(p, int) else p for p in parts]
        messages.append([context, source, comment, parts])
    merged = dict(full, lines=lines, messages=messages)
    manifest = {
        'schema': 1,
        'baseline_sha256': digest(raw),
        'source_plan_sha256': digest(json.dumps(full, ensure_ascii=False,
                                               sort_keys=True).encode('utf-8')),
        'target_messages': len(keys),
        'retained_messages': len(keys & existing.keys()),
        'superseded_messages': len(existing.keys() - keys),
        'pending_messages': [m[:3] for m in pending],
        'lines': lines,
    }
    return manifest, merged


def export_incremental(workspace, translations):
    manifest, _ = prepare(translations)
    workspace.mkdir(parents=True, exist_ok=True)
    if any((workspace / n).exists() for n in (MANIFEST, base.PLAN, base.INPUT, base.OUTPUT)):
        raise ValueError('Choose a fresh workspace; existing transcription work is preserved.')
    lines = manifest['lines']
    (workspace / base.INPUT).write_text(''.join(line + '\n' for line in lines), encoding='utf-8')
    (workspace / MANIFEST).write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n',
                                      encoding='utf-8')
    print(f"Retained messages: {manifest['retained_messages']}")
    print(f"Superseded messages: {manifest['superseded_messages']}")
    print(f"Messages requiring transcription: {len(manifest['pending_messages'])}")
    print(f'Unique segments requiring transcription: {len(lines)}')
    if lines:
        print(f'Send only {workspace / base.INPUT} to Tecendil (Quenya / Alcarin).')
        print(f'Save plain text as {workspace / base.OUTPUT}.')
    else:
        print('No transcription required; build can proceed without an output file.')


def validate_incremental(workspace, translations):
    manifest, merged = prepare(translations)
    saved = json.loads((workspace / MANIFEST).read_text(encoding='utf-8'))
    if saved != manifest:
        raise ValueError('Baseline or source plan changed, or manifest edited; export to a fresh workspace.')
    lines = manifest['lines']
    if (workspace / base.INPUT).read_text(encoding='utf-8-sig').splitlines() != lines:
        raise ValueError('Tecendil input was edited; export to a fresh workspace.')
    output = workspace / base.OUTPUT
    rendered = output.read_text(encoding='utf-8-sig').splitlines() if lines or output.exists() else []
    return merged, base.validate_output(lines, rendered)


def build_incremental(workspace, translations, tool):
    merged, rendered = validate_incremental(workspace, translations)
    target_ts = translations / (base.STEM + '.ts')
    target_qm = target_ts.with_suffix('.qm')
    with TemporaryDirectory(prefix='tengwar-incremental-', dir=translations) as tmp:
        ts = Path(tmp) / target_ts.name
        qm = ts.with_suffix('.qm')
        base.write_ts(merged, rendered, ts)
        subprocess.run([str(tool), '-nounfinished', str(ts), '-qm', str(qm)], check=True)
        if not qm.is_file() or qm.stat().st_size == 0:
            raise ValueError('lrelease did not produce a nonempty QM file.')
        # Recheck source and baseline immediately before publication.
        if validate_incremental(workspace, translations) != (merged, rendered):
            raise ValueError('Transcription changed during compilation; validate and build again.')
        backup = Path(tmp) / 'original.ts'
        backup.write_bytes(target_ts.read_bytes())
        ts.replace(target_ts)
        try:
            qm.replace(target_qm)
        except OSError:
            backup.replace(target_ts)
            raise
    print(f'Built {base.STEM}.qm for {len(merged["messages"])} GUI messages.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('export', 'validate', 'build'))
    parser.add_argument('workspace', type=Path)
    parser.add_argument('--translations', type=Path, default=base.TRANSLATIONS)
    parser.add_argument('--lrelease', default=base.lrelease_path())
    parser.add_argument('--confirm-quenya-alcarin', action='store_true')
    args = parser.parse_args()
    try:
        if args.command == 'export':
            export_incremental(args.workspace, args.translations)
        else:
            if not args.confirm_quenya_alcarin:
                raise ValueError('Confirm Quenya mode and Alcarin font with --confirm-quenya-alcarin.')
            if args.command == 'validate':
                merged, rendered = validate_incremental(args.workspace, args.translations)
                print(f'PASS: {len(rendered)} transcribed segments; {len(merged["messages"])} target messages. No catalogues modified.')
            else:
                if not args.lrelease:
                    raise ValueError('Run in the GUI Python environment or supply --lrelease.')
                build_incremental(args.workspace, args.translations, args.lrelease)
    except (OSError, ValueError, subprocess.CalledProcessError, ET.ParseError) as error:
        parser.exit(1, f'{error}\n')


if __name__ == '__main__':
    main()
