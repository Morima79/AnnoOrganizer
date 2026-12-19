"""Performance shortcuts must retain grouping, details and complete image sets."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from datetime import datetime, timezone
import copy
import shutil

from anno1404.tools import analyze_saves as legacy
from anno117.tools import analyze_saves as roman
from anno1800.tools import analyze_saves as modern
from shared.anno_island_inventory import INVENTORY_VERSIONS, legacy_inventory
from shared.anno_map_render_cache import MapRenderCache


ROOT = Path(__file__).resolve().parents[1]


class MetadataTests(unittest.TestCase):
    def test_1404_projection_preserves_all_map_annotations_in_one_traversal(self):
        for save in sorted((ROOT / 'anno1404/demo/saves').rglob('*.sww')):
            raw = legacy.unpack(legacy.read_archive(save)['save.sww'])
            width, height, _, _ = legacy.read_land(raw)
            players = set(range(32))
            expected = legacy.map_annotations(raw, players, width, height)
            with patch.object(legacy, 'binary_fields', wraps=legacy.binary_fields) as reader:
                context = legacy.SaveFields(raw, annotations=True)
                actual = legacy.map_annotations(raw, players, width, height,
                                                fields_reader=context.reader('annotations'))
            self.assertEqual(actual, expected)
            self.assertEqual(reader.call_count, 1)
            self.assertTrue(context.groups['annotations'])
            self.assertFalse(legacy.SaveFields(raw, inventory=False).groups['annotations'])

    def test_117_projection_preserves_names_ownership_and_egypt_markers(self):
        from shared.anno_file_formats import members, fields
        from shared.anno_session_fields import SessionFields
        from shared.anno_island_inventory import modern_inventory
        for save in sorted((ROOT / 'anno117/demo/saves').rglob('*.a8s')):
            data = dict(members(save, {'data.a7s'}))['data.a7s']
            for path, raw in fields(data, prefix=('MetaGameManager', 'GameSessions')):
                if path[-2:] != ('SessionData', 'BinaryData'):
                    continue
                session = bytes(raw)
                context = SessionFields(session, game='anno117')
                expected = modern_inventory('anno117', session, {}, {'41': 'Player'}, own_id=41)
                with patch('shared.anno_island_details.fields', side_effect=AssertionError('Objects decoded twice')):
                    actual = modern_inventory('anno117', session, {}, {'41': 'Player'}, own_id=41,
                                              field_reader=context.reader)
                self.assertEqual(actual, expected)
                for reader in (roman.settled_areas, roman.egypt_map_markers):
                    expected = reader(session)
                    with patch.object(roman, 'fields', side_effect=AssertionError('Session decoded twice')):
                        self.assertEqual(reader(session, field_reader=context.reader), expected)

    def test_cached_dependency_encoding_preserves_existing_render_signatures(self):
        dependencies = ['Pillow', {'unicode': 'Insel ä', 'nested': [1, None, True]}]
        sign = MapRenderCache.signer(dependencies)
        for inputs in ([], [None], ['map.png', {'b': [1, 2], 'a': 'quoted " text'}]):
            self.assertEqual(sign(inputs), MapRenderCache.signature([*inputs, dependencies]))

    def test_shared_session_projection_preserves_inventory_and_object_markers(self):
        from shared.anno_file_formats import members, fields
        from shared.anno_session_fields import SessionFields
        from shared.anno_island_inventory import modern_inventory
        data = dict(members(ROOT/'anno1800/demo/saves/Demo-03/demo-03.a7s', {'data.a7s'}))['data.a7s']
        for path, raw in fields(data, prefix=('MetaGameManager', 'GameSessions')):
            if path[-2:] != ('SessionData', 'BinaryData'):
                continue
            session = bytes(raw)
            expected = modern_inventory('anno1800', session, {}, {'0': 'Player'}, own_id=0)
            sites = modern.session_sites(session, {100})
            with patch('shared.anno_session_fields.fields', wraps=fields) as reader:
                context = SessionFields(session)
            self.assertEqual(reader.call_count, 1)
            with patch('shared.anno_session_fields.fields',
                       side_effect=lambda data, **kwargs: fields(data, prefix=kwargs.get('prefix'))):
                unfiltered = SessionFields(session)
            self.assertEqual(context.rows, unfiltered.rows)
            with patch('shared.anno_island_details.fields', side_effect=AssertionError('Session decoded twice')):
                actual = modern_inventory('anno1800', session, {}, {'0': 'Player'}, own_id=0,
                                          field_reader=context.reader)
            with patch.object(modern, 'fields', side_effect=AssertionError('Objects decoded twice')):
                self.assertEqual(modern.session_sites(session, {100}, field_reader=context.reader), sites)
            self.assertEqual(actual, expected)

    def test_metadata_preserves_all_grouping_and_history_fields_without_inventory(self):
        path = ROOT/'anno1404/demo/saves/Demo-03/demo-03.sww'
        with tempfile.TemporaryDirectory() as directory:
            full = legacy.read_save(path, Path(directory), Path(directory), render=False)
            with patch('shared.anno_island_inventory.legacy_inventory', side_effect=AssertionError('Full inventory requested')):
                metadata = legacy.read_save(path, Path(directory), Path(directory), render=False, metadata_only=True)
        for key in full.keys() - {'islands', 'island_inventory'}:
            self.assertEqual(metadata[key], full[key], key)
        self.assertIsNone(metadata['island_inventory'])
        self.assertIsNone(metadata['islands'])

    def test_projected_inventory_equals_full_scan_and_decodes_only_once(self):
        path = ROOT/'anno1404/demo/saves/Demo-01/demo-01.sww'
        raw = legacy.unpack(legacy.read_archive(path)['save.sww'])
        expected = legacy_inventory(raw, legacy.binary_fields)
        with patch.object(legacy, 'binary_fields', wraps=legacy.binary_fields) as reader:
            context = legacy.SaveFields(raw)
            actual = legacy_inventory(raw, context.reader('inventory'), settlement_fields=context.reader('settlements'))
            self.assertEqual(actual, expected)
            self.assertEqual(reader.call_count, 1)

    def test_only_latest_variant_gets_full_details_and_compatible_cache_stays_warm(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            source, stage, output = (root/n for n in ('source', 'stage', 'output'))
            for folder in (source, stage, output):
                folder.mkdir()
            for name in ('a', 'b', 'c'):
                (source/(name+'.sww')).write_bytes(name.encode())
            def read(path, stage, output, **options):
                full = not options.get('metadata_only')
                if full:
                    (stage / 'map-images').mkdir(exist_ok=True)
                    (stage / 'map-images/map.png').write_bytes(b'image')
                return dict(content=path.stem, variant='shared', map='map-images/map.png' if full else None,
                            island_inventory={'version': INVENTORY_VERSIONS['anno1404']} if full else None)
            with patch.object(legacy, 'cached_report_file', return_value=output/legacy.CACHE), \
                    patch.object(legacy, 'read_save', side_effect=read) as reader:
                saves, count = legacy.collect([source], stage, output, False)
                self.assertEqual(count, 3)
                self.assertEqual(sum(c.kwargs.get('metadata_only', False) for c in reader.call_args_list), 3)
                self.assertEqual(sum(not c.kwargs.get('metadata_only', False) for c in reader.call_args_list), 1)
                (output/legacy.CACHE).write_bytes((stage/legacy.CACHE).read_bytes())
                shutil.copytree(stage / 'map-images', output / 'map-images')
                reader.reset_mock()
                self.assertEqual(legacy.collect([source], stage, output, False), (saves, count))
                reader.assert_not_called()
                with patch.dict(INVENTORY_VERSIONS, anno1404=999):
                    legacy.collect([source], stage, output, False)
                self.assertEqual(reader.call_count, 1)
                self.assertFalse(reader.call_args.kwargs.get('metadata_only', False))

    def test_117_inventory_version_does_not_invalidate_1800(self):
        row = dict(source='account', path='save.a7s', signature=[1], stamp=1, time=1)
        region = dict(size=[100, 100], islands=[dict(file='island', pos=[0, 0])],
                      island_inventory=dict(version=INVENTORY_VERSIONS['anno1800']))
        cached = [dict(row, maps=[region], format=5)]
        with patch.dict(INVENTORY_VERSIONS, anno117=999), \
                patch.object(modern, 'map_marker_data', return_value={}), \
                patch.object(modern, 'maps_for', side_effect=AssertionError('Wrong game invalidated')):
            result = modern.collect_maps([(None, [row])], cached)
        self.assertEqual(result[0]['maps'][0]['island_inventory'], region['island_inventory'])


class RenderCacheTests(unittest.TestCase):
    def test_warm_renderer_preserves_html_excel_pngs_and_projection_without_drawing(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            output = root/'output'
            setup = [[['GameSeed'], 7]]
            row = dict(campaign_id=1, stamp=1, time=1, play_ms=1000,
                       source='Spielkonto', path='Player/Save.a7s', setup=setup)
            region = dict(guid=180023, size=[1000, 1000],
                          islands=[dict(file='missing.a7m', pos=[100, 100])],
                          island_inventory=dict(version=6, counts={'buildable': 1}, free=1,
                              islands=[dict(file='missing.a7m', area=0, position=[100, 100],
                                            state='buildable', resources=[])]))
            results = []
            with patch.dict(modern.output_cache_directory.__globals__, user_cache_directory=lambda game: root/'cache'/game), \
                    patch.object(modern, 'ACCOUNT', root/'accounts'), patch.object(modern, 'GAME', None), \
                    patch.object(modern, 'index_game', return_value={}) as index, \
                    patch.object(modern, 'map_marker_data', return_value={}):
                for phase in ('cold', 'warm', 'changed'):
                    index.reset_mock()
                    stage = root/phase
                    stage.mkdir()
                    current = copy.deepcopy(region)
                    if phase == 'changed':
                        current['island_inventory']['free'] = 0
                    with patch.object(modern, 'landscape_sheet', wraps=modern.landscape_sheet) as draw:
                        excel = modern.render_catalog([row], modern.bucket([row]),
                            [dict(id=1, maps=[current])], stage,
                            datetime(2026, 12, 6, tzinfo=timezone.utc), '', [], output=output)
                    generated = {p.name: p.read_bytes() for p in (stage/'map-images').glob('*.png')}
                    if phase == 'warm':
                        self.assertEqual(generated, {})
                        from shared.anno_output_transaction import REUSED_MAP_IMAGES, verify_reused_map_images
                        from shared.anno_output_transaction import referenced_map_images
                        page = (stage/'map-gallery.html').read_text(encoding='utf-8')
                        verify_reused_map_images(stage, output, referenced_map_images(page))
                        self.assertTrue((stage / REUSED_MAP_IMAGES).is_file())
                        generated = {p.name: p.read_bytes() for p in (output/'map-images').glob('*.png')}
                    results.append((excel, current, (stage/'map-gallery.html').read_bytes(), generated))
                    self.assertEqual(draw.call_count, 0 if phase == 'warm' else 1)
                    self.assertEqual(index.call_count, 0 if phase == 'warm' else 1)
                    if phase == 'cold':
                        shutil.copytree(stage, output)
                        cache = modern.output_cache_directory('anno1800', 'reports', output)
                        cache.mkdir(parents=True)
                        shutil.copy2(stage/modern.MapImageNames.filename, cache/modern.MapImageNames.filename)
                self.assertEqual(results[0], results[1])
                self.assertNotEqual(results[1][-1], results[2][-1])

    def test_complete_sets_are_reused_but_changed_missing_or_corrupt_images_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            output, stage, cold = root/'output', root/'stage', root/'cold'
            for folder in (output, stage, cold):
                (folder/'map-images').mkdir(parents=True)
            for name in ('map.png', 'map-owned.png'):
                (cold/'map-images'/name).write_bytes(name.encode())
            with patch('shared.anno_map_render_cache.cached_report_file', return_value=output/MapRenderCache.filename):
                cache = MapRenderCache('anno1800', output, cold)
                signature = cache.signature({'counts': 3, 'renderer': 16, 'assets': 'one'})
                cache.remember(signature, ['map.png', 'map-owned.png'], dict(projection=[1, 2]))
                cache.write()
                for path in cold.rglob('*'):
                    if path.is_file():
                        (output/path.relative_to(cold)).write_bytes(path.read_bytes())
                warm = MapRenderCache('anno1800', output, stage)
                self.assertEqual(warm.restore(signature), dict(projection=[1, 2]))
                self.assertEqual(list((stage/'map-images').iterdir()), [])
                for inputs in ({'counts': 4, 'renderer': 16, 'assets': 'one'},
                               {'counts': 3, 'renderer': 17, 'assets': 'one'},
                               {'counts': 3, 'renderer': 16, 'assets': 'two'}):
                    self.assertIsNone(warm.restore(warm.signature(inputs)))
                (output/'map-images/map-owned.png').write_bytes(b'broken')
                self.assertIsNone(warm.restore(signature))
                (output/'map-images/map-owned.png').unlink()
                self.assertIsNone(warm.restore(signature))
                warm.previous[signature]['metadata']['projection'] = [999]
                self.assertIsNone(warm.restore(signature))


if __name__ == '__main__':
    unittest.main()
