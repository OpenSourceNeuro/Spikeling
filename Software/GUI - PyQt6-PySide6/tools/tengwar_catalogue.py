"""Build an offline Qt catalogue from Tecendil Quenya / Alcarin plain text."""

import argparse
from pathlib import Path
import json
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET


GUI_DIR = Path(__file__).resolve().parents[1]
TRANSLATIONS = GUI_DIR / "translations"
STEM = "spikeling_tengwar"
INPUT = "tecendil-quenya-input.txt"
PLAN = "tengwar-plan.json"
OUTPUT = "tecendil-quenya-output.txt"

# Keep Qt/Python formatting, HTML, accelerator syntax and technical identifiers.
PROTECTED = re.compile(
    r"(?is:<(?P<html_literal>head|style|script)\b[^>]*>.*?</(?P=html_literal)\s*>)|"
    r"<[/!]?[A-Za-z][^<>]*>|&(?:\w+|#\d+|#x[\da-fA-F]+);|&+|"
    r"\{[^{}\n]*\}|%%|%L?(?:[1-9]\d*|n)|%[sdif]|"
    r"(?:https?://|mailto:)[^\s<>]+|"
    r"(?<![\w.])(?:\*\.)?[A-Za-z0-9_.-]+\.(?:csv|json|txt|py|ini|qm|ts|png|svg|zip|io|org|com)\b|"
    r"(?<!\w)a,\s*b,\s*c(?:,?\s+and|\s*,)\s*d(?!\w)|"
    r"(?<!\w)(?:\d+(?:[.,]\d+)*)(?=[\s:;(),/]|$)|"
    r"(?<!\w)(?:Spikeling|Tengwar|English|Deutsch|Français|Español|Italiano|Ελληνικά|"
    r"Izhikevich|Tsodyks[–-]Markram|Vm|F[₀0]|ΔF(?:/F[₀0]?)?|dV/dt|NaN|nA|pA|mV|µV|μV|µM|μM|mM|nM|"
    r"Hz|kHz|ms|s|µs|μs|µm|mm|"
    r"GCaMP\w*|j?R(?:C|G)a?MP\w*|[A-Z][A-Z0-9]{1,})(?!\w)|"
    r"\r?\n"
)
LETTERS = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿ]")
GLYPHS = re.compile(r"[\ue000-\uf8ff]")
PLACEHOLDERS = re.compile(r"\{[^{}\n]*\}|%L?(?:[1-9]\d*|n)|%%|%[sdif]")
LATIN_RUN = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿ]+")
TENGWAR_DIGITS = re.compile(r"[\ue070-\ue07b](?:\ue07d?[\ue070-\ue07b])*")
LATIN_NUMBER = re.compile(r"[0-9]+(?:[.,][0-9]+)*")
ANGLE_TOKEN = re.compile(r"[<>]")
SCIENTIFIC_TOKEN = re.compile(r"\b(?:file_sha256|jRGECO1a|v[0-9]+(?:\.[0-9]+)*)\b")
MATH_SEGMENTS = {"v' = 0.04v", "+ 5v +", "dv/dt = 0.04v"}


