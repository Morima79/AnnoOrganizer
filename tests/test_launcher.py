"""Exercise game entry points and shared launcher state across all three games."""
from contextlib import redirect_stdout, redirect_stderr
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from shared import anno_launcher as launcher
from shared.anno_settings import Settings

ROOT = Path(__file__).resolve().parents[1]
GAMES = ('anno117', 'anno1800', 'anno1404')


class LauncherTests(unittest.TestCase):
    def test_entries_initialize_explicit_settings_from_another_directory_and_preserve_edits(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory).resolve()
            for game in GAMES:
                with self.subTest(game=game):
                    config = folder / (game + '.json')
                    command = [sys.executable, '-B', str(ROOT / game / 'launch.py'),
                               '--init-settings', '--config', config.name]
                    result = subprocess.run(command, cwd=folder, capture_output=True,
                                            text=True, encoding='utf-8')
                    self.assertEqual(result.returncode, 0, result.stderr)
                    data = json.loads(config.read_text(encoding='utf-8'))
                    self.assertEqual(data['game'], game)
                    data['personal_option'] = {'keep': True}
                    config.write_text(json.dumps(data), encoding='utf-8')
                    before = config.read_bytes()
                    result = subprocess.run(command, cwd=folder, capture_output=True,
                                            text=True, encoding='utf-8')
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(config.read_bytes(), before)

    def test_shared_launcher_keeps_default_configuration_roots_separate(self):
        with tempfile.TemporaryDirectory() as directory, redirect_stdout(io.StringIO()):
            for game in (*GAMES, *reversed(GAMES)):
                project = Path(directory).resolve() / game
                project.mkdir(exist_ok=True)
                example = ROOT / game / 'settings.example.json'
                (project / example.name).write_bytes(example.read_bytes())
                self.assertEqual(launcher.main(project, game, ['--init-settings']), 0)
                config = project / 'settings.json'
                self.assertEqual(json.loads(config.read_text(encoding='utf-8'))['game'], game)

    def test_menus_offer_only_supported_actions(self):
        for game in GAMES:
            with self.subTest(game=game), redirect_stdout(io.StringIO()):
                with patch('builtins.input', return_value=''):
                    self.assertEqual(launcher.choose(game), 'demo')
                with patch('builtins.input', return_value='2'):
                    self.assertEqual(launcher.choose(game), 'analyze')
                with patch('builtins.input', return_value='3'):
                    if game == 'anno1404':
                        with self.assertRaises(ValueError):
                            launcher.choose(game)
                    else:
                        self.assertEqual(launcher.choose(game), 'stamps')

    def test_installation_prompt_uses_each_games_marker_and_preserves_other_settings(self):
        with tempfile.TemporaryDirectory() as directory, redirect_stdout(io.StringIO()):
            folder = Path(directory).resolve()
            for game, marker in (('anno117', 'config.rda'), ('anno1800', 'data0.rda')):
                with self.subTest(game=game):
                    installation = folder / game / 'maindata'
                    installation.mkdir(parents=True)
                    (installation / marker).touch()
                    config = folder / (game + '.json')
                    data = dict(version=1, game=game, game_data='./missing',
                                output='./output', personal_option={'keep': True})
                    config.write_text(json.dumps(data), encoding='utf-8')
                    settings = Settings(game, config)
                    with patch('builtins.input', return_value=str(installation.parent)):
                        launcher.ensure_installation(settings, check=False)
                    self.assertEqual(settings.path('game_data'), installation)
                    saved = json.loads(config.read_text(encoding='utf-8'))
                    self.assertEqual(saved['personal_option'], data['personal_option'])
                    self.assertFalse(config.with_suffix('.json.tmp').exists())

    def test_worker_entry_points_emit_only_structured_events_for_invalid_jobs(self):
        with tempfile.TemporaryDirectory() as directory:
            for game in GAMES:
                with self.subTest(game=game):
                    result = subprocess.run([sys.executable, '-B', str(ROOT / game / 'launch.py'),
                                             '--worker', '--action', 'demo', '--config', 'missing.json'],
                                            cwd=directory, capture_output=True, text=True, encoding='utf-8')
                    self.assertEqual(result.returncode, 2, result.stderr)
                    events = [json.loads(line) for line in result.stdout.splitlines()]
                    self.assertEqual([event['type'] for event in events], ['started', 'finished'])
                    self.assertEqual(events[-1]['payload']['error_code'], 'invalid_job')
                    self.assertFalse(list(Path(directory).iterdir()))

    def test_unsupported_actions_are_rejected_before_configuration_is_created(self):
        with tempfile.TemporaryDirectory() as directory, redirect_stderr(io.StringIO()):
            for game, arguments in (('anno1404', ['--action', 'stamps']),
                                    ('anno117', ['--action', 'stamps', '--rescan'])):
                with self.subTest(game=game), self.assertRaises(SystemExit) as failure:
                    launcher.main(directory, game, arguments)
                self.assertEqual(failure.exception.code, 2)
            self.assertFalse(list(Path(directory).iterdir()))
