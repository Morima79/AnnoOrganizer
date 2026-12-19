"""Verified folder partitions bypass geometry only while their inputs match."""
import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from shared.anno_island_inventory import INVENTORY_VERSIONS

from anno1800.tools import analyze_saves as maps
from test_anno1800_partial_merges import save


def membership(groups):
    return {frozenset((row['source'], row['path']) for row in saves) for _, saves in groups}


class PartitionCacheTests(unittest.TestCase):
    def setUp(self):
        self.rows = [save('early', {}, stamp=1)[0], save('latest', {}, stamp=2)[0],
                     save('other', {}, folder='Other', stamp=3)[0]]
        for row in self.rows:
            row['signature'] = [1, row['stamp'], row['stamp'], row['stamp']]
        self.region = dict(guid=180023, size=[100, 100], islands=[dict(file='old', pos=[0, 0])],
                           island_inventory=dict(version=INVENTORY_VERSIONS['anno1800'], counts={}, islands=[]))
        self.geometry = maps.geometry_signature([self.region])
        self.addCleanup(patch.stopall)
        patch.object(maps, 'ACCOUNT', Path('account')).start()
        patch.object(maps, 'ARCHIVE', Path('archive')).start()
        patch.object(maps, 'map_marker_data', return_value={}).start()
        patch.object(maps, 'save_path', side_effect=lambda row: Path(row['path'])).start()
        patch.object(maps, 'maps_for', return_value=[self.region]).start()
        self.reader = patch.object(maps, 'collect_geometries', side_effect=self.files).start()
        self.initial, records = maps.geometry_variants(copy.deepcopy(self.rows), [])
        # Exercise the actual JSON representation, including list-based setup paths.
        self.records = json.loads(json.dumps(records))
        self.reader.reset_mock()

    def files(self, rows, previous):
        return {(row['source'], row['path']): dict(source=row['source'], path=row['path'],
                signature=row['signature'], geometry=self.geometry, geometry_version=1) for row in rows}

    def test_unchanged_partition_skips_all_geometry_work_and_preserves_previews(self):
        with patch.object(maps, 'collect_geometries', side_effect=AssertionError('Geometry read')), \
             patch.object(maps, 'bucket', side_effect=AssertionError('Geometry grouping')), \
             patch.object(maps, 'merge_campaign_partials', side_effect=AssertionError('Geometry comparison')), \
             patch.object(maps, 'geometry_signature', side_effect=AssertionError('Terrain hash')), \
             patch.object(maps, 'maps_for', side_effect=AssertionError('Save read')):
            rows = copy.deepcopy(self.rows)
            groups, records = maps.geometry_variants(rows, self.records)
        self.assertEqual(membership(groups), membership(self.initial))
        self.assertTrue(all(dict(setup)[('GameSeed',)] == 7 for setup, _ in groups))
        self.assertEqual(records, self.records)
        self.assertTrue(all(row.get('geometry_group') for row in rows))
        self.assertEqual(next(r for r in records if r['path'].startswith('P/'))['path'], 'P/latest.a7s')

    def test_changed_added_moved_and_deleted_files_invalidate_entire_affected_folders(self):
        cases = {}
        rows = copy.deepcopy(self.rows); rows[0]['signature'] = [999]; cases['changed'] = rows
        rows = copy.deepcopy(self.rows); rows.append(save('added', {}, stamp=4)[0]); cases['added'] = rows
        rows = copy.deepcopy(self.rows); rows[0]['path'] = 'Moved/early.a7s'; cases['moved'] = rows
        cases['deleted'] = copy.deepcopy(self.rows[1:])
        for name, rows in cases.items():
            with self.subTest(name=name):
                self.reader.reset_mock()
                groups, _ = maps.geometry_variants(rows, self.records)
                self.reader.assert_called_once()
                fallback = self.reader.call_args.args[0]
                self.assertEqual({r['path'] for r in fallback},
                                 {r['path'] for r in rows if maps.save_folder(r)[1] != 'other'})
                self.assertEqual(set().union(*membership(groups)),
                                 {(r['source'], r['path']) for r in rows})

    def test_moving_between_existing_folders_invalidates_both(self):
        rows = copy.deepcopy(self.rows); rows[0]['path'] = 'Other/early.a7s'
        maps.geometry_variants(rows, self.records)
        self.assertEqual(len(self.reader.call_args.args[0]), 3)

    def test_new_conflicting_save_splits_variant_using_geometry(self):
        rows = copy.deepcopy(self.rows); rows.append(save('conflict', {}, stamp=4)[0])
        original = self.files
        def changed(saves, previous):
            files = original(saves, previous)
            files['Spielkonto', 'P/conflict.a7s']['geometry'] = {'180023': 'different'}
            return files
        self.reader.side_effect = changed
        groups, _ = maps.geometry_variants(rows, self.records)
        self.assertEqual(len(groups), 3)
        self.assertIn(frozenset({('Spielkonto', 'P/conflict.a7s')}), membership(groups))

    def test_legacy_incomplete_and_failed_caches_require_geometry(self):
        for change in ('legacy', 'missing_group', 'missing_file', 'duplicate', 'error', 'old_geometry'):
            with self.subTest(change=change):
                records = copy.deepcopy(self.records)
                if change == 'legacy':
                    for record in records: record.pop('partition')
                elif change == 'missing_group': records = []
                elif change == 'missing_file': records[0]['geometry_files'].pop()
                elif change == 'duplicate': records.append(copy.deepcopy(records[0]))
                elif change == 'error': records[0]['geometry_files'][0]['error'] = 'Unreadable'
                elif change == 'old_geometry': records[0]['geometry_files'][0]['geometry_version'] = 0
                self.reader.reset_mock()
                groups, _ = maps.geometry_variants(copy.deepcopy(self.rows), records)
                self.reader.assert_called_once()
                self.assertEqual(membership(groups), membership(self.initial))

    def test_history_availability_rules_and_source_roots_invalidate_cache(self):
        rows = copy.deepcopy(self.rows); rows[0].pop('history_builds')
        maps.geometry_variants(rows, self.records)
        self.assertEqual({r['path'] for r in self.reader.call_args.args[0]}, {'P/early.a7s', 'P/latest.a7s'})
        for target, value in [('PARTITION_VERSION', 99), ('ACCOUNT', Path('different-account'))]:
            self.reader.reset_mock()
            with patch.object(maps, target, value):
                maps.geometry_variants(copy.deepcopy(self.rows), self.records)
            self.assertEqual(len(self.reader.call_args.args[0]), 3)

    def test_removed_folder_does_not_resurrect_cached_saves(self):
        groups, _ = maps.geometry_variants(copy.deepcopy(self.rows[:2]), self.records)
        self.reader.assert_not_called()
        self.assertEqual(membership(groups), {frozenset((r['source'], r['path']) for r in self.rows[:2])})

    def test_malformed_jsonl_rows_rebuild_only_the_affected_partition(self):
        valid = next(record for record in self.records if record['path'].startswith('Other/'))
        broken = dict(next(record for record in self.records if record['path'].startswith('P/')),
                      geometry_files=[None])
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory).resolve() / 'anno-maps.jsonl'
            path.write_text('\n'.join((json.dumps(valid), 'null', json.dumps(broken), '{')),
                            encoding='utf-8')
            previous = maps.read_map_cache(path)
            self.assertEqual(previous, [valid])
            self.assertEqual(maps.read_map_cache(path, refresh=True), [])
        groups, records = maps.geometry_variants(copy.deepcopy(self.rows), previous)
        self.assertEqual(membership(groups), membership(self.initial))
        self.assertEqual({row['path'] for row in self.reader.call_args.args[0]}, {'P/early.a7s', 'P/latest.a7s'})
        self.assertEqual(next(record for record in records if record['path'] == valid['path'])['maps'], valid['maps'])

    def test_failed_geometry_is_not_certified_and_is_retried(self):
        def failed(rows, previous):
            files = self.files(rows, previous)
            files['Spielkonto', 'P/early.a7s'].update(geometry={}, error='Unreadable')
            return files
        with patch.object(maps, 'collect_geometries', side_effect=failed):
            _, records = maps.geometry_variants(copy.deepcopy(self.rows), [])
        self.assertTrue(all('partition' not in r for r in records if r['path'].startswith('P/')))
        maps.geometry_variants(copy.deepcopy(self.rows), records)
        self.assertEqual(len(self.reader.call_args.args[0]), 2)


if __name__ == '__main__':
    unittest.main()