def restore_numbers(source, result):
    """Recover exact Latin numerals after validating Tecendil's base-12 values."""
    target_runs = list(TENGWAR_DIGITS.finditer(result))
    source_numbers = list(LATIN_NUMBER.finditer(source))
    expected = [int(n) for number in source_numbers for n in re.findall(r"[0-9]+", number.group())]
    actual = [
        sum((ord(char) - 0xE070) * 12**place
            for place, char in enumerate(run.group().replace("\ue07d", "")))
        for run in target_runs
    ]
    if expected != actual:
        raise ValueError(f"Numerals do not match the English source: {source!r}")
    if source in MATH_SEGMENTS:
        return source
    replacements = []
    index = 0
    for number in source_numbers:
        pieces = re.findall(r"[0-9]+", number.group())
        runs = target_runs[index:index + len(pieces)]
        index += len(pieces)
        start, end = runs[0].start(), runs[-1].end()
        for a, b in zip(runs, runs[1:]):
            if not re.fullmatch(r"[\s.,\ue060\ue061]*", result[a.end():b.start()]):
                raise ValueError(f"Unexpected decimal or group separator: {source!r}")
        replacement = number.group()
        for token in SCIENTIFIC_TOKEN.finditer(source):
            if token.start() <= number.start() and number.end() <= token.end():
                # These identifiers are written as a single word in both inputs.
                # Tecendil separates a decimal point, so include the whole number.
                while start > 0 and not result[start - 1].isspace():
                    start -= 1
                if token.group() == "jRGECO1a":
                    while end < len(result) and not result[end].isspace():
                        end += 1
                replacement = token.group()
                break
        replacements.append((start, end, replacement))
    for start, end, replacement in reversed(replacements):
        result = result[:start] + replacement + result[end:]
    return result



def source_rows(directory):
    rows = set()
    for filename in sorted(directory.glob("spikeling_*.ts")):
        if filename.stem == STEM:
            continue
        for context in ET.parse(filename).getroot().findall("context"):
            for message in context.findall("message"):
                target = message.find("translation")
                if target is not None and target.get("type") in {"vanished", "obsolete"}:
                    continue
                source = message.findtext("source")
                if source:
                    if message.get("numerus") == "yes":
                        raise ValueError(f"Plural source needs review before export: {source!r}")
                    rows.add((context.findtext("name"), source, message.findtext("comment", "")))
    if not rows:
        raise ValueError(f"No active Qt messages found in {directory}")
    return sorted(rows)


def transcription_plan(rows):
    segments = {}
    messages = []

    def append_prose(parts, text):
        core = text.strip()
        if not LETTERS.search(core):
            if text:
                parts.append(text)
            return
        start = len(text) - len(text.lstrip())
        if start:
            parts.append(text[:start])
        parts.append(segments.setdefault(core, len(segments)))
        if start + len(core) < len(text):
            parts.append(text[start + len(core):])

    for context, source, comment in rows:
        parts = []
        start = 0
        for match in PROTECTED.finditer(source):
            append_prose(parts, source[start:match.start()])
            parts.append(match.group())
            start = match.end()
        append_prose(parts, source[start:])
        if any(isinstance(part, int) for part in parts):
            messages.append([context, source, comment, parts])

    return {
        "transcriber": "Tecendil",
        "mode": "quenya",
        "font": "Alcarin Tengwar",
        "source_count": len(rows),
        "lines": list(segments),
        "messages": messages,
    }


def export_catalogue(workspace, translations):
    plan = transcription_plan(source_rows(translations))
    workspace.mkdir(parents=True, exist_ok=True)
    if any((workspace / name).exists() for name in (INPUT, PLAN, OUTPUT)):
        raise ValueError("Choose a new output directory so existing transcription work is preserved.")
    (workspace / INPUT).write_text("\n".join(plan["lines"]) + "\n", encoding="utf-8")
    (workspace / PLAN).write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Exported {len(plan['lines'])} unique text segments for {len(plan['messages'])} GUI messages.")
    print(f"Send only {workspace / INPUT} to Tecendil in Quenya mode with the Alcarin font.")
    print(f"Save the plain-text result as {workspace / OUTPUT}.")


