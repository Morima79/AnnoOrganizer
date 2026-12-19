"""Account and archive save discovery for the modern Anno games."""
from datetime import timezone
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]


class AccountSaveScanTests(unittest.TestCase):
    def test_117_falls_back_after_a_map_read_error_and_retries_the_failed_save(self):
        from anno117.tools import analyze_saves as module
        from shared.anno_island_inventory import INVENTORY_VERSIONS

        account = ROOT / 'anno117/demo/saves'
        older, newer = 'Demo-01/demo-01.a8s', 'Demo-02/demo-02.a8s'
        metadata = dict(setup={}, seed=123, stamp=100, play=2000, campaign_id=11, signature=[1])
        saves = {older: metadata, newer: dict(metadata, stamp=101, signature=[2])}
        region = dict(size=[10, 10], island_inventory={'version': INVENTORY_VERSIONS['anno117']})
        writer = Mock()
        writer.render_cached.return_value = {'label': 'Demo'}
        with patch.object(module, 'maps_for', side_effect=[ValueError('broken map'), [region]]) as maps, \
                patch.object(sys, 'stderr') as diagnostics:
            rows, cache = module.prepare(saves, account, writer, timezone.utc, {})
            self.assertEqual([call.args[0] for call in maps.call_args_list], [account / newer, account / older])
            self.assertEqual(rows[0]['source'], older)
            self.assertEqual(rows[0]['generated'], [region])
            self.assertNotIn(newer, cache)
            self.assertIn('broken map', ''.join(call.args[0] for call in diagnostics.write.call_args_list))
            maps.reset_mock()
            maps.side_effect = [[region]]
            rows, cache = module.prepare(saves, account, writer, timezone.utc, cache)
            maps.assert_called_once_with(account / newer)
            self.assertEqual(rows[0]['source'], newer)
            self.assertIn(newer, cache)

    def test_117_recovers_from_invalid_scan_and_geometry_caches(self):
        from anno117.tools import analyze_saves as module

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            account = root / 'account'
            account.mkdir()
            save = account / 'game.a8s'
            save.touch()
            cache = root / 'scan.json'
            metadata = dict(setup={}, seed=123, stamp=100, play=2000, campaign_id=11, active=True)
            with patch.object(module, 'read_save', return_value=metadata) as reader, \
                    patch.object(sys, 'stderr') as diagnostics:
                expected = module.scan(account, cache, False)
                for content in ('{', '[]', '{"game.a8s":null}', json.dumps({'game.a8s': {
                        'signature': expected['game.a8s']['signature'], 'campaign_id': 11}})):
                    with self.subTest(content=content):
                        reader.reset_mock()
                        diagnostics.reset_mock()
                        cache.write_text(content, encoding='utf-8')
                        self.assertEqual(module.scan(account, cache, False), expected)
                        reader.assert_called_once_with(save)
                        self.assertTrue(diagnostics.write.called)

                cache = root / 'maps.json'
                for content in ('{', '[]', json.dumps({'game.a8s': {
                        'signature': expected['game.a8s']['signature'], 'format': module.MAP_GEOMETRY_VERSION}})):
                    with self.subTest(content=content), patch.object(module, 'maps_for', return_value=[]) as maps:
                        diagnostics.reset_mock()
                        cache.write_text(content, encoding='utf-8')
                        previous = module.read_report_cache(cache, dict)
                        _, rebuilt = module.prepare(expected, account, None, timezone.utc, previous)
                        maps.assert_called_once_with(save)
                        self.assertEqual(rebuilt['game.a8s']['maps'], [])
                        self.assertTrue(diagnostics.write.called)

    def test_discovery_skips_overlapping_account_files_and_keeps_archive_siblings(self):
        from shared.anno_save_sources import account_and_archive_saves

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            account = root / 'account'
            account.mkdir()
            live = account / 'live.a7s'
            archived = root / 'copy.a7s'
            for file in (live, archived, root / 'ACCOUNTDATA.a7s'):
                file.touch()
            (root / 'folder.a7s').mkdir()
            self.assertEqual(list(account_and_archive_saves(account, root, '.a7s')),
                             [(account, 'Spielkonto', live), (root, 'Archiv', archived)])

    def test_1800_disabled_archive_ignores_placeholder_folder_and_previous_archive_rows(self):
        from anno1800.tools import analyze_saves as module
        from shared.anno_settings import Settings

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            account, game, output = (root / name for name in ('account', 'game', 'output'))
            for folder in (account, game, output / 'unused-archive'):
                folder.mkdir(parents=True)
            (game / 'data0.rda').touch()
            (output / 'unused-archive' / 'copy.a7s').touch()
            settings = Settings.from_data('anno1800', root / 'settings.json', {
                'game': 'anno1800', 'account': str(account), 'game_data': str(game),
                'output': str(output), 'archive': '', 'timezone': 'Europe/Zurich', 'version': 1,
            })
            with patch.multiple(module, CONFIG=None, ACCOUNT=None, ARCHIVE=None, GAME=None, ZONE_NAME=None, create=True), \
                    patch.object(module, 'members') as reader:
                module.configure(settings)
                with self.assertRaisesRegex(ValueError, 'Keine Spielstände gefunden'):
                    module.scan(root / 'scan.json')
                reader.assert_not_called()
                live = dict(source='Spielkonto', stamp=1, play_ms=2, campaign_id=3, path='save.a7s',
                            time=1.0, setup=[[['GameSeed'], 123]], signature=[1, 2, 3, 4])
                archived = dict(live, source='Archiv')
                cache = root / 'scan.json'
                cache.write_text(json.dumps([live, archived]), encoding='utf-8')
                self.assertEqual(module.cached_scan_for_render(cache, module.ARCHIVE), [live])
                self.assertEqual(module.cached_scan_for_render(cache, output), [live, archived])
                for missing in ('path', 'signature', 'setup', 'time'):
                    with self.subTest(missing=missing):
                        incomplete = {key: value for key, value in live.items() if key != missing}
                        cache.write_text(json.dumps([incomplete, archived]), encoding='utf-8')
                        with self.assertRaisesRegex(ValueError, 'Ohne --render-only starten'):
                            module.cached_scan_for_render(cache, None)

    def test_117_archive_uses_independent_cache_keys_and_map_sources(self):
        from anno117.tools import analyze_saves as module

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            accounts, archive = root / 'accounts', root / 'Save Copies'
            relative = Path('profile/Save.a8s')
            for path in (accounts / relative, archive / relative, archive / 'ACCOUNTDATA.a8s'):
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(b'fixture')

            def read_save(path):
                return dict(setup={}, seed=123, stamp=101 if path.is_relative_to(archive) else 100,
                            play=2000, campaign_id=11, active=True)

            cache = root / 'scan.json'
            with patch.object(module, 'read_save', side_effect=read_save) as reader:
                live = module.scan(accounts, cache, False)
                cache.write_text(json.dumps(live), encoding='utf-8')
                reader.reset_mock()
                combined = module.scan(accounts, cache, False, archive=archive)
                reader.assert_called_once_with(archive / relative)
            self.assertEqual(len(combined), 2)
            cache.write_text(json.dumps(combined), encoding='utf-8')
            with patch.object(module, 'read_save', side_effect=AssertionError('Expected cached save')):
                self.assertEqual(module.scan(accounts, cache, False), live)
                self.assertEqual(module.scan(accounts, cache, False, archive=accounts / 'profile'), live)
                self.assertEqual(module.scan(accounts, cache, False, archive=archive), combined)

            with patch.object(module, 'maps_for', return_value=[]) as maps:
                rows, _ = module.prepare(combined, accounts, None, timezone.utc, {}, archive=archive)
            self.assertEqual([call.args[0] for call in maps.call_args_list],
                             [archive / relative, accounts / relative])
            self.assertEqual(rows[0]['source'], str(Path('Archiv') / relative))
            self.assertEqual(rows[0]['profile_names'], ['profile', 'profile (Archiv)'])

    def test_nested_account_metadata_is_excluded_from_accounts_and_archive_roots(self):
        spec = importlib.util.spec_from_file_location('account_scan_fixture', ROOT / 'anno1800/tools/analyze_saves.py')
        module = importlib.util.module_from_spec(spec)
        with patch.object(sys, 'path', sys.path.copy()):
            spec.loader.exec_module(module)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            module.ACCOUNT, module.ARCHIVE = root / 'accounts', root / 'archive'
            files = ['accounts/accountdata.a7s', 'accounts/profile/accountdata-PC.a7s',
                     'accounts/profile/AutoSave01.a7s', 'archive/profile/ACCOUNTDATA.a7s']
            for name in files:
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(b'fixture')
            def fields(part, prefix=None):
                rows = {'setup': [(('GameSetupManager', 'GameSeed'), 123)],
                        'meta': [(('LastModTime',), 123456)],
                        'header': [(('CorporationProfile', 'ID'), 11),
                                   (('CorporationProfile', 'CorporationTime'), 1000)]}[part]
                return [row for row in rows if prefix is None or row[0][:len(prefix)] == prefix]
            with patch.object(module, 'members', return_value={
                    'gamesetup.a7s': 'setup', 'meta.a7s': 'meta', 'header.a7s': 'header'}) as members, \
                    patch.object(module, 'fields', side_effect=fields), \
                    patch.object(module, 'val', side_effect=lambda value: value):
                cache = root / 'scan.json'
                cache.write_text('[null]', encoding='utf-8')
                rows = module.scan(cache)
            self.assertEqual(len(rows), 1)
            self.assertEqual(Path(rows[0]['path']), Path('profile/AutoSave01.a7s'))
            members.assert_called_once()
            self.assertEqual(members.call_args.args[0].name, 'AutoSave01.a7s')


if __name__ == '__main__':
    unittest.main()
