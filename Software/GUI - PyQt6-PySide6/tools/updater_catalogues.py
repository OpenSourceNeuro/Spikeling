"""Audit and add reviewed updater translations while preserving completed TS entries.

Run from the GUI directory: python tools/updater_catalogues.py audit
Use apply --lrelease PATH to compile all six natural-language catalogues before
publishing any changes. Tengwar is handled by tools/tengwar_catalogue.py.
"""
from __future__ import annotations

import argparse
import ast
import csv
from collections import Counter
from pathlib import Path
import re
import string
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

GUI = Path(__file__).resolve().parents[1]
LOCALES = ("de", "el", "es", "fr", "it", "pt_PT")
CONTEXT = "GitHubPage"
TABLE = Path(__file__).with_name("updater-translations.tsv")


def messages(gui):
    """Literal Message/tr calls from the actual checked-out updater source."""
    result = set()
    for path in sorted((gui / "spikeling_gui/updates").glob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8-sig"), filename=str(path))
        for node in ast.walk(tree):
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                    and node.func.id in {"Message", "tr"} and node.args
                    and isinstance(node.args[0], ast.Constant)
                    and isinstance(node.args[0].value, str)):
                result.add(node.args[0].value)
    if not result:
        raise ValueError("No updater messages found; check the GUI directory")
    return result


def placeholders(text):
    fields = Counter((name, spec, conv) for _, name, spec, conv in
                     string.Formatter().parse(text) if name is not None)
    return fields, Counter(re.findall(r"%(?:p%|L?\d+|n)", text))


def load_rows(path=TABLE):
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        if reader.fieldnames != ["source", *LOCALES]:
            raise ValueError("Unexpected translation table columns")
        rows = {}
        for row in reader:
            source = row.pop("source")
            if source is not None:
                source = source.replace("\r\n", "\n").replace("\r", "\n")
            if not source or source in rows or None in row or None in row.values():
                raise ValueError("Invalid or duplicate translation table row")
            for locale, translated in row.items():
                translated = translated.replace("\r\n", "\n").replace("\r", "\n")
                row[locale] = translated
                if translated and placeholders(source) != placeholders(translated):
                    raise ValueError(f"Placeholder mismatch: {locale}: {source}")
            rows[source] = row
    return rows


def catalogue(text):
    root = ET.fromstring(text)
    contexts = [node for node in root.findall("context") if node.findtext("name") == CONTEXT]
    if len(contexts) != 1:
        raise ValueError(f"Expected exactly one {CONTEXT} context")
    entries = {}
    for node in contexts[0].findall("message"):
        source = node.findtext("source")
        if source in entries:
            raise ValueError(f"Duplicate source: {source}")
        entries[source] = node.find("translation")
    return entries


def usable(node):
    return (node is not None and node.get("type", "") not in
            {"unfinished", "vanished", "obsolete"} and bool(node.text))


def validated_value(rows, source, locale):
    value = rows.get(source, {}).get(locale)
    if not value:
        return None
    if placeholders(source) != placeholders(value):
        raise ValueError(f"Placeholder mismatch: {locale}: {source}")
    return value


