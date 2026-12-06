# -*- mode: python ; coding: utf-8 -*-
import os, sys
from runpy import run_path
from PySide6 import QtCore
from PyInstaller.building.datastruct import Tree

block_cipher = None

spec_dir = os.path.abspath(SPECPATH)
contract = run_path(os.path.join(spec_dir, 'tools', 'frozen_contract.py'))
required = contract['required_modules'](spec_dir)

# Qt resolves HTTPS through a TLS backend plugin loaded at runtime. Omitting
# the 'tls' directory produces a binary where every network request fails
# with UnknownNetworkError and no further diagnostic, which is precisely the
# failure mode the update checker would hit. 'networkinformation' lets Qt
# detect offline state instead of hanging until timeout.
plugin_path = QtCore.QLibraryInfo.location(QtCore.QLibraryInfo.PluginsPath)
qt_plugins = []
for plugin_type in ['platforms', 'imageformats', 'tls', 'networkinformation']:
    src = os.path.join(plugin_path, plugin_type)
    if os.path.exists(src):
        qt_plugins.append((src, os.path.join('PySide6/Qt/plugins', plugin_type)))

# Use the macOS icon, with the Windows icon as a fallback.
icon_file = next(
    (os.path.join(spec_dir, 'resources', name)
     for name in ('Spikeling.icns', 'Spikeling.ico')
     if os.path.exists(os.path.join(spec_dir, 'resources', name))),
    None,
)

app_datas = []

app_datas.append((
    os.path.join(spec_dir, 'spikeling_gui', 'ui', 'forms', 'UI_Spikeling.ui'),
    'spikeling_gui/ui/forms',
))
translation_dir = os.path.join(spec_dir, 'translations')
if os.path.isdir(translation_dir):
    app_datas.append((translation_dir, 'translations'))

hidden_imports = required + ['PySide6.' + name for name in contract['QT_MODULES']]

a = Analysis(
    [os.path.join(spec_dir, 'Main.py')],
    pathex=[spec_dir],
    binaries=[],
    datas=qt_plugins + app_datas + contract['first_party_notice_datas'](spec_dir),
    hiddenimports=hidden_imports,
    hookspath=[],
    runtime_hooks=[],
    excludes=[
        # Spikeling exclusively uses PySide6.
        'PyQt5',
        'PyQt6',
        'PySide2',

        'PySide6.QtQml',
        'PySide6.QtQuick',
        'PySide6.QtQuickControls2',
        'PySide6.QtQmlModels',
        'PySide6.QtWebEngine',
        'PySide6.QtWebEngineCore',
        'PySide6.QtWebEngineWidgets',
        'PySide6.QtBluetooth',
        'PySide6.QtLocation',
        'PySide6.QtPositioning',
        'PySide6.QtMultimedia',
        'PySide6.QtMultimediaWidgets',
        'PySide6.QtSensors',
        'PySide6.QtSql',
        'PySide6.QtSvg',
        'PySide6.QtUiTools',
        'PySide6.QtWebSockets',
        'PySide6.QtXml',
        'PySide6.QtXmlPatterns',
        'PySide6.QtTest',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

# Validate the complete updater and networking collection before freezing.
contract['verify_collection'](a, required)

a.datas += Tree(
    os.path.join(spec_dir, 'resources'),
    prefix='resources',
    excludes=['*.psd', '*.blend', '*.xcf', '*.ai', '.DS_Store', 'Thumbs.db'],
)

contract['record_redistribution_inventory'](a, spec_dir, 'macos')

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='Spikeling',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    noupx=True,
    runtime_tmpdir=None,
    console=False,
    icon=icon_file,
)
