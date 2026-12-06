"""Build-time contract shared by all Spikeling PyInstaller specifications.

This validates collection, not runtime imports or TLS connectivity. Keep the
recovery closure independent of Qt and the scientific application.
"""
from pathlib import Path
import re

PREFIX = "spikeling_gui.updates"
OFFLINE = frozenset({"activation", "data_merge", "health", "instance", "recovery",
                     "space", "transaction", "worker"})
GUI_ONLY = frozenset({"i18n", "installer", "page", "qualification", "releases",
                      "service", "shutdown"})
RECOVERY_MODULES = frozenset({PREFIX, *(f"{PREFIX}.{name}" for name in OFFLINE)})
GUI_MODULES = RECOVERY_MODULES | frozenset(f"{PREFIX}.{name}" for name in GUI_ONLY) | {
    "spikeling_gui.appearance.theme_manager", "spikeling_gui.features.settings.page",
    "spikeling_gui.features.electrophysiology_data_analysis.page",
    "spikeling_gui.preferences", "spikeling_gui.paths", "spikeling_gui.version",
}
QT_MODULES = ("QtCore", "QtGui", "QtWidgets", "QtNetwork")
RECOVERY_EXCLUDES = ("PySide6", "PyQt5", "PyQt6", "PySide2", "numpy", "scipy",
                     "pandas", "matplotlib", "pyqtgraph", "napari", "serial", "tkinter")


def required_modules(root, *, recovery=False):
    """Reject unclassified updater source modules rather than silently omit them."""
    directory = Path(root) / "spikeling_gui" / "updates"
    actual = set()
    for path in directory.rglob("*.py"):
        parts = path.relative_to(directory).with_suffix("").parts
        if parts[-1] == "__init__":
            parts = parts[:-1]
        actual.add(".".join((PREFIX, *parts)))
    expected = RECOVERY_MODULES | {f"{PREFIX}.{name}" for name in GUI_ONLY}
    if actual != expected:
        raise SystemExit(f"[spec] Updater source contract changed: missing={sorted(expected-actual)}, "
                         f"unclassified={sorted(actual-expected)}")
    return sorted(RECOVERY_MODULES if recovery else GUI_MODULES)


def _names(toc):
    return {str(entry[0]).replace("\\", "/") for entry in toc}


def _qt_extension(names, module):
    return any(re.fullmatch(rf"PySide6/{module}(?:\.[^/]+)*\.(?:pyd|so|dylib)",
                            name, flags=re.IGNORECASE) for name in names)


def _tls_backend(names):
    # The certificate-only backend cannot establish HTTPS connections.
    return any(re.fullmatch(r"(?:lib)?q(?:openssl|schannel|securetransport)backend(?:d)?"
                            r"\.(?:dll|so|dylib)", name.rsplit("/", 1)[-1], re.IGNORECASE)
               and "/plugins/tls/" in "/" + name.casefold() for name in names)


def verify_collection(analysis, required, *, recovery=False):
    """Fail before PYZ/EXE assembly if the analysis TOCs violate the contract."""
    pure = _names(analysis.pure)
    binaries = _names(analysis.binaries)
    datas = _names(analysis.datas)
    missing = set(required) - pure
    if missing:
        raise SystemExit(f"[spec] Required modules not collected: {sorted(missing)}")
    if recovery:
        blocked = set(RECOVERY_EXCLUDES) | {f"{PREFIX}.{name}" for name in GUI_ONLY}
        # Pure module names use dots; extension modules use paths. Check both.
        unwanted = {name for name in pure | binaries
                    if any(name.replace("/", ".") == prefix or
                           name.replace("/", ".").startswith(prefix + ".") for prefix in blocked)}
        if unwanted:
            raise SystemExit(f"[spec] Recovery collected GUI dependencies: {sorted(unwanted)}")
    else:
        missing_qt = [name for name in QT_MODULES if not _qt_extension(binaries, name)]
        if missing_qt:
            raise SystemExit(f"[spec] Missing Qt extension modules: {missing_qt}")
        if not _tls_backend(binaries | datas):
            raise SystemExit("[spec] No HTTPS-capable Qt TLS backend collected")
    print(f"[spec] {'Recovery' if recovery else 'GUI'} collection contract passed")



# First-party notice resources shared by the GUI and recovery
# distributions. This is not a complete third-party notice
# inventory or a declaration of binary redistribution compliance.
FIRST_PARTY_NOTICE_FILES = (
    "LICENSE.txt",
    "LICENSES/GPL-3.0-or-later.txt",
    "LICENSES/MIT.txt",
    "LICENSING.md",
    "AUTHORS.md",
    "PROVENANCE.md",
    "THIRD_PARTY_NOTICES.md",
)


def first_party_notice_datas(root):
    """Collect project legal resources without changing the outer ZIP."""
    repo = Path(root).resolve().parents[1]
    result = []

    for relative in FIRST_PARTY_NOTICE_FILES:
        source = repo / relative

        if not source.is_file() or source.is_symlink():
            raise SystemExit(
                f"[spec] Required first-party notice missing: {relative}"
            )

        if source.stat().st_size == 0:
            raise SystemExit(
                f"[spec] Empty first-party notice: {relative}"
            )

        destination = (
            Path("legal") / Path(relative).parent
        ).as_posix()

        result.append((str(source), destination))

    return result



def record_redistribution_inventory(analysis, root, target):
    """Capture external build evidence when explicitly requested."""
    import os
    from runpy import run_path

    output = os.environ.get(
        "SPIKELING_REDISTRIBUTION_DIR"
    )

    if not output:
        return

    inventory = run_path(str(
        Path(root) / "tools" / "redistribution_inventory.py"
    ))

    inventory["capture"](
        analysis, root, target, output
    )
