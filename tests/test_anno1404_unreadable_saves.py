"""Unreadable 1404 inputs must not hide valid saves or replace a gallery with nothing."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from anno1404.tools import analyze_saves as maps
from shared.anno_settings import Settings, output_cache_directory


ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / 'anno1404/demo/saves/Demo-01/demo-01.sww'


class UnreadableSaveTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name).resolve()
        self.source = self.root / 'saves'
        self.source.mkdir()
        self.output = self.root / 'output'
        self.settings = Settings.from_data('anno1404', self.root / 'settings.json', dict(
            version=1, game='anno1404', output=str(self.output),
            save_folders=[str(self.source)], map_style='heightmap'))
        cache = patch('shared.anno_settings.user_cache_directory',
                      side_effect=lambda game: self.root / 'cache' / game)
        cache.start()
        self.addCleanup(cache.stop)
        self.reports = self.settings.report_output
        self.cache = output_cache_directory('anno1404', 'reports', self.reports)
        self.diagnostics = self.cache / 'anno1404-errors.txt'

    def run_export(self):
        messages = StringIO()
        with redirect_stdout(messages):
            maps.run(self.settings)
        return messages.getvalue()

    def test_skips_bad_input_counts_only_readable_files_and_retries_repaired_save(self):
        good = self.source / 'valid.sww'
        bad = self.source / 'broken.sww'
        shutil.copy2(SAMPLE, good)
        bad.write_bytes(b'incomplete save')
        self.cache.mkdir(parents=True)
        (self.cache / maps.CACHE).write_text('[]', encoding='utf-8')
        messages = self.run_export()
        self.assertIn('1 nicht lesbare Spielstände übersprungen', messages)
        self.assertIn(str(bad), self.diagnostics.read_text(encoding='utf-8'))
        self.assertTrue((self.reports / 'map-gallery.html').is_file())
        self.assertNotIn('identische Kopien zusammengefasst', messages)
        cached = json.loads((self.cache / maps.CACHE).read_text(encoding='utf-8'))
        self.assertEqual(set(cached['files']), {str(good.resolve())})
        self.assertEqual(bad.read_bytes(), b'incomplete save')

        # Replacing the same filename must work without a rescan or permanent exclusion.
        bad.write_bytes(good.read_bytes())
        self.assertNotIn('übersprungen', self.run_export())
        self.assertFalse(self.diagnostics.exists())
        cached = json.loads((self.cache / maps.CACHE).read_text(encoding='utf-8'))
        self.assertEqual(set(cached['files']), {str(good.resolve()), str(bad.resolve())})

    def test_only_bad_inputs_leave_existing_deliverables_unchanged(self):
        (self.source / 'broken.sww').write_bytes(b'incomplete save')
        self.reports.mkdir(parents=True)
        originals = {'map-gallery.html': b'existing gallery', maps.XLSX: b'existing workbook'}
        for name, raw in originals.items():
            (self.reports / name).write_bytes(raw)
        with redirect_stdout(StringIO()), self.assertRaisesRegex(ValueError, 'Keine lesbaren'):
            maps.run(self.settings)
        self.assertTrue(self.diagnostics.is_file())
        self.assertEqual({p.name: p.read_bytes() for p in self.reports.iterdir()}, originals)
        self.assertFalse((self.cache / maps.CACHE).exists())

    def test_warm_export_reuses_verified_images_and_repairs_corrupted_pngs(self):
        shutil.copy2(SAMPLE, self.source / 'valid.sww')
        self.run_export()
        images = {path: path.read_bytes() for path in (self.reports / 'map-images').glob('*.png')}
        self.assertTrue(images)
        with patch.object(maps, 'read_save', side_effect=AssertionError('Save read during warm export')):
            self.run_export()
        damaged = next(iter(images))
        damaged.write_bytes(b'x' * len(images[damaged]))
        with patch.object(maps, 'read_save', wraps=maps.read_save) as reader:
            self.run_export()
            reader.assert_called_once()
        self.assertEqual({path: path.read_bytes() for path in images}, images)

    def test_report_output_failures_still_abort_instead_of_becoming_skipped_inputs(self):
        shutil.copy2(SAMPLE, self.source / 'valid.sww')
        with patch.object(maps, 'write_html', side_effect=PermissionError('locked report')), \
                redirect_stdout(StringIO()), self.assertRaisesRegex(PermissionError, 'locked report'):
            maps.run(self.settings)
        self.assertFalse((self.reports / 'map-gallery.html').exists())


if __name__ == '__main__':
    unittest.main()
