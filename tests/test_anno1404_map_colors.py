"""Check uniform sea colours and refresh existing maps after renderer changes."""
from array import array
import importlib.util
import json
import os
from pathlib import Path
import sys
import struct
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('map1404_colors', ROOT / 'anno1404/tools/analyze_saves.py')
maps = importlib.util.module_from_spec(spec)
# Standalone game modules must not replace another game's settings in the suite.
with patch.object(sys, 'path', [str(ROOT / 'anno1404/tools'), *sys.path]), patch.dict(sys.modules):
    for name in list(sys.modules):
        if name.startswith('anno_'):
            del sys.modules[name]
    spec.loader.exec_module(maps)


class MapColourTests(unittest.TestCase):
    def test_only_latest_variant_images_are_rendered_and_missing_images_are_repaired(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            inputs, stage, output = root/'inputs', root/'stage', root/'output'
            for folder in (inputs, stage/'map-images', output/'map-images'):
                folder.mkdir(parents=True)
            for index, name in enumerate(('a', 'b', 'c'), 1):
                source = inputs/(name+'.sww'); source.write_bytes(name.encode())
                os.utime(source, (100*index, 100*index))
            renders = []
            def read(path, staged, published, *, redraw=False, render=True):
                data = dict(content=path.stem, variant='one' if path.stem in ('a', 'b') else 'two',
                            map=None, map_variants={})
                if render:
                    renders.append(path.stem)
                    data['map'] = 'map-images/'+path.stem+'.png'
                    (staged/data['map']).write_bytes(b'image')
                return data
            with patch.object(maps, 'read_save', side_effect=read):
                saves, count = maps.collect([inputs], stage, output, False)
                self.assertEqual(count, 3)
                self.assertEqual(len(saves), 3)
                self.assertEqual(renders, ['b', 'c'])
                for image in (stage/'map-images').glob('*.png'):
                    (output/'map-images'/image.name).write_bytes(image.read_bytes())
                cache = json.loads((stage/maps.CACHE).read_text(encoding='utf-8'))
                cache['version'] = 5
                cache['files'][str((inputs/'a.sww').resolve())]['data']['map'] = 'map-images/a.png'
                (output/maps.CACHE).write_text(json.dumps(cache), encoding='utf-8')
                renders.clear()
                maps.collect([inputs], stage, output, False)
                self.assertEqual(renders, [])
                (output/'map-images/b.png').unlink()
                maps.collect([inputs], stage, output, False)
                self.assertEqual(renders, ['b'])

    def test_bundled_sandbox_contains_hassan_and_three_settled_rivals(self):
        files = maps.read_archive(ROOT/'anno1404/demo/saves/Demo-03/demo-03.sww')
        game = maps.metadata_tree(files['game2.xml'])
        self.assertEqual(game.findtext('.//GameType'), '0')
        self.assertEqual(game.findtext('.//Seed'), '75658')
        players = game.findall('.//PlayerInfos/i') or game.findall('.//FactionInfos/i')
        configured = {int(p.findtext('PlayerId')) for p in players if (p.findtext('PlayerId') or '').isdigit()}
        raw = maps.unpack(files['save.sww'])
        width, height, _, _ = maps.read_land(raw)
        annotations = maps.map_annotations(raw, configured, width, height)
        self.assertIn(('pirate', 'Hassan ben Sahid'), [(p['role'], p['name']) for p in annotations['markers']])
        self.assertEqual({p['name'] for p in annotations['areas'] if p['owner'] != annotations['own_id']},
                         {'Leif Jorgensen', 'Hildegard von Lewenstein', 'Willem van der Mark'})
        self.assertTrue(any(p['owner'] == annotations['own_id'] for p in annotations['areas']))

    def test_saved_roles_names_colours_and_started_kontors_determine_markers(self):
        entries = []
        def text(parents, name, value):
            entries.append((parents, name, str(value).encode(), True))
        text(['WorldConfig', 'm_GameEngine'], 'm_CurPlayerID', 0)
        for player, kind, nation, name in [(0, 1, 0, 'Human'), (1, 2, 0, 'Rival'),
                (2, 3, 4, 'Hassan ben Sahid'), (3, 3, 2, 'Lord Richard Northburgh'), (4, 4, 8, 'Native')]:
            p = ['WorldConfig', 'm_GameEngine', 'm_Players']
            text(p, 'i', ''); p = p+['i']
            for key, value in [('m_IsPlayerActive', 1), ('m_PlayerID', player), ('m_Type', kind),
                               ('m_NationID', nation), ('m_Color', -7679584)]:
                text(p, key, value)
            entries.append((p, 'm_Name', name.encode('utf-16le'), False))
            text(['WorldConfig', 'm_GameEngine', 'm_WorldManager', f'Island_{player}', f'Warehouse{player}'],
                 'm_KontorModuleStarted', 1)
            p = ['WorldConfig', 'Objects', 'Handle', 'Objects']
            text(p, 'Object', ''); p = p+['Object']
            for key, value in [('m_PlayerID', player), ('islandID', player), ('Building', '')]:
                text(p, key, value)
            entries.append((p, 'm_Position', struct.pack('<3q', (100+player*40)*4096, 100*4096, 0), False))
        with patch.object(maps, 'binary_fields', return_value=iter(entries)):
            result = maps.map_annotations(b'data', {0, 1}, 640, 640)
        self.assertEqual(result['own_id'], 0)
        self.assertEqual([a['owner'] for a in result['areas']], [0, 1])
        self.assertEqual(result['areas'][1]['position'], [140, 100])
        self.assertEqual(result['areas'][1]['color'], '#8ad1a0')
        self.assertEqual([(m['role'], m['name']) for m in result['markers']],
                         [('pirate', 'Hassan ben Sahid'), ('trader', 'Lord Richard Northburgh')])

    def test_all_four_views_keep_the_same_world_size_and_neutral_markers(self):
        annotations = dict(own_id=0, areas=[dict(owner=0, position=[100, 100], color='#22bb55', name='Human'),
            dict(owner=1, position=[200, 100], color='#3344dd', name='Rival')],
            markers=[dict(role='pirate', name='Hassan ben Sahid', position=[300, 100])])
        grid = memoryview(array('h', [0]*(640*640)).tobytes())
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)/'map.png'
            maps.draw_map(target, 640, 640, grid, annotations)
            for suffix, own, others in [('', False, False), ('-owned', True, False),
                                       ('-others', False, True), ('-players', True, True)]:
                with Image.open(target.with_stem('map'+suffix)) as image:
                    self.assertEqual(image.size, (1430, 1100))
                    self.assertEqual(image.getpixel((312, 325)) == (34, 187, 85), own)
                    self.assertEqual(image.getpixel((412, 325)) == (51, 68, 221), others)
                    self.assertEqual(image.getpixel((495, 336)), (166, 50, 50))

    def test_open_sea_and_island_water_share_a_colour_without_changing_land(self):
        values = array('h', [-32768, -4097, -4096, -1, 0, 1, 339, 340, 1100, 2500, 4000])
        if sys.byteorder != 'little':
            values.byteswap()
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / 'map.png'
            maps.draw_map(target, len(values), 1, memoryview(values.tobytes()))
            with Image.open(target) as image:
                self.assertEqual(image.size, (1000, 1000))
                left, top = (1000-len(values))//2, (1000-1)//2
                self.assertEqual(image.getpixel((0, 0)), maps.WATER_COLOR)
                self.assertEqual([image.getpixel((left+x, top)) for x in range(len(values))], [maps.WATER_COLOR] * 5 + [
                    (203, 183, 129), (203, 183, 129), (116, 151, 85),
                    (85, 119, 66), (115, 113, 82), (161, 148, 113)])

    def test_old_cache_and_explicit_rescan_redraw_existing_images(self):
        source = ROOT / 'anno1404/demo/saves/Demo-03/demo-03.sww'
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            initial = root / 'initial'
            output = root / 'output'
            for folder in (initial, output):
                (folder / 'map-images').mkdir(parents=True)
            data = maps.read_save(source, initial, output)
            (output / data['map']).write_bytes(b'previously rendered map')
            stat = source.stat()
            item = dict(fingerprint=[stat.st_mtime_ns, stat.st_size], data=data)
            for version, refresh in ((4, False), (maps.CACHE_VERSION, True)):
                with self.subTest(version=version, refresh=refresh):
                    (output / maps.CACHE).write_text(json.dumps(dict(
                        version=version, files={str(source.resolve()): item})), encoding='utf-8')
                    stage = root / str(version)
                    (stage / 'map-images').mkdir(parents=True)
                    saves, count = maps.collect([source.parent], stage, output, refresh)
                    self.assertEqual(count, 1)
                    self.assertEqual(saves[0]['variant'], data['variant'])
                    with Image.open(stage / data['map']) as image:
                        self.assertEqual(image.getpixel((24, 56)), maps.WATER_COLOR)
