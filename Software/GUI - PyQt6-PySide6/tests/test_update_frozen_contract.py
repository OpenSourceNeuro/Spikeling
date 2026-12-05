"""Build contract regressions: no Qt or PyInstaller installation required."""
from pathlib import Path
import runpy
import sys
from types import ModuleType, SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
C = runpy.run_path(str(ROOT / "tools/frozen_contract.py"))


def toc(names):
    return [(name, "fixture", "PYMODULE") for name in names]


def analysis(*, recovery=False, extension="pyd", backend="qschannelbackend.dll"):
    required = C["required_modules"](ROOT, recovery=recovery)
    binaries = [] if recovery else [f"PySide6/{m}.{extension}" for m in C["QT_MODULES"]]
    if not recovery:
        binaries.append("PySide6/Qt/plugins/tls/" + backend)
    return SimpleNamespace(pure=toc(required), binaries=toc(binaries), datas=[],
                           scripts=[], zipfiles=[], zipped_data=[]), required


def test_source_inventory_and_recovery_subset():
    gui = set(C["required_modules"](ROOT))
    recovery = set(C["required_modules"](ROOT, recovery=True))
    assert len({name for name in gui if name.startswith(C["PREFIX"])}) == 16
    assert recovery < gui
    assert C["PREFIX"] + ".health" in recovery
    assert C["PREFIX"] + ".space" in recovery
    assert C["PREFIX"] + ".service" not in recovery


@pytest.mark.parametrize("extra", ["future.py", "future/__init__.py"])
def test_unclassified_source_refused(tmp_path, extra):
    root = tmp_path / "spikeling_gui/updates"
    root.mkdir(parents=True)
    for name in C["OFFLINE"] | C["GUI_ONLY"] | {"__init__"}:
        (root / f"{name}.py").touch()
    target = root / extra
    target.parent.mkdir(exist_ok=True)
    target.touch()
    with pytest.raises(SystemExit, match="unclassified"):
        C["required_modules"](tmp_path)


@pytest.mark.parametrize("recovery", [False, True])
def test_missing_source_refused(tmp_path, recovery):
    with pytest.raises(SystemExit, match="source contract changed"):
        C["required_modules"](tmp_path, recovery=recovery)


@pytest.mark.parametrize("extension,backend", [
    ("pyd", "qschannelbackend.dll"), ("abi3.so", "libqopensslbackend.so"),
    ("abi3.so", "libqsecuretransportbackend.dylib"),
])
def test_native_collection_layouts(extension, backend):
    a, required = analysis(extension=extension, backend=backend)
    C["verify_collection"](a, required)


def test_data_collected_tls_backend():
    a, required = analysis()
    a.datas.append(a.binaries.pop())
    C["verify_collection"](a, required)


@pytest.mark.parametrize("name", sorted(C["RECOVERY_MODULES"]))
def test_missing_offline_module_refused(name):
    for recovery in (False, True):
        a, required = analysis(recovery=recovery)
        a.pure = [entry for entry in a.pure if entry[0] != name]
        with pytest.raises(SystemExit, match="Required modules not collected"):
            C["verify_collection"](a, required, recovery=recovery)


@pytest.mark.parametrize("name", sorted(C["GUI_ONLY"]))
def test_missing_gui_module_refused(name):
    a, required = analysis()
    a.pure = [entry for entry in a.pure if entry[0] != C["PREFIX"] + "." + name]
    with pytest.raises(SystemExit, match="Required modules not collected"):
        C["verify_collection"](a, required)


@pytest.mark.parametrize("name", C["QT_MODULES"])
def test_missing_qt_extension_refused(name):
    a, required = analysis()
    a.binaries = [entry for entry in a.binaries if f"/{name}." not in entry[0]]
    with pytest.raises(SystemExit, match="Missing Qt extension"):
        C["verify_collection"](a, required)


@pytest.mark.parametrize("backend", [None, "qcertonlybackend.dll", "qopensslbackend.txt"])
def test_no_usable_tls_backend_refused(backend):
    a, required = analysis()
    a.binaries.pop()
    if backend:
        a.datas.extend(toc(["PySide6/Qt/plugins/tls/" + backend]))
    with pytest.raises(SystemExit, match="No HTTPS-capable"):
        C["verify_collection"](a, required)


def test_recovery_collection():
    a, required = analysis(recovery=True)
    C["verify_collection"](a, required, recovery=True)


@pytest.mark.parametrize("section,name", [
    ("pure", "spikeling_gui.updates.service"), ("pure", "numpy.core"),
    ("binaries", "PySide6\\QtCore.pyd"), ("binaries", "numpy/core/_multiarray_umath.pyd"),
])
def test_recovery_gui_dependency_refused(section, name):
    a, required = analysis(recovery=True)
    getattr(a, section).extend(toc([name]))
    with pytest.raises(SystemExit, match="Recovery collected GUI dependencies"):
        C["verify_collection"](a, required, recovery=True)


@pytest.mark.parametrize("spec", ["Spikeling-win.spec", "Spikeling-linux.spec",
                                 "Spikeling-mac.spec", "Spikeling-recovery-win.spec"])
@pytest.mark.parametrize("missing", [False, True])
def test_spec_enforces_contract_before_exe(monkeypatch, spec, missing):
    recovery = "recovery" in spec
    a, required = analysis(recovery=recovery)
    if missing:
        a.pure = [entry for entry in a.pure if entry[0] != C["PREFIX"] + ".health"]
    qt = ModuleType("PySide6")
    qt.QtCore = SimpleNamespace(QLibraryInfo=SimpleNamespace(
        location=lambda _: str(ROOT / "nonexistent-plugins"), PluginsPath=1))
    datastruct = ModuleType("PyInstaller.building.datastruct")
    datastruct.Tree = lambda *args, **kwargs: []
    monkeypatch.setitem(sys.modules, "PySide6", qt)
    monkeypatch.setitem(sys.modules, "PyInstaller.building.datastruct", datastruct)
    if recovery:
        monkeypatch.setattr(sys, "platform", "win32")
    calls = []

    def fake_analysis(*args, **kwargs):
        assert set(required) <= set(kwargs["hiddenimports"])
        if recovery:
            assert set(C["RECOVERY_EXCLUDES"]) <= set(kwargs["excludes"])
        else:
            assert {"PySide6." + name for name in C["QT_MODULES"]} <= set(kwargs["hiddenimports"])
        calls.append("Analysis")
        return a

    def pyz(*args, **kwargs):
        calls.append("PYZ")

    def exe(*args, **kwargs):
        calls.append("EXE")

    def build():
        runpy.run_path(str(ROOT / spec), init_globals={"SPECPATH": str(ROOT),
                       "Analysis": fake_analysis, "PYZ": pyz, "EXE": exe})

    if missing:
        with pytest.raises(SystemExit, match="Required modules not collected"):
            build()
        assert calls == ["Analysis"]
    else:
        build()
        assert calls == ["Analysis", "PYZ", "EXE"]
