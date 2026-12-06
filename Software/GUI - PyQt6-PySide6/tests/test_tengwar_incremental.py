"""Incremental catalogue tests; no GUI or online transcription dependency."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
import xml.etree.ElementTree as ET

from tools import tengwar_catalogue as base
from tools import tengwar_incremental as inc


GLYPH = '\ue01a\ue040'
NEW_GLYPH = '\ue010\ue027'


class IncrementalTest(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name) / 'translations'
        self.folder.mkdir()
        self.workspace = Path(tmp.name) / 'export'
        self.ts = self.folder / (base.STEM + '.ts')
        self.qm = self.ts.with_suffix('.qm')
        old = base.transcription_plan([('A', 'Keep {value}', 'note'), ('A', 'Remove', '')])
        base.write_ts(old, [GLYPH] * len(old['lines']), self.ts)
        self.qm.write_bytes(b'old qm')
        self.original = self.ts.read_bytes()
        self.sources([('A', 'Keep {value}', 'note'), ('A', 'New {error}', ''),
                      ('B', 'New {error}', '')])

    def sources(self, rows):
        plan = base.transcription_plan(rows)
        base.write_ts(plan, [GLYPH] * len(plan['lines']), self.folder / 'spikeling_fr.ts')

    def export(self):
        inc.export_incremental(self.workspace, self.folder)
        (self.workspace / base.OUTPUT).write_text(NEW_GLYPH + '\n', encoding='utf-8')

    def compiler(self, args, **kwargs):
        Path(args[-1]).write_bytes(b'new qm')

    def test_exact_reuse_deduplication_and_removal(self):
        manifest, plan = inc.prepare(self.folder)
        self.assertEqual(manifest['retained_messages'], 1)
        self.assertEqual(manifest['superseded_messages'], 1)
        self.assertEqual(len(manifest['pending_messages']), 2)
        self.assertEqual(plan['lines'], ['New'])
        self.export()
        with patch.object(inc.subprocess, 'run', side_effect=self.compiler):
            inc.build_incremental(self.workspace, self.folder, 'lrelease')
        targets = inc.read_existing(self.ts.read_bytes())
        self.assertEqual(targets, {('A', 'Keep {value}', 'note'): GLYPH + ' {value}',
                                   ('A', 'New {error}', ''): NEW_GLYPH + ' {error}',
                                   ('B', 'New {error}', ''): NEW_GLYPH + ' {error}'})
        self.assertEqual(self.qm.read_bytes(), b'new qm')
        self.assertEqual(inc.prepare(self.folder)[0]['lines'], [])

    def test_disambiguation_changes_are_not_reused(self):
        self.sources([('A', 'Keep {value}', 'different')])
        self.assertEqual(inc.prepare(self.folder)[0]['retained_messages'], 0)

    def test_stale_source_or_baseline_rejected(self):
        self.export()
        self.ts.write_bytes(self.original + b'\n')
        with self.assertRaisesRegex(ValueError, 'Baseline or source'):
            inc.validate_incremental(self.workspace, self.folder)
        self.ts.write_bytes(self.original)
        self.sources([('A', 'Changed', '')])
        with self.assertRaisesRegex(ValueError, 'Baseline or source'):
            inc.validate_incremental(self.workspace, self.folder)

    def test_edited_input_rejected(self):
        self.export()
        (self.workspace / base.INPUT).write_text('Changed\n', encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'input was edited'):
            inc.validate_incremental(self.workspace, self.folder)

    def test_invalid_transcription_rejected(self):
        self.export()
        (self.workspace / base.OUTPUT).write_text('English\n', encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'Alcarin'):
            inc.validate_incremental(self.workspace, self.folder)

    def test_compile_failure_preserves_catalogues(self):
        self.export()
        with patch.object(inc.subprocess, 'run', side_effect=subprocess.CalledProcessError(1, 'lrelease')):
            with self.assertRaises(subprocess.CalledProcessError):
                inc.build_incremental(self.workspace, self.folder, 'lrelease')
        self.assertEqual(self.ts.read_bytes(), self.original)
        self.assertEqual(self.qm.read_bytes(), b'old qm')

    def test_existing_workspace_not_overwritten(self):
        self.export()
        with self.assertRaisesRegex(ValueError, 'fresh workspace'):
            inc.export_incremental(self.workspace, self.folder)
        self.assertEqual((self.workspace / base.OUTPUT).read_text(encoding='utf-8'), NEW_GLYPH + '\n')

    def test_empty_delta_needs_no_transcription(self):
        self.sources([('A', 'Keep {value}', 'note')])
        inc.export_incremental(self.workspace, self.folder)
        plan, rendered = inc.validate_incremental(self.workspace, self.folder)
        self.assertEqual(rendered, [])
        self.assertEqual(len(plan['messages']), 1)

    def test_unfinished_translation_not_reused(self):
        root = ET.fromstring(self.original)
        root.find('.//translation').set('type', 'unfinished')
        self.ts.write_bytes(ET.tostring(root, encoding='utf-8'))
        self.assertEqual(inc.prepare(self.folder)[0]['retained_messages'], 0)

    def test_duplicate_active_keys_rejected(self):
        root = ET.fromstring(self.original)
        context = root.find('context')
        context.append(context.find('message'))
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            inc.read_existing(ET.tostring(root, encoding='utf-8'))

    def test_missing_compiler_output_preserves_catalogues(self):
        self.export()
        with patch.object(inc.subprocess, 'run'):
            with self.assertRaisesRegex(ValueError, 'nonempty QM'):
                inc.build_incremental(self.workspace, self.folder, 'lrelease')
        self.assertEqual(self.ts.read_bytes(), self.original)
        self.assertEqual(self.qm.read_bytes(), b'old qm')

    def test_qm_publication_failure_restores_ts(self):
        self.export()
        replace = Path.replace

        def fail_qm(source, target):
            if target == self.qm:
                raise PermissionError('simulated locked QM')
            return replace(source, target)

        with patch.object(inc.subprocess, 'run', side_effect=self.compiler), patch.object(Path, 'replace', fail_qm):
            with self.assertRaises(PermissionError):
                inc.build_incremental(self.workspace, self.folder, 'lrelease')
        self.assertEqual(self.ts.read_bytes(), self.original)
        self.assertEqual(self.qm.read_bytes(), b'old qm')
