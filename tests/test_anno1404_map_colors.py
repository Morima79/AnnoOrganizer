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
    def test_neutral_trade_sites_do_not_require_settlement_or_a_road(self):
        rows = []
        def text(parents, name, value):
            rows.append((parents, name, str(value).encode(), True))
        players = ['WorldConfig', 'm_GameEngine', 'm_Players']
        text(['WorldConfig', 'm_GameEngine'], 'm_CurPlayerID', 0)
        for identity, kind, active, name in ((0, 1, 1, 'Human'), (13, 4, 1, 'Barnabas'),
                (12, 4, 1, 'Bruder Hilarius'), (23, 4, 1, 'Kaiser'), (11, 4, 0, 'Inactive')):
            text(players, 'i', '')
            for key, value in (('m_PlayerID', identity), ('m_Type', kind),
                               ('m_IsPlayerActive', active), ('m_Name', name)):
                text(players+['i'], key, value)
        base = ['WorldConfig', 'Objects', 'Handle', 'Objects']
        for guid, owner, position, third_party in ((35322, 13, (20, 30), True),
                (35322, 13, (20, 30), True), (35328, 12, (40, 50), True),
                (35343, 23, (60, 70), True), (999999, 13, (80, 90), True),
                (35330, 11, (100, 110), True), (35322, 0, (120, 130), True),
                (35328, 12, (140, 150), False)):
            text(base, 'Object', '')
            for key, value in (('m_GUID', guid), ('m_PlayerID', owner), ('islandID', 1), ('Building', '')):
                text(base+['Object'], key, value)
            if third_party:
                text(base+['Object'], 'ThirdPartyObject', '')
            rows.append((base+['Object'], 'm_Position', struct.pack('<3q', position[0]*4096, position[1]*4096, 0), False))
        with patch.object(maps, 'binary_fields', return_value=iter(rows)):
            result = maps.map_annotations(b'data', {0}, 640, 640)
        self.assertEqual(result['areas'], [])
        self.assertEqual(result['markers'], [
            dict(role='barter', name='Raubritterburg · Barnabas', position=[20, 30]),
            dict(role='barter', name='Bergkloster · Bruder Hilarius', position=[40, 50])])

    def test_projection_mirrors_rotated_world_and_keeps_expanded_corners_visible(self):
        # A half-turn followed by 45 degrees counterclockwise maps NW to east,
        # NE to south, SE to west and SW to north, then mirrors east/west.
        points = [maps.projected_position(p, 101, 101, (143, 143), (0, 0, 143, 143), (143, 143))
                  for p in ((0, 0), (100, 0), (100, 100), (0, 100), (50, 50))]
        for point, expected in zip(points, ((428.29, 499), (499, 569.71),
                                           (569.71, 499), (499, 428.29), (499, 499))):
            for actual, wanted in zip(point, expected):
                self.assertAlmostEqual(actual, wanted, places=2)
        # Rectangular worlds retain their centre after thumbnail scaling.
        self.assertEqual(maps.projected_position((99.5, 49.5), 200, 100, (214, 214), (0, 0, 214, 214), (100, 100)),
                         (499.5, 499.5))
        self.assertEqual(maps.projected_position((50, 50), 101, 101, (143, 143),
                                                (21, 21, 101, 101), (101, 101)), (499, 499))

    def test_oriental_climate_changes_land_colours_and_preserves_north_and_water(self):
        values = array('h', [0, 340, 1100, 0, 340, 1100, 340, 340])
        if sys.byteorder != 'little':
            values.byteswap()
        islands = [('north.isd', '0', '0', '3', '1', '0', '0', '0'),
                   ('south.isd', '3', '0', '5', '1', '0', '0', '1'),
                   ('overlap.isd', '6', '0', '1', '1', '0', '0', '0'),
                   ('unknown.isd', '7', '0', '1', '1', '0', '0', '')]
        image = maps.terrain_image(8, 1, memoryview(values.tobytes()), islands)
        self.assertEqual([image.getpixel((x, 0)) for x in range(8)], [
            maps.WATER_COLOR, (116, 151, 85), (85, 119, 66), maps.WATER_COLOR,
            (192, 163, 104), (177, 146, 90), (116, 151, 85), (116, 151, 85)])

    def test_only_latest_variant_images_are_rendered_and_missing_images_are_repaired(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            inputs, stage, output = root/'inputs', root/'stage', root/'output'
            for folder in (inputs, stage/'map-images', output/'map-images'):
                folder.mkdir(parents=True)
            for index, name in enumerate(('a', 'b', 'c'), 1):
                source = inputs/(name+'.sww'); source.write_bytes(name.encode())
                os.utime(source, (100*index, 100*index))
            renders, metadata_reads = [], []
            def read(path, staged, published, *, redraw=False, render=True, image_names=None):
                data = dict(content=path.stem, variant='one' if path.stem in ('a', 'b') else 'two',
                            map=None, map_variants={})
                if render:
                    renders.append(path.stem)
                    data['map'] = 'map-images/'+path.stem+'.png'
                    (staged/data['map']).write_bytes(b'image')
                else:
                    metadata_reads.append(path.stem)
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
                cache['renderer'] = maps.MAP_RENDER_VERSION - 1
                (output/maps.CACHE).write_text(json.dumps(cache), encoding='utf-8')
                renders.clear()
                maps.collect([inputs], stage, output, False)
                self.assertEqual(renders, ['b', 'c'])
                self.assertEqual(metadata_reads, ['a', 'b', 'c'])

    def test_bundled_sandbox_contains_hassan_and_three_settled_rivals(self):
        files = maps.read_archive(ROOT/'anno1404/demo/saves/Demo-03/demo-03.sww')
        game = maps.metadata_tree(files['game2.xml'])
        self.assertEqual(game.findtext('.//GameType'), '0')
        self.assertEqual(game.findtext('.//Seed'), '75658')
        players = game.findall('.//PlayerInfos/i') or game.findall('.//FactionInfos/i')
        configured = {int(p.findtext('PlayerId')) for p in players if (p.findtext('PlayerId') or '').isdigit()}
        raw = maps.unpack(files['save.sww'])
        width, height, islands, elevations = maps.read_land(raw)
        annotations = maps.map_annotations(raw, configured, width, height)
        self.assertEqual(sum(p['role'] == 'barter' for p in annotations['markers']), 7)
        self.assertIn('Raubritterburg · Barnabas', [p['name'] for p in annotations['markers']])
        self.assertIn('Bergkloster · Bruder Hilarius', [p['name'] for p in annotations['markers']])
        self.assertFalse(any('Kaiserresidenz' in p['name'] for p in annotations['markers']))
        self.assertIn(('pirate', 'Hassan ben Sahid'), [(p['role'], p['name']) for p in annotations['markers']])
        self.assertEqual({p['name'] for p in annotations['areas'] if p['owner'] != annotations['own_id']},
                         {'Leif Jorgensen', 'Hildegard von Lewenstein', 'Willem van der Mark'})
        self.assertTrue(any(p['owner'] == annotations['own_id'] for p in annotations['areas']))
        # The in-game trade-route map places Hassan in the lower-left corner.
        with tempfile.TemporaryDirectory() as directory, patch.object(maps, 'draw_markers', wraps=maps.draw_markers) as drawn:
            maps.draw_map(Path(directory)/'map.png', width, height, elevations, annotations, islands=islands)
            placed = {entry['name']: (x, y) for entry, x, y in drawn.call_args.args[1]}
            self.assertLess(placed['Hassan ben Sahid'][0], 224)
            self.assertGreater(placed['Hassan ben Sahid'][1], 856)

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
                    self.assertEqual(image.getpixel((221, 544)) == (34, 187, 85), own)
                    self.assertEqual(image.getpixel((292, 615)) == (51, 68, 221), others)
                    self.assertEqual(image.getpixel((346, 697)), (166, 50, 50))

    def test_open_sea_and_island_water_share_a_colour_without_changing_land(self):
        values = array('h', [-32768, -4097, -4096, -1, 0, 1, 339, 340, 1100, 2500, 4000])
        if sys.byteorder != 'little':
            values.byteswap()
        image = maps.terrain_image(len(values), 1, memoryview(values.tobytes()))
        expected = [maps.WATER_COLOR] * 5 + [
            (203, 183, 129), (203, 183, 129), (116, 151, 85),
            (85, 119, 66), (115, 113, 82), (161, 148, 113)]
        self.assertEqual([image.getpixel((x, 0)) for x in range(len(values))], expected)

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
