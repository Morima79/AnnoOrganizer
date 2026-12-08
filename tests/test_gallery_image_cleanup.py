"""Exercise image cleanup through each game's actual exporters."""
import importlib.util
from datetime import datetime, timezone
from pathlib import Path
import shutil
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
    with patch.object(sys, 'path', sys.path.copy()):
        spec.loader.exec_module(module)
    return module


class GalleryImageCleanupTests(unittest.TestCase):
    def test_1404_new_save_filename_updates_images_without_changing_paths(self):
        module = load('anno1404', 'analyze_saves')
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with patch.dict(module.output_cache_directory.__globals__,
                            user_cache_directory=lambda game: root / 'appdata' / game):
                names = module.MapImageNames('anno1404', root / 'output')
                previous = None
                for index in (1, 2):
                    source = root / f'Save-{index}.sww'
                    shutil.copyfile(ROOT / 'anno1404/demo/saves/Demo-03/demo-03.sww', source)
                    stage = root / str(index)
                    (stage / 'map-images').mkdir(parents=True)
                    result = module.read_save(source, stage, root / 'output', image_names=names)
                    files = {p.name: p.read_bytes() for p in (stage / 'map-images').glob('*.png')}
                    self.assertEqual(len(result['map_variants']), 3)
                    if previous is not None:
                        self.assertEqual(files.keys(), previous.keys())
                        self.assertTrue(all(files[name] != previous[name] for name in files))
                    previous = files

    def test_1800_source_and_ownership_changes_keep_all_four_image_paths(self):
        module = load('anno1800', 'analyze_saves')
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            output = root / 'output'
            module.ACCOUNT = root / 'accounts'
            metadata = dict(players={'11': dict(name='Rival', color_guid='Color2')},
                            color_ids={'0': 'Color1'}, colors={'Color1': '#00ff00', 'Color2': '#ff0000'})
            previous_paths = None
            with patch.dict(module.output_cache_directory.__globals__,
                            user_cache_directory=lambda game: root / 'appdata' / game), \
                    patch.object(module, 'index_game', return_value={}), \
                    patch.object(module, 'map_marker_data', return_value=metadata):
                for index in (1, 2):
                    stage = root / str(index)
                    stage.mkdir()
                    setup = [[['GameSeed'], 7], [['SetupMapType', 'value', 'id'], 1]]
                    row = dict(campaign_id=1, stamp=index, time=index, play_ms=1000,
                               source='Spielkonto', path=f'Player/Save-{index}.a7s', setup=setup)
                    region = dict(guid=180023, size=[1000, 1000],
                                  islands=[dict(file='missing.a7m', pos=[100, 100])],
                                  ownership=dict(own_id=0, participants={
                                      '0': dict(profile='41', color_id=0), '28': dict(profile='11')},
                                      areas=[dict(owner=0, position=[100*index, 100]),
                                             dict(owner=28, position=[400, 400])]))
                    module.render_catalog([row], module.bucket([row]),
                                          [dict(id=1, path=row['path'], maps=[region])], stage,
                                          datetime.now(timezone.utc), '0:00:01', [], output=output)
                    paths = {p.name: p.read_bytes() for p in (stage / 'map-images').glob('*.png')}
                    self.assertEqual(len(paths), 4)
                    if previous_paths is not None:
                        self.assertEqual(paths.keys(), previous_paths.keys())
                        self.assertTrue(all(paths[name] != previous_paths[name] for name in paths))
                    previous_paths = paths
                    cache = module.output_cache_directory('anno1800', 'reports', output)
                    cache.mkdir(parents=True, exist_ok=True)
                    (cache / module.MapImageNames.filename).write_bytes((stage / module.MapImageNames.filename).read_bytes())

    def test_117_updated_source_and_flags_keep_the_same_image_names(self):
        module = load('anno117', 'analyze_saves')
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with patch.dict(module.output_cache_directory.__globals__,
                            user_cache_directory=lambda game: root / 'appdata' / game):
                names = module.MapImageNames('anno117', root / 'output')
                previous = None
                for index in (1, 2):
                    writer = module.Maps.__new__(module.Maps)
                    writer.assets = {}
                    writer.directory = root / str(index)
                    writer.directory.mkdir()
                    writer.image_names = names
                    writer.participant_colors = {'1': '#00ff00'}
                    region = dict(guid=3245, size=[1000, 1000], shift=[0, 0], islands=[],
                                  ownership=dict(color_guid=1, areas=[dict(position=[index*100, 100])]))
                    result = writer.render(region, 7, f'Save-{index}.a8s', ['variant', 7])
                    files = {p.name: p.read_bytes() for p in writer.directory.glob('*.png')}
                    self.assertIn('owned_path', result)
                    if previous is not None:
                        self.assertEqual(files.keys(), previous.keys())
                        self.assertTrue(all(files[name] != previous[name] for name in files))
                    previous = files

    def test_map_names_adopt_existing_files_and_survive_content_and_order_changes(self):
        module = load('anno117', 'analyze_saves')
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            output, stage = root / 'output', root / 'stage'
            stage.mkdir()
            (output / 'map-images').mkdir(parents=True)
            (output / 'map-images/legacy.png').write_bytes(b'old map')
            with patch.dict(module.output_cache_directory.__globals__,
                            user_cache_directory=lambda game: root / 'appdata' / game):
                names = module.MapImageNames('anno117', output)
                identity = [123, 'sandbox', [['MapType', [1]]], 3245]
                self.assertEqual(names.name(identity, 'legacy.png'), 'legacy.png')
                names.write(stage)
                cache = module.output_cache_directory('anno117', 'reports', output)
                cache.mkdir(parents=True)
                (cache / names.filename).write_bytes((stage / names.filename).read_bytes())
                reloaded = module.MapImageNames('anno117', output)
                # The candidate changes after a new save, renderer or catalogue number.
                self.assertEqual(reloaded.name(identity, 'new-content-and-index.png'), 'legacy.png')
                self.assertNotEqual(reloaded.name([456, 3245], 'legacy.png'), 'legacy.png')
                self.assertNotEqual(reloaded.name([123, 6627], 'legacy.png'), 'legacy.png')

    def test_stamp_thumbnail_names_preserve_existing_names_and_ignore_list_order(self):
        for game in ('anno117', 'anno1800'):
            with self.subTest(game=game), tempfile.TemporaryDirectory() as directory:
                module = load(game, 'build_stamp_gallery')
                root = Path(directory)
                thumbs = root / 'library/_thumbnails'
                old = dict(thumb='library/_thumbnails/017.jpg')
                self.assertEqual(module.stamp_thumbnail('library/Latium/Stamp.png', old, thumbs, root),
                                 thumbs / '017.jpg')
                first = module.stamp_thumbnail('library/Latium/Stamp.png', None, thumbs, root)
                module.stamp_thumbnail('library/Latium/New.png', None, thumbs, root)
                self.assertEqual(module.stamp_thumbnail('library/Latium/Stamp.png', None, thumbs, root), first)
                self.assertNotEqual(first, module.stamp_thumbnail('library/Albion/Stamp.png', None, thumbs, root))
                self.assertEqual(module.stamp_thumbnail('library/Latium/Stamp.png', dict(thumb='../outside.jpg'), thumbs, root), first)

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
                (stage / 'map-images/cached.png').write_bytes(b'cached')
                cached_stat = (output / 'map-images/cached.png').stat()
                (stage / 'map-images/new.png').write_bytes(b'new')
                (stage / 'map-images/unlinked.png').write_bytes(b'unlinked intermediate')
                # Populate the expected report files without scanning private saves.
                for name in ('anno117-map-seeds.xlsx', 'anno117-scan.json', 'anno117-maps.json',
                             'anno117-statistics.json', 'report.xlsx', 'anno-scan.json',
                             'anno-maps.jsonl', 'anno1800-statistics.json', 'map-render-cache.json',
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
                workbook = root / 'separate-workbooks/custom.xlsx'
                args = (stage, output, workbook) if game == 'anno1800' else (stage, output)
                with patch.dict(module.output_cache_directory.__globals__,
                                user_cache_directory=lambda game: root / 'appdata' / game):
                    cache = module.output_cache_directory(game, 'reports', output)
                    module.publish(*args)
                self.assertTrue(list(cache.glob('*.json*')))
                self.assertTrue(all(not (output / name).exists() for name in legacy_names))
                for name in legacy_names[:-1]:
                    self.assertEqual((cache / name).read_text(), '{}')
                self.assertEqual({p.suffix for p in output.iterdir() if p.is_file()},
                                 {'.html'} if game == 'anno1800' else {'.html', '.xlsx'})
                if game == 'anno1800':
                    self.assertEqual(workbook.read_text(encoding='utf-8'), '{}')
                self.assertEqual({p.name for p in (output / 'map-images').iterdir()},
                                 {'new.png', 'cached.png'})
                self.assertFalse((output / 'backups').exists())
                self.assertEqual((output / 'map-images/cached.png').stat().st_mtime_ns, cached_stat.st_mtime_ns)
                self.assertEqual((output / 'map-images/cached.png').stat().st_ino, cached_stat.st_ino)

    def test_stamp_cleanup_deletes_generated_files_and_keeps_existing_backups(self):
        for game in ('anno117', 'anno1800'):
            with self.subTest(game=game), tempfile.TemporaryDirectory() as directory:
                module = load(game, 'build_stamp_gallery')
                output = Path(directory)
                module.CONFIG = SimpleNamespace(stamp_output=output)
                module.OUT = output / 'library'
                module.OUT.mkdir()
                for name in ('old.png', 'old.jpg', 'live.png', 'live.jpg', 'user.png'):
                    (module.OUT / name).write_bytes(b'image')
                backup = output / 'backups/gallery/existing.png'
                backup.parent.mkdir(parents=True)
                backup.write_bytes(b'backup')
                old = [{'png': 'library/old.png', 'thumb': 'library/old.jpg'},
                       {'png': 'library/live.png', 'thumb': 'library/live.jpg'}]
                self.assertEqual(module.remove_obsolete(old, old[1:], module.OUT), 2)
                self.assertFalse((module.OUT / 'old.png').exists())
                self.assertFalse((module.OUT / 'old.jpg').exists())
                for name in ('live.png', 'live.jpg', 'user.png'):
                    self.assertTrue((module.OUT / name).exists())
                self.assertEqual(list(backup.parent.iterdir()), [backup])


if __name__ == '__main__':
    unittest.main()
