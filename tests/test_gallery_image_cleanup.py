"""Exercise image cleanup through each standalone game's actual exporters."""
import importlib.util
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]


def load(game, script):
    spec = importlib.util.spec_from_file_location(
        f'cleanup_{game}_{script}', ROOT / game / 'tools' / f'{script}.py')
    module = importlib.util.module_from_spec(spec)
    with patch.object(sys, 'path', [str(ROOT / game / 'tools'), *sys.path]), patch.dict(sys.modules):
        for name in list(sys.modules):
            if name.startswith('anno_'):
                del sys.modules[name]
        spec.loader.exec_module(module)
    return module


class GalleryImageCleanupTests(unittest.TestCase):
    def test_each_map_publisher_removes_only_unlinked_pngs(self):
        for game in ('anno117', 'anno1800', 'anno1404'):
            with self.subTest(game=game), tempfile.TemporaryDirectory() as directory:
                module = load(game, 'analyze_saves')
                root = Path(directory)
                stage, output = root / 'stage', root / 'output'
                for folder in (stage / 'map-images', output / 'map-images'):
                    folder.mkdir(parents=True)
                for name in ('cached.png', 'old.png'):
                    (output / 'map-images' / name).write_bytes(b'cached')
                (stage / 'map-images/new.png').write_bytes(b'new')
                (stage / 'map-images/unlinked.png').write_bytes(b'unlinked intermediate')
                # Populate the expected report files without scanning private saves.
                for name in ('anno117-map-seeds.xlsx', 'anno117-scan.json', 'anno117-maps.json',
                             'anno117-statistics.json', 'report.xlsx', 'anno-scan.json',
                             'anno-maps.jsonl', 'anno1800-statistics.json',
                             'anno1404-map-seeds.xlsx', 'anno1404-scan.json', 'anno1404-statistics.json'):
                    (stage / name).write_text('{}', encoding='utf-8')
                if game == 'anno1404':
                    for name in (module.XLSX, module.CACHE):
                        (stage / name).write_text('{}', encoding='utf-8')
                legacy_names = {
                    'anno117': ('anno117-scan.json', 'anno117-maps.json', 'anno117-statistics.json', '.anno117-analysis.lock'),
                    'anno1800': ('anno-scan.json', 'anno-maps.jsonl', 'anno1800-statistics.json', '.anno-analysis.lock'),
                    'anno1404': ('.anno-1404-cache.json', 'anno1404-statistics.json', '.anno-1404.lock'),
                }[game]
                for name in legacy_names:
                    (output / name).write_text('old metadata')
                (stage / 'map-gallery.html').write_text(
                    '<a href="map-images/new.png" data-owned-src="map-images/cached.png">Map</a>',
                    encoding='utf-8')
                args = (stage, output, output / 'report.xlsx') if game == 'anno1800' else (stage, output)
                with patch.dict(module.output_cache_directory.__globals__,
                                user_cache_directory=lambda game: root / 'appdata' / game):
                    cache = module.output_cache_directory(game, 'reports', output)
                    module.publish(*args)
                self.assertTrue(list(cache.glob('*.json*')))
                self.assertTrue(all(not (output / name).exists() for name in legacy_names))
                for name in legacy_names[:-1]:
                    self.assertEqual((cache / name).read_text(), '{}')
                self.assertEqual({p.suffix for p in output.iterdir() if p.is_file()}, {'.html', '.xlsx'})
                self.assertEqual({p.name for p in (output / 'map-images').iterdir()},
                                 {'new.png', 'cached.png'})
                self.assertFalse((output / 'backups').exists())

    def test_stamp_cleanup_deletes_generated_files_and_keeps_existing_backups(self):
        for game in ('anno117', 'anno1800'):
            with self.subTest(game=game), tempfile.TemporaryDirectory() as directory:
                module = load(game, 'build_stamp_gallery')
                output = Path(directory)
                module.CONFIG = SimpleNamespace(stamp_output=output)
                module.OUT = output
                for name in ('old.png', 'old.jpg', 'live.png', 'live.jpg', 'user.png'):
                    (output / name).write_bytes(b'image')
                backup = output / 'backups/gallery/existing.png'
                backup.parent.mkdir(parents=True)
                backup.write_bytes(b'backup')
                old = [{'png': 'old.png', 'thumb': 'old.jpg'}, {'png': 'live.png', 'thumb': 'live.jpg'}]
                module.remove_obsolete(old, old[1:])
                self.assertFalse((output / 'old.png').exists())
                self.assertFalse((output / 'old.jpg').exists())
                for name in ('live.png', 'live.jpg', 'user.png'):
                    self.assertTrue((output / name).exists())
                self.assertEqual(list(backup.parent.iterdir()), [backup])


if __name__ == '__main__':
    unittest.main()
