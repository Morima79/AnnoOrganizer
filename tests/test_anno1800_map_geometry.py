"""Map graphics must use saved island origins and local terrain bounds."""
import importlib.util
from pathlib import Path
import sys
import struct
import unittest
from unittest.mock import patch
from shared.anno_island_inventory import INVENTORY_VERSIONS


ROOT = Path(__file__).resolve().parents[1]


class IslandImageBoundsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location(
            'map1800_geometry', ROOT / 'anno1800/tools/analyze_saves.py')
        cls.exporter = importlib.util.module_from_spec(spec)
        with patch.object(sys, 'path', sys.path.copy()):
            spec.loader.exec_module(cls.exporter)

    def test_newest_save_wins_even_when_older_save_has_more_regions(self):
        m = self.exporter
        rows = [dict(source='Spielkonto', path=f'P/{n}.a7s', stamp=n, time=100-n,
                     signature=[n], setup=[]) for n in (1, 2)]
        region = dict(guid=180023, size=[100, 100], islands=[dict(file='i', pos=[0, 0])],
                      island_inventory=dict(version=INVENTORY_VERSIONS['anno1800'], counts={}, islands=[]))
        with patch.object(m, 'map_marker_data', return_value={}), \
             patch.object(m, 'save_path', side_effect=lambda r: Path(r['path'])), \
             patch.object(m, 'maps_for', side_effect=lambda p, _: [region] if p.name == '2.a7s' else [region, dict(region, guid=180025)]) as reader:
            result = m.collect_maps([(None, rows)], [])
            self.assertEqual(result[0]['path'], 'P/2.a7s')
            self.assertEqual([r['guid'] for r in result[0]['maps']], [180023])
            self.assertEqual(reader.call_count, 1)
            reader.reset_mock()
            self.assertEqual(m.collect_maps([(None, rows)], result), result)
            reader.assert_not_called()

    def test_readable_empty_save_never_falls_back_to_older_maps(self):
        m = self.exporter
        rows = [dict(source='Spielkonto', path=f'P/{n}.a7s', stamp=n, time=n, signature=[n]) for n in (2, 1)]
        with patch.object(m, 'map_marker_data', return_value={}), \
             patch.object(m, 'save_path', side_effect=lambda r: Path(r['path'])), \
             patch.object(m, 'maps_for', return_value=[]) as reader:
            result = m.collect_maps([(None, rows)], [])
            self.assertEqual(result[0]['maps'], [])
            self.assertEqual(result[0]['path'], 'P/2.a7s')
            self.assertEqual(reader.call_count, 1)
            reader.reset_mock()
            m.collect_maps([(None, rows)], result)
            reader.assert_not_called()

    def test_map_read_failure_is_retried_with_the_same_save_signature(self):
        m = self.exporter
        row = dict(source='Spielkonto', path='P/save.a7s', stamp=1, time=1, signature=[1])
        region = dict(guid=180023, size=[100, 100], islands=[dict(file='i', pos=[0, 0])])
        with patch.object(m, 'map_marker_data', return_value={}), \
                patch.object(m, 'save_path', return_value=Path(row['path'])), \
                patch.object(m, 'maps_for', side_effect=[OSError('temporary read failure'), [region]]) as reader:
            failed = m.collect_maps([(None, [row])], [])
            self.assertFalse(failed[0]['readable'])
            self.assertIn('temporary read failure', failed[0]['error'])
            recovered = m.collect_maps([(None, [row])], failed)
            self.assertTrue(recovered[0]['readable'])
            self.assertEqual([item['guid'] for item in recovered[0]['maps']], [180023])
            self.assertEqual(reader.call_count, 2)

    def test_unreadable_newest_save_falls_back_and_changed_fingerprint_is_reread(self):
        m = self.exporter
        rows = [dict(source='Spielkonto', path=f'P/{n}.a7s', stamp=n, time=n, signature=[n]) for n in (2, 1)]
        region = dict(guid=180023, size=[100, 100], islands=[dict(file='i', pos=[0, 0])])
        def read(path, _):
            if path.name == '2.a7s': raise ValueError('Unreadable')
            return [region]
        with patch.object(m, 'map_marker_data', return_value={}), \
             patch.object(m, 'save_path', side_effect=lambda r: Path(r['path'])), \
             patch.object(m, 'maps_for', side_effect=read):
            result = m.collect_maps([(None, rows)], [])
        self.assertEqual(result[0]['path'], 'P/1.a7s')
        rows[0]['signature'] = [9]
        with patch.object(m, 'map_marker_data', return_value={}), \
             patch.object(m, 'save_path', side_effect=lambda r: Path(r['path'])), \
             patch.object(m, 'maps_for', return_value=[region]) as reader:
            result = m.collect_maps([(None, rows)], result)
        self.assertEqual(result[0]['path'], 'P/2.a7s')
        self.assertEqual(reader.call_count, 1)

    def test_geometry_signature_uses_only_dimensions_islands_positions_and_rotations(self):
        m = self.exporter
        region = dict(guid=180023, size=[100, 200], islands=[
            dict(file=r'Data\Islands\A.a7m', pos=[1, 2], rotation=1),
            dict(file='data/islands/b.a7m', pos=[3, 4])], ownership=dict(own_id=0, areas=[1]),
            save_source=dict(path='Old/save.a7s'), service_objects=[1])
        import copy
        changed = copy.deepcopy(region)
        changed.update(ownership=dict(own_id=3, areas=[2]), save_source=dict(path='New/save.a7s'), service_objects=[2])
        changed['islands'].reverse()
        changed['islands'][1].update(file='data/islands/a.a7m', rotation=5)
        self.assertEqual(m.geometry_signature([region]), m.geometry_signature([changed]))
        for field, value in [('pos', [2, 2]), ('rotation', 2), ('file', 'different.a7m')]:
            altered = copy.deepcopy(region); altered['islands'][0][field] = value
            self.assertNotEqual(m.geometry_signature([region]), m.geometry_signature([altered]))
        changed['size'] = [101, 200]
        self.assertNotEqual(m.geometry_signature([region]), m.geometry_signature([changed]))

    def test_geometry_grouping_keeps_latest_save_as_the_only_image_source(self):
        m = self.exporter
        rows = [dict(source='Spielkonto', path=f'P/{name}.a7s', stamp=stamp, time=stamp,
                     signature=[stamp], campaign_id=campaign,
                     setup=[(('GameSeed',), 7), (('SetupMapType',), 1)])
                for name, stamp, campaign in [('old', 1, 1), ('latest', 3, 1), ('other', 2, 2)]]
        old = dict(guid=180023, size=[100, 100], islands=[dict(file='i', pos=[0, 0])])
        other = dict(guid=180025, size=[100, 100], islands=[dict(file='j', pos=[1, 2])])
        def read(path, _):
            return [old] if path.stem == 'latest' else [old, other]
        geometries = {(r['source'], r['path']): dict(source=r['source'], path=r['path'], signature=r['signature'],
                       geometry=m.geometry_signature(read(Path(r['path']), None))) for r in rows}
        with patch.object(m, 'map_marker_data', return_value={}), \
             patch.object(m, 'collect_geometries', return_value=geometries), \
             patch.object(m, 'save_path', side_effect=lambda r: Path(r['path'])), \
             patch.object(m, 'maps_for', side_effect=read) as reader:
            groups, maps = m.geometry_variants(rows, [])
        self.assertEqual(len(groups), 1)
        self.assertEqual(maps[0]['path'], 'P/latest.a7s')
        self.assertEqual([r['guid'] for r in maps[0]['maps']], [180023])
        self.assertEqual(set(maps[0]['variant_geometry']), {'180023', '180025'})
        self.assertEqual(reader.call_count, 1)
        self.assertEqual(len(maps[0]['geometry_files']), 3)

    def test_geometry_only_reader_matches_full_reader_without_ownership_data(self):
        path = ROOT/'anno1800/demo/saves/Demo-01/demo-01.a7s'
        full = list(self.exporter.maps_for(path))
        terrain = list(self.exporter.maps_for(path, geometry_only=True))
        self.assertEqual(self.exporter.geometry_signature(full), self.exporter.geometry_signature(terrain))
        self.assertTrue(all('ownership' not in r and 'service_objects' not in r for r in terrain))

    def test_geometry_cache_reuses_unchanged_files_and_invalidates_changed_files(self):
        import tempfile
        m = self.exporter
        region = dict(guid=180023, size=[100, 100], islands=[dict(file='i', pos=[0, 0])])
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'save.a7s'; path.write_bytes(b'first')
            def row():
                st = path.stat()
                return dict(source='Spielkonto', path='P/save.a7s',
                            signature=[st.st_size, st.st_mtime_ns, st.st_ino, st.st_ctime_ns])
            with patch.object(m, 'save_path', return_value=path), patch.object(m, 'maps_for', return_value=[region]) as reader:
                initial = m.collect_geometries([row()], [])
                previous = [dict(geometry_files=list(initial.values()))]
                reader.reset_mock()
                self.assertEqual(m.collect_geometries([row()], previous), initial)
                reader.assert_not_called()
                path.write_bytes(b'changed and longer')
                m.collect_geometries([row()], previous)
                self.assertEqual(reader.call_count, 1)

    def test_saved_participants_keep_zero_colour_and_ignore_non_profile_objects(self):
        base = ('MetaGameManager', 'MetaGameObjectManager', 'MetaObjectMap', '[]')
        header = [(('CorporationProfile', 'ParticipantID', 'id'), struct.pack('<H', 0))]
        data = [(base+('guid',), struct.pack('<I', 41)),
                (base+('MetaProfile', 'CustomCompanyColor', '[]'), b'\x01'),
                (base+('MetaProfile', 'CustomCompanyColor', '[]', 'value', 'id'), struct.pack('<H', 3)),
                (base+('guid',), struct.pack('<I', 11)),
                (base+('ParticipantID', 'id'), struct.pack('<H', 28)),
                (base+('MetaProfile', 'CustomCompanyColor', '[]'), b'\x01'),
                (base+('MetaProfile', 'CustomCompanyColor', '[]', 'value', 'id'), struct.pack('<H', 0)),
                (base+('guid',), struct.pack('<I', 100471)),
                (base+('ParticipantID', 'id'), struct.pack('<H', 28))]
        with patch.object(self.exporter, 'fields', side_effect=lambda raw, **kwargs: iter(header if raw == b'header' else data)):
            self.assertEqual(self.exporter.saved_participants(b'header', b'data'), dict(own_id=0, participants={
                '0': dict(profile='41', color_id=3), '28': dict(profile='11', color_id=0)}))

    def test_disabled_custom_colour_uses_each_profile_default(self):
        base = ('MetaGameManager', 'MetaGameObjectManager', 'MetaObjectMap', '[]')
        data = []
        for guid, participant in ((7, 11), (31, 12)):
            data.extend([(base+('guid',), struct.pack('<I', guid)),
                         (base+('ParticipantID', 'id'), struct.pack('<H', participant)),
                         (base+('MetaProfile', 'CustomCompanyColor', '[]'), b'\x00'),
                         (base+('MetaProfile', 'CustomCompanyColor', '[]', 'value', 'id'), b'\x00\x00')])
        with patch.object(self.exporter, 'fields', return_value=iter(data)):
            saved = self.exporter.saved_participants(b'', b'data')['participants']
        metadata = dict(players={'7': dict(color_guid='Color2'), '31': dict(color_guid='Color3')},
                        color_ids={'0': 'Color1'},
                        colors={'Color1': '#000000', 'Color2': '#ff0000', 'Color3': '#00ff00'})
        self.assertIsNone(saved['11']['color_id'])
        self.assertEqual(self.exporter.participant_color(saved['11'], metadata), '#ff0000')
        self.assertEqual(self.exporter.participant_color(saved['12'], metadata), '#00ff00')

    def test_demo_ownership_contains_human_and_settled_rivals(self):
        regions = list(self.exporter.maps_for(ROOT/'anno1800/demo/saves/Demo-01/demo-01.a7s'))
        ownership = regions[0]['ownership']
        self.assertEqual(ownership['own_id'], 0)
        self.assertEqual(ownership['participants']['0']['color_id'], 3)
        self.assertEqual({a['owner'] for a in ownership['areas']} & {0, 28, 30, 32}, {0, 28, 30, 32})
        self.assertTrue(all(len(a['position']) == 2 for a in ownership['areas']))

    def test_sparse_colour_ids_are_not_interpreted_as_palette_positions(self):
        metadata = dict(color_ids={'3': 'Color4', '17': 'Color14'},
                        colors={'Color4': '#006400', 'Color14': '#f57c00'})
        self.assertEqual(self.exporter.participant_color(dict(color_id=17), metadata), '#f57c00')
        self.assertEqual(self.exporter.participant_color(dict(color_id=3), metadata), '#006400')
        self.assertIsNone(self.exporter.participant_color(dict(color_id=99), metadata))

    def test_shared_player_island_keeps_trader_harbour_and_workshop_as_separate_sites(self):
        base = ('GameSessionManager', 'AreaInfo', '[]')
        entries = [(base, struct.pack('<I', 17)), (base+('Owner', 'id'), struct.pack('<H', 0))]
        obj = ('GameSessionManager', 'AreaManagers', 'AreaManager_17', 'AreaObjectManager', 'GameObject', 'objects', '[]')
        for guid, owner, component, position in [(100, 0, 'Residence7', (100, 0, 200)),
                (119409, 97, 'Warehouse', (300, 0, 400)), (100684, 93, None, (500, 0, 600))]:
            entries.extend([(obj+('guid',), struct.pack('<I', guid)),
                            (obj+('ParticipantID', 'id'), struct.pack('<H', owner)),
                            (obj+('Position',), struct.pack('<3f', *position))])
            if component:
                entries.append((obj+(component, 'State'), b'\x01'))
        with patch.object(self.exporter, 'fields', return_value=iter(entries)):
            areas, services = self.exporter.session_sites(b'data', {100684})
        self.assertEqual(areas, [dict(area=17, owner=0, position=[100, 200])])
        self.assertEqual([(s['owner'], s['kind']) for s in services], [(97, 'harbor'), (93, 'crafter')])

    def test_trader_harbour_takes_precedence_over_its_workshop(self):
        identity = dict(role='trader', name='Alter Nate')
        metadata = dict(npcs={'77': identity})
        region = dict(ownership=dict(participants={'20': dict(profile='77')}), service_objects=[
            dict(owner=20, guid=100684, kind='crafter', position=[500, 600]),
            dict(owner=20, guid=101117, kind='harbor', position=[300, 400]),
            dict(owner=0, guid=101117, kind='harbor', position=[100, 200])])
        self.assertEqual(self.exporter.service_markers(region, metadata), [(identity, [300, 400])])

    def test_continents_reach_the_upper_right_corner_in_the_reported_save(self):
        # Crown Falls and Manola use 768-tile terrain and 64-tile image margins.
        for origin, rotation, session_size in [(1152, 1, 1920), (1472, 0, 2240)]:
            with self.subTest(origin=origin):
                left, bottom, width, height = self.exporter.island_image_bounds(
                    (origin, origin), rotation, (768, 768),
                    (0, 0, 768, 768), (1792, 1792))
                self.assertEqual((left + 64, bottom + 64), (origin, origin))
                self.assertEqual((left + width - 64, bottom + height - 64),
                                 (session_size, session_size))

    def test_asymmetric_active_rect_rotates_inside_the_terrain_bounds(self):
        expected = [(148, 196, 100, 80), (344, 248, 80, 100),
                    (252, 444, 100, 80), (96, 352, 80, 100)]
        for rotation, bounds in enumerate(expected):
            with self.subTest(rotation=rotation):
                self.assertEqual(self.exporter.island_image_bounds(
                    (100, 200), rotation, (300, 320),
                    (64, 16, 132, 56), (200, 160)), bounds)

    def test_regular_island_keeps_the_active_rect_offset_and_image_padding(self):
        self.assertEqual(self.exporter.island_image_bounds(
            (1272, 544), 0, (320, 320), (8, 0, 320, 320), (880, 896)),
            (1216, 480, 440, 448))

    def test_translucent_black_shadow_is_reduced_without_changing_terrain(self):
        from PIL import Image
        image = Image.new('RGBA', (7, 1))
        pixels = [(0, 0, 0, 0), (0, 0, 0, 128), (0, 0, 0, 253),
                  (0, 0, 0, 255), (12, 10, 8, 128),
                  (130, 160, 80, 255), (130, 160, 80, 128)]
        image.putdata(pixels)
        result = self.exporter.reduce_island_shadow(image)
        self.assertEqual(result.size, image.size)
        self.assertEqual(result.getpixel((1, 0)), (0, 0, 0, 32))
        self.assertEqual(result.getpixel((2, 0)), (0, 0, 0, 63))
        for x in (0, 3, 4, 5, 6):
            self.assertEqual(result.getpixel((x, 0)), pixels[x])
        self.assertEqual(image.getpixel((1, 0)), pixels[1])

    def test_reduced_shadow_blends_into_the_sea_without_changing_the_coast(self):
        from PIL import Image
        source = Image.new('RGBA', (2, 1))
        source.putdata([(0, 0, 0, 200), (110, 140, 70, 255)])
        sea = Image.new('RGBA', source.size, (18, 58, 76, 255))
        before = Image.alpha_composite(sea, source)
        after = Image.alpha_composite(sea, self.exporter.reduce_island_shadow(source))
        self.assertEqual(after.getpixel((1, 0)), before.getpixel((1, 0)))
        self.assertGreater(after.getpixel((0, 0))[2], before.getpixel((0, 0))[2])

    def test_enbesa_trims_all_sides_with_a_margin_around_the_saved_terrain(self):
        boxes = [(320, 328, 900, 1000), (1000, 1100, 1704, 1728)]
        view = self.exporter.island_map_view(112132, (2048, 2048), boxes)
        self.assertEqual(view, (256, 264, 1768, 1792))
        for left, bottom, right, top in boxes:
            self.assertLessEqual(view[0], left - 64)
            self.assertLessEqual(view[1], bottom - 64)
            self.assertGreaterEqual(view[2], right + 64)
            self.assertGreaterEqual(view[3], top + 64)

    def test_arctic_trims_left_and_bottom_and_keeps_mainland_edges(self):
        view = self.exporter.island_map_view(
            180045, (1920, 1920), [(336, 408, 1000, 1200), (1152, 1152, 1920, 1920)])
        self.assertEqual(view, (272, 344, 1920, 1920))

    def test_regional_views_preserve_edge_islands_and_fall_back_without_bounds(self):
        for guid in (112132, 180045):
            with self.subTest(guid=guid):
                self.assertEqual(self.exporter.island_map_view(guid, (1920, 1920), []),
                                 (0, 0, 1920, 1920))
                self.assertEqual(self.exporter.island_map_view(guid, (1920, 1920),
                                                              [(20, 24, 1900, 1900)]),
                                 (0, 0, 1920, 1920))
        self.assertEqual(self.exporter.island_map_view(180023, (2048, 2048),
                                                      [(400, 400, 1600, 1600)]),
                         (0, 0, 2048, 2048))


if __name__ == '__main__':
    unittest.main()
