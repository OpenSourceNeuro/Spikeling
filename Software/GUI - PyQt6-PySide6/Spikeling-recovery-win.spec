# -*- mode: python ; coding: utf-8 -*-
# Build independently of the scientific GUI and distribute as a separate asset.
import os
import sys
from runpy import run_path

if sys.platform != 'win32':
    raise SystemExit('Build Spikeling-Recovery on Windows with the pinned build environment.')

root = os.path.abspath(SPECPATH)
contract = run_path(os.path.join(root, 'tools', 'frozen_contract.py'))
required = contract['required_modules'](root, recovery=True)
analysis = Analysis(
    [os.path.join(root, 'Recovery.py')],
    pathex=[root], binaries=[],
    datas=contract['first_party_notice_datas'](root),
    hiddenimports=required,
    hookspath=[], runtime_hooks=[],
    excludes=list(contract['RECOVERY_EXCLUDES']),
    noarchive=False,
)
contract['verify_collection'](analysis, required, recovery=True)
contract['record_redistribution_inventory'](analysis, root, 'recovery-windows')

pyz = PYZ(analysis.pure)
exe = EXE(pyz, analysis.scripts, analysis.binaries, analysis.datas, [],
          name='Spikeling-Recovery', debug=False, strip=False, upx=False,
          console=True)
