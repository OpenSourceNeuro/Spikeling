"""Read first-party legal notices without GUI or network dependencies.

The notice collection is not a complete third-party compliance bundle.
Missing resources are reported explicitly rather than silently omitted.
"""

from pathlib import Path
import sys


NOTICE_FILES = (
    "LICENSE.txt",
    "LICENSES/GPL-3.0-or-later.txt",
    "LICENSES/MIT.txt",
    "LICENSING.md",
    "AUTHORS.md",
    "PROVENANCE.md",
    "THIRD_PARTY_NOTICES.md",
)

INTRODUCTION = (
    "Spikeling - software licences and attribution\n\n"
    "Spikeling's original software is distributed under "
    "GPL-3.0-or-later, subject to applicable source-specific "
    "notices. The software is provided without warranty, "
    "as described in the applicable licence.\n\n"
    "This collection contains project legal records and "
    "first-party notices. It is not a complete "
    "third-party redistribution inventory.\n\n"
    "Project source and releases:\n"
    "https://github.com/OpenSourceNeuro/Spikeling\n"
    "https://github.com/OpenSourceNeuro/Spikeling/releases\n\n"
    "Consult the corresponding release's source and "
    "redistribution information for the exact distributed build."
)


def notice_root():
    if getattr(sys, "frozen", False):
        bundle = getattr(sys, "_MEIPASS", None)

        if not bundle:
            raise OSError("Frozen legal resource root unavailable")

        return Path(bundle) / "legal"

    return Path(__file__).resolve().parents[3]


def read_notices(root=None):
    root = Path(root) if root is not None else notice_root()

    result = {}

    for relative in NOTICE_FILES:
        path = root / relative

        if not path.is_file() or path.is_symlink():
            raise OSError(
                f"Required legal notice unavailable: {relative}"
            )

        text = path.read_text(encoding="utf-8-sig")

        if not text.strip():
            raise OSError(
                f"Required legal notice is empty: {relative}"
            )

        result[relative] = text

    return result


def legal_notice_text(root=None):
    notices = read_notices(root)

    sections = [INTRODUCTION]

    for name, content in notices.items():
        sections.extend((
            "=" * 72,
            name,
            "=" * 72,
            content.rstrip(),
        ))

    return "\n\n".join(sections) + "\n"
