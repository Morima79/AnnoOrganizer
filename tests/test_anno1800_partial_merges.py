"""Protect metadata-assisted partial merges and strict single-save previews."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from anno1800.tools import analyze_saves as maps
from shared.anno_file_formats import inflate
from test_save_editor import filedb_rows


def save(name, geometry, *, campaign=1, folder='P', dlc=False, builds=(10,), stamp=1):
    setup = [(('GameSeed',), 7), (('SetupMapType',), 1)]
    if dlc:
        setup.append((('ActiveDLCs', 'DLC'), 24963))
    row = dict(source='Spielkonto', path=f'{folder}/{name}.a7s', campaign_id=campaign,
               stamp=stamp, time=stamp, setup=setup, signature=[stamp], history_builds=list(builds))
    return row, dict(source=row['source'], path=row['path'], signature=row['signature'], geometry=geometry)


def group(items):
    rows = [row for row, _ in items]
    files = {(row['source'], row['path']): record for row, record in items}
    original = maps.bucket(rows, files)
    return original, maps.merge_campaign_partials(original, files)


class PartialMergeTests(unittest.TestCase):
    def test_history_disambiguates_partial_without_merging_conflicting_new_worlds(self):
        original, merged = group([
            save('partial', {'old': 'A'}, builds=()),
            save('before', {'old': 'A', 'new': 'X'}),
            save('after', {'old': 'A', 'new': 'Y'}, dlc=True)])
        self.assertEqual(len(original), 3)
        self.assertEqual(len(merged), 2)
        self.assertIn({'P/partial.a7s', 'P/before.a7s'},
                      [{r['path'] for r in rows} for _, rows in merged])

    def test_dlc_toggle_without_changed_saved_geometry_cannot_split_a_group(self):
        original, merged = group([save('before', {'old': 'A'}), save('after', {'old': 'A'}, dlc=True)])
        self.assertEqual(len(original), 1)
        self.assertEqual(merged, original)

    def test_missing_history_and_ambiguous_or_conflicting_terrain_use_geometry_fallback(self):
        for builds in ((), (10,)):
            original, merged = group([
                save('partial', {'old': 'A'}, builds=builds),
                save('x', {'old': 'A', 'new': 'X'}, builds=builds),
                save('y', {'old': 'A', 'new': 'Y'}, builds=builds)])
            self.assertEqual(len(original), 3)
            self.assertEqual(merged, original)
        original, merged = group([save('a', {'old': 'A'}), save('b', {'old': 'B'})])
        self.assertEqual(len(original), 2)
        self.assertEqual(merged, original)

    def test_other_campaigns_folders_and_disjoint_regions_are_not_joined(self):
        cases = [
            [save('a', {'old': 'A'}), save('b', {'old': 'A', 'new': 'X'}, campaign=2),
             save('c', {'old': 'A', 'new': 'Y'}, campaign=3, dlc=True)],
            [save('a', {'old': 'A'}), save('b', {'old': 'A', 'new': 'X'}, folder='Other')],
            [save('a', {'old': 'A'}), save('b', {'new': 'X'})],
            [save('a', {}), save('b', {'old': 'A'})]]
        for items in cases:
            original, merged = group(items)
            self.assertEqual(merged, original)

    def test_merged_prologue_history_keeps_previews_from_one_newest_save(self):
        old = dict(guid=180023, size=[100, 100], islands=[dict(file='old', pos=[0, 0])])
        prologue = dict(old, guid=180014)
        new = dict(guid=180025, size=[100, 100], islands=[dict(file='new', pos=[1, 2])])
        expanded = dict(new, size=[200, 200])
        regions = {'intro': [old, prologue], 'before': [old, new], 'after': [old, expanded]}
        items = [save(name, maps.geometry_signature(regions[name]), stamp=stamp, dlc=name == 'after')
                 for stamp, name in enumerate(regions, 1)]
        files = {(row['source'], row['path']): record for row, record in items}
        with patch.object(maps, 'collect_geometries', return_value=files), \
             patch.object(maps, 'map_marker_data', return_value={}), \
             patch.object(maps, 'save_path', side_effect=lambda r: Path(r['path'])), \
             patch.object(maps, 'maps_for', side_effect=lambda path, _: regions[path.stem]):
            groups, records = maps.geometry_variants([row for row, _ in items], [])
        self.assertEqual(len(groups), 2)
        merged = next(record for record in records if record['path'] == 'P/before.a7s')
        self.assertEqual({region['guid'] for region in merged['maps']}, {180023, 180025})
        self.assertIn('180014', merged['variant_geometry'])
        self.assertTrue(all(region['save_source']['path'] == 'P/before.a7s' for region in merged['maps']))

    def test_saved_builds_ignores_unknown_placeholders_and_unrelated_fields(self):
        rows = [(('CorporationProfile', 'SavegameHistory', '[]', 'Timestamp'), b'\0' * 8),
                (('CorporationProfile', 'SavegameHistory', '[]', 'Changelist'), (20).to_bytes(4, 'little')),
                (('CorporationProfile', 'SavegameHistory', '[]', 'Changelist'), (10).to_bytes(4, 'little')),
                (('CorporationProfile', 'SavegameHistory', '[]', 'Changelist'), b'\0' * 4),
                (('Other', 'Changelist'), (99).to_bytes(4, 'little'))]
        with patch.object(maps, 'fields', return_value=iter(rows[:-1])):
            self.assertEqual(maps.saved_builds(b'header'), [10, 20])
        for version in (1, 2):
            # This fixture writer starts a separate root for each supplied leaf.
            header = inflate(filedb_rows([rows[1], rows[-1]], version))
            self.assertEqual(maps.saved_builds(header), [20])
            self.assertEqual(maps.saved_builds(inflate(filedb_rows([rows[3]], version))), [])

    def test_scan_backfills_history_from_header_once_without_rescanning_cached_setup(self):
        header = inflate(filedb_rows([
            (('CorporationProfile', 'SavegameHistory', '[]', 'Changelist'), (10).to_bytes(4, 'little'))], 2))
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory); account = root/'account'; archive = root/'archive'
            (account/'P').mkdir(parents=True); archive.mkdir()
            path = account/'P/save.a7s'; path.write_bytes(b'unchanged')
            stat = path.stat(); row = save('save', {})[0]
            row.update(path=str(path.relative_to(account)),
                       signature=[stat.st_size, stat.st_mtime_ns, stat.st_ino, stat.st_ctime_ns], play_ms=1)
            row.pop('history_builds')
            cache = root/'scan.json'; cache.write_text(json.dumps([row]), encoding='utf-8')
            with patch.object(maps, 'ACCOUNT', account), patch.object(maps, 'ARCHIVE', archive), \
                 patch.object(maps, 'members', return_value=[('header.a7s', header)]) as reader:
                result = maps.scan(cache)
                reader.assert_called_once_with(path, {'header.a7s'})
                self.assertEqual(result[0]['history_builds'], [10])
                self.assertEqual(result[0]['setup'], json.loads(json.dumps(row['setup'])))
                cache.write_text(json.dumps(result), encoding='utf-8'); reader.reset_mock()
                self.assertEqual(maps.scan(cache), result)
                reader.assert_not_called()


if __name__ == '__main__':
    unittest.main()