def validate_output(source_lines, rendered):
    expected_count = len(source_lines)
    if len(rendered) in (expected_count * 2 - 1, expected_count * 2):
        # Selecting the web result can add exactly one blank paragraph per line.
        if all(not line.strip() for line in rendered[1::2]):
            rendered = rendered[::2]
    if len(source_lines) != len(rendered):
        raise ValueError(f"Expected {len(source_lines)} lines, received {len(rendered)}. Preserve line breaks and order.")
    results = []
    for index, (source, line) in enumerate(zip(source_lines, rendered), 1):
        line = line.strip().replace("\u00a0", " ")
        if not GLYPHS.search(line):
            raise ValueError(f"Line {index} has no Tengwar code points. Copy plain text using the Alcarin font.")
        if (re.search(r"[\x00-\x1f\ufffd]", line) or PLACEHOLDERS.search(line)
                or ANGLE_TOKEN.findall(source) != ANGLE_TOKEN.findall(line)):
            raise ValueError(f"Line {index} contains invalid text or formatting syntax.")
        # Characters unknown to the selected mode can pass through, but a Latin word
        # in the output is usually a clipboard, font-selection or line-order error.
        if any(len(word) >= 2 for word in LATIN_RUN.findall(line)):
            raise ValueError(f"Line {index} retains a Latin word ({source!r}); check the Tecendil output.")
        results.append(restore_numbers(source, line))
    return results


def write_ts(plan, rendered, path):
    root = ET.Element("TS", {"version": "2.1", "language": "en", "sourcelanguage": "en"})
    contexts = {}
    for context, source, comment, parts in plan["messages"]:
        if context not in contexts:
            node = contexts[context] = ET.SubElement(root, "context")
            ET.SubElement(node, "name").text = context
        message = ET.SubElement(contexts[context], "message")
        ET.SubElement(message, "source").text = source
        if comment:
            ET.SubElement(message, "comment").text = comment
        ET.SubElement(message, "translation").text = "".join(
            rendered[part] if isinstance(part, int) else part for part in parts
        )
    ET.indent(root, space="    ")
    path.write_bytes(b'<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE TS>\n'
                     + ET.tostring(root, encoding="utf-8") + b"\n")


def build_catalogue(workspace, translations, tool):
    plan = json.loads((workspace / PLAN).read_text(encoding="utf-8"))
    if plan != transcription_plan(source_rows(translations)):
        raise ValueError("The export plan differs from the current Qt sources. Export against the current checkout.")
    if (workspace / INPUT).read_text(encoding="utf-8-sig").splitlines() != plan["lines"]:
        raise ValueError("The Tecendil input was edited. Re-export to a new directory.")
    rendered = validate_output(plan["lines"], (workspace / OUTPUT).read_text(encoding="utf-8-sig").splitlines())
    with TemporaryDirectory(prefix="tengwar-", dir=translations) as tmp:
        ts = Path(tmp) / (STEM + ".ts")
        qm = ts.with_suffix(".qm")
        write_ts(plan, rendered, ts)
        subprocess.run([str(tool), "-nounfinished", str(ts), "-qm", str(qm)], check=True)
        ts.replace(translations / ts.name)
        qm.replace(translations / qm.name)
    print(f"Built {STEM}.qm for {len(plan['messages'])} GUI messages.")


def lrelease_path():
    exe = "pyside6-lrelease.exe" if sys.platform == "win32" else "pyside6-lrelease"
    sibling = Path(sys.executable).with_name(exe)
    return str(sibling) if sibling.is_file() else shutil.which(exe)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("export", "build"))
    parser.add_argument("workspace", type=Path)
    parser.add_argument("--translations", type=Path, default=TRANSLATIONS)
    parser.add_argument("--lrelease", default=lrelease_path())
    parser.add_argument("--confirm-quenya-alcarin", action="store_true",
                        help="Confirm the result was copied from Tecendil Quenya mode with Alcarin.")
    args = parser.parse_args()
    try:
        if args.command == "export":
            export_catalogue(args.workspace, args.translations)
        else:
            if not args.confirm_quenya_alcarin:
                raise ValueError("Confirm Quenya mode and Alcarin font with --confirm-quenya-alcarin.")
            if not args.lrelease:
                raise ValueError("Run with the GUI's Python environment or supply --lrelease.")
            build_catalogue(args.workspace, args.translations, args.lrelease)
    except (OSError, ValueError, subprocess.CalledProcessError, ET.ParseError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
