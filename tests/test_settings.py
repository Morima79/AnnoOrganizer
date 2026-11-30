import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from shared.anno_settings import Settings, protect_output, user_cache_directory, output_cache_directory, prune_backups
PROJECT = ROOT / 'anno117'


class ConfigurationTests(unittest.TestCase):
    def test_empty_log_path_uses_appdata_and_preserves_explicit_log_path(self):
        for value in (None, '', '   '):
            data = dict(self.data)
            if value is not None:
                data['log_output'] = value
            settings = Settings.from_data('anno117', self.config, data)
            self.assertEqual(settings.log_output,
                             output_cache_directory('anno117', 'logs', settings.output))
            self.assertFalse(settings.log_output.is_relative_to(settings.output))
        settings = Settings.from_data('anno117', self.config, dict(self.data, log_output='./custom-logs'))
        self.assertEqual(settings.log_output, self.root / 'custom-logs')

    def test_work_and_demo_outputs_are_outside_productive_output(self):
        settings = Settings.from_data('anno117', self.config, self.data)
        for path in (settings.work_output, settings.demo_output):
            self.assertFalse(path.is_relative_to(settings.output))
            self.assertFalse(path.exists())

    def test_root_output_cannot_be_empty(self):
        with self.assertRaisesRegex(ValueError, 'nicht leere'):
            Settings.from_data('anno117', self.config, dict(self.data, output=''))

    def test_retention_removes_oldest_automatic_backups_and_preserves_unrelated_files(self):
        backups = self.root / 'backups'
        backups.mkdir()
        for number in range(12):
            path = backups / f'auto-{number:02}.bak'
            path.write_bytes(b'backup')
            os.utime(path, ns=(number * 1000000000, number * 1000000000))
        unrelated = backups / 'manual.bak'
        unrelated.write_bytes(b'manual backup')
        prune_backups(backups, r'auto-\d{2}\.bak', protected=(backups / 'auto-00.bak',))
        self.assertEqual({path.name for path in backups.iterdir()},
                         {'manual.bak', 'auto-00.bak', *(f'auto-{n:02}.bak' for n in range(3, 12))})

    def test_internal_cache_is_separate_for_each_game_kind_and_output(self):
        with patch('shared.anno_settings.user_cache_directory', side_effect=lambda game: self.root / game):
            paths = {output_cache_directory(game, kind, self.root / output)
                     for game in ('anno117', 'anno1800', 'anno1404')
                     for kind in ('reports', 'stamps') for output in ('normal', 'demo')}
            self.assertEqual(len(paths), 12)
            self.assertTrue(all(path.is_relative_to(self.root) for path in paths))
            self.assertFalse(any(path.exists() for path in paths))

    @unittest.skipUnless(os.name == 'nt', 'Windows known folders')
    def test_cache_uses_windows_local_appdata_instead_of_redirected_environment(self):
        def known_folder(window, folder, token, flags, buffer):
            self.assertEqual(folder, 28)
            buffer.value = str(self.root / 'actual-local-appdata')
            return 0

        with patch.dict(os.environ, {'LOCALAPPDATA': str(self.root / 'sandbox'), 'ANNOORGANIZER_CACHE_DIR': ''}), \
                patch('shared.anno_settings.ctypes.windll.shell32.SHGetFolderPathW', side_effect=known_folder):
            cache = user_cache_directory('anno117')
        self.assertEqual(cache, self.root / 'actual-local-appdata/AnnoOrganizer/cache/anno117')
        self.assertFalse(cache.exists())

    @unittest.skipUnless(os.name == 'nt', 'Windows known folders')
    def test_cache_does_not_fall_back_to_report_output_if_local_appdata_fails(self):
        with patch.dict(os.environ, {'ANNOORGANIZER_CACHE_DIR': ''}), \
                patch('shared.anno_settings.ctypes.windll.shell32.SHGetFolderPathW', return_value=1):
            with self.assertRaisesRegex(OSError, 'LocalAppData'):
                user_cache_directory('anno117')

    def test_cache_override_for_isolated_runs_requires_local_absolute_path(self):
        with patch.dict(os.environ, {'ANNOORGANIZER_CACHE_DIR': str(self.root / 'cache')}):
            self.assertEqual(user_cache_directory('anno117'), self.root / 'cache/anno117')
        for path in ('relative-cache', str(self.root / 'OneDrive/cache')):
            with self.subTest(path=path), patch.dict(os.environ, {'ANNOORGANIZER_CACHE_DIR': path}):
                with self.assertRaisesRegex(ValueError, 'Cache-Ordner'):
                    user_cache_directory('anno117')

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.inputs = self.root / 'inputs'
        for name in ['game', 'stamps', 'accounts']:
            (self.inputs / name).mkdir(parents=True, exist_ok=True)
        (self.inputs / 'game/config.rda').touch()
        self.config = self.root / 'settings.json'
        self.data = {'version': 1, 'game': 'anno117', 'output': './outputs/anno117',
                     'game_data': './inputs/game', 'stamps': './inputs/stamps', 'account': './inputs/accounts'}
        self.save()

    def save(self):
        self.config.write_text(json.dumps(self.data), encoding='utf-8')

    def test_current_settings_environment_variable(self):
        with patch.dict(os.environ, {'ANNOORGANIZER_SETTINGS': str(self.config)}):
            self.assertEqual(Settings('anno117').filename, self.config)

    def test_obsolete_settings_environment_variable_is_ignored(self):
        alternate = self.root / 'alternate.json'
        alternate.write_text(json.dumps(self.data), encoding='utf-8')
        with patch.dict(os.environ, {'ANNOORGANIZER_SETTINGS': '', 'ANNO' + 'TOOLS_SETTINGS': str(alternate)}), \
                patch('shared.anno_settings.PROJECT', self.root):
            default = self.root / 'anno117/settings.json'
            default.parent.mkdir()
            default.write_bytes(self.config.read_bytes())
            self.assertEqual(Settings('anno117').filename, default)

    def test_relative_paths_use_configuration_directory(self):
        config = Settings('anno117', self.config).validate('stamps')
        self.assertEqual(config.path('stamps'), (self.inputs / 'stamps').resolve())
        self.assertEqual(config.output, (self.root / 'outputs/anno117').resolve())
        self.assertFalse(config.output.exists())

    def test_external_output_directories_are_relative_to_settings(self):
        self.data.update(report_output='./Auswertung', stamp_output='./Stempel', log_output='./logs')
        self.save()
        config = Settings('anno117', self.config).validate('stamps')
        self.assertEqual(config.report_output, self.root / 'Auswertung')
        self.assertEqual(config.stamp_output, self.root / 'Stempel')
        self.assertEqual(config.log_output, self.root / 'logs')
        self.assertFalse(config.report_output.exists())

    def test_custom_output_cannot_overlap_source(self):
        for key in ('report_output', 'stamp_output', 'log_output'):
            with self.subTest(key=key):
                self.data[key] = './inputs/stamps'
                self.save()
                with self.assertRaises(ValueError):
                    Settings('anno117', self.config).validate('stamps')
                del self.data[key]

    def test_demo_keeps_custom_outputs_separate(self):
        from shared.anno_demo import demo_settings
        self.data.update(report_output='./Auswertung', stamp_output='./Stempel', log_output='./logs')
        self.save()
        config = Settings('anno117', self.config)
        demo = demo_settings(config, PROJECT)
        self.assertEqual(demo.report_output, config.demo_output / 'reports')
        self.assertEqual(demo.stamp_output, config.demo_output / 'stamps')
        self.assertEqual(demo.log_output, output_cache_directory(config.game, 'logs', config.demo_output))
        self.assertEqual(config.report_output, self.root / 'Auswertung')

    def test_stamps_do_not_require_an_account(self):
        del self.data['account']
        self.save()
        Settings('anno117', self.config).validate('stamps')
        with self.assertRaises(ValueError):
            Settings('anno117', self.config).validate('analyze')

    def test_input_output_overlap_is_rejected_in_both_directions(self):
        for output in [self.inputs, self.inputs / 'stamps', self.inputs / 'stamps/output']:
            with self.subTest(output=output), self.assertRaises(ValueError):
                protect_output(output, [self.inputs / 'stamps'])

    def test_root_container_can_include_archive_but_write_targets_cannot(self):
        archive = self.root / 'Archiv - Save-Kopien'
        archive.mkdir()
        (self.inputs / 'game/data0.rda').touch()
        data = dict(self.data, game='anno1800', output=str(self.root), archive=str(archive),
                    report_output='./Auswertung', stamp_output='./Stempel')
        settings = Settings.from_data('anno1800', self.config, data)
        settings.validate('analyze')
        settings.validate('stamps')
        for field, value in (('report_output', '.'), ('stamp_output', str(archive / 'images')),
                             ('log_output', str(archive / 'logs')), ('output', str(archive))):
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, 'überschneiden'):
                Settings.from_data('anno1800', self.config, dict(data, **{field: value})).validate('analyze')

    def test_code_output_is_rejected(self):
        for output in [PROJECT, ROOT, PROJECT / 'tools/result']:
            with self.subTest(output=output), self.assertRaises(ValueError):
                protect_output(output, [])

    def test_different_games_cannot_reuse_existing_output(self):
        output = self.root / 'outputs/anno117'
        output.mkdir(parents=True)
        (output / '.annoorganizer-game.json').write_text('{"game":"anno1800"}', encoding='utf-8')
        with self.assertRaises(ValueError):
            Settings('anno117', self.config).validate('stamps')

    def test_marker_missing_is_rejected_without_writing(self):
        (self.inputs / 'game/config.rda').unlink()
        with self.assertRaises(ValueError):
            Settings('anno117', self.config).validate('stamps')
        self.assertFalse((self.root / 'outputs').exists())

    def test_bom_supported_and_unknown_version_rejected(self):
        self.config.write_text(json.dumps(self.data), encoding='utf-8-sig')
        Settings('anno117', self.config)
        self.data['version'] = 99
        self.save()
        with self.assertRaises(ValueError):
            Settings('anno117', self.config)

    def test_home_placeholder(self):
        self.assertEqual(Settings('anno117', self.config).expand('${HOME}/test'), Path.home() / 'test')

    @unittest.skipUnless(os.name == 'nt', 'Windows starter')
    def test_check_command_does_not_create_output(self):
        result = subprocess.run([sys.executable, str(ROOT / 'launch.py'), '--game', 'anno117',
                                 '--action', 'stamps', '--check', '--config', str(self.config)],
                                cwd=self.root, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((self.root / 'outputs').exists())

    def test_create_settings_keeps_existing_file(self):
        before = self.config.read_bytes()
        result = subprocess.run([sys.executable, str(ROOT / 'launch.py'), '--game', 'anno117', '--init-settings',
                                 '--config', str(self.config)], capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.config.read_bytes(), before)


if __name__ == '__main__':
    unittest.main()