def planned_text(text, locale, required, rows):
    entries = catalogue(text)
    additions = []
    repairs = {}
    unresolved = []
    for source in sorted(required):
        if source in entries:
            node = entries[source]
            if usable(node) and placeholders(source) == placeholders(node.text):
                continue
            # Only complete empty, plain unfinished entries from the reviewed table.
            # Never overwrite nonempty, obsolete or malformed translations.
            if (node is not None and node.attrib == {"type": "unfinished"}
                    and not len(node) and not (node.text or "").strip()):
                value = validated_value(rows, source, locale)
                if value:
                    repairs[source] = value
                    continue
            unresolved.append(source)
            continue
        value = validated_value(rows, source, locale)
        if not value:
            unresolved.append(source)
            continue
        additions.append((source, value))
    if additions or repairs:
        pattern = re.compile(r"(<context>\s*<name>GitHubPage</name>)([\s\S]*?)(</context>)")
        match = pattern.search(text)
        if not match:
            raise ValueError("Could not locate GitHubPage text block")
        newline = "\r\n" if "\r\n" in text else "\n"
        body = match.group(2)
        if repairs:
            repaired = set()

            def complete_message(found):
                raw = found.group(0)
                node = ET.fromstring(raw)
                source = node.findtext("source")
                if source not in repairs:
                    return raw
                # Refuse unusual XML rather than reserialize the catalogue.
                token = re.compile(r'<translation\s+type="unfinished"\s*(?:/\s*>|>\s*</translation>)')
                if source in repaired or len(token.findall(raw)) != 1:
                    raise ValueError(f"Cannot safely complete unfinished translation: {source}")
                value = escape(repairs[source]).replace("\n", newline)
                repaired.add(source)
                return token.sub(lambda _: f"<translation>{value}</translation>", raw, count=1)

            body = re.sub(r"<message(?:\s[^>]*)?>[\s\S]*?</message>", complete_message, body)
            if repaired != set(repairs):
                raise ValueError("Not all unfinished translations could be safely completed")
        block = "".join(newline + '        <message>' + newline
                        + '            <source>' + escape(s).replace('\n', newline) + '</source>' + newline
                        + '            <translation>' + escape(t).replace('\n', newline) + '</translation>' + newline
                        + '        </message>' for s, t in additions)
        text = text[:match.end(1)] + block + body + text[match.start(3):]
        final = catalogue(text)
        for source, value in [*additions, *repairs.items()]:
            if not usable(final[source]) or final[source].text != value:
                raise ValueError(f"Catalogue verification failed: {source}")
    return text, len(additions) + len(repairs), unresolved


def run(gui, apply=False, lrelease=None):
    rows = load_rows()
    required = messages(gui)
    paths = gui / "translations"
    plans = []
    incomplete = False
    print(f"Literal updater messages: {len(required)}")
    for locale in LOCALES:
        ts = paths / f"spikeling_{locale}.ts"
        raw = ts.read_bytes()
        text = raw.decode("utf-8-sig")
        updated, changed, missing = planned_text(text, locale, required, rows)
        print(f"{locale}: {changed} additions/repairs; {len(missing)} unresolved")
        for source in missing:
            print(f"  UNRESOLVED: {source!r}")
        incomplete |= bool(missing)
        # Preserve a UTF-8 BOM if the original file has one.
        output = updated.encode("utf-8-sig" if raw.startswith(b"\xef\xbb\xbf") else "utf-8")
        plans.append((ts, raw, output))
    if incomplete:
        raise ValueError("Unresolved catalogue entries; no changes made")
    if not apply:
        print("Audit only; no files modified.")
        return
    if not lrelease:
        raise ValueError("Supply --lrelease with the GUI environment's Qt lrelease executable")
    # All compilations must succeed before publishing any source or binary.
    with tempfile.TemporaryDirectory(prefix="updater-catalogues-", dir=paths) as folder:
        stage = Path(folder)
        publish = []
        for ts, raw, output in plans:
            local = stage / ts.name
            local.write_bytes(output)
            qm = local.with_suffix(".qm")
            subprocess.run([str(lrelease), "-nounfinished", str(local), "-qm", str(qm)], check=True)
            if not qm.is_file() or not qm.stat().st_size:
                raise ValueError(f"lrelease did not produce {qm.name}")
            publish.append((local, ts))
            publish.append((qm, ts.with_suffix(".qm")))
        if any(ts.read_bytes() != original for ts, original, _ in plans):
            raise ValueError("A source catalogue changed during compilation; no changes published")
        # Atomic per file, not a multi-file transaction. Keep originals in Git.
        for local, target in publish:
            local.replace(target)
    print("Natural-language catalogues updated. Regenerate Tengwar separately.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("audit", "apply"))
    parser.add_argument("--gui", type=Path, default=GUI)
    parser.add_argument("--lrelease")
    args = parser.parse_args()
    try:
        run(args.gui, args.command == "apply", args.lrelease)
    except (ValueError, OSError, SyntaxError, ET.ParseError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"FAIL: {error}\n")


if __name__ == "__main__":
    main()
