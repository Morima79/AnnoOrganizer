"""Exercise the Windows batch entry points without package downloads."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import sysconfig
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
GAMES = ('anno117', 'anno1800', 'anno1404')


@unittest.skipUnless(os.name == 'nt', 'Windows batch entry points')
class BatchStartTests(unittest.TestCase):
    def test_shared_environment_preserves_game_config_paths_and_exit_codes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve() / 'Application source'
            root.mkdir()
            for name in ('Launch.cmd', 'launch.py'):
                shutil.copy2(ROOT / name, root / name)
            shutil.copytree(ROOT / 'shared', root / 'shared', ignore=shutil.ignore_patterns('__pycache__'))
            for game in GAMES:
                (root / game).mkdir()
                for name in ('Launch.cmd', 'launch.py', 'settings.example.json'):
                    shutil.copy2(ROOT / game / name, root / game / name)
            subprocess.run([sys.executable, '-m', 'venv', '--without-pip', str(root / '.venv')], check=True,
                           capture_output=True)
            env = dict(os.environ, PYTHONPATH=sysconfig.get_path('purelib'), ANNOORGANIZER_LAUNCH_GAME='')

            def run(entry, arguments):
                return subprocess.run('"' + str(entry) + '" ' + arguments, shell=True, cwd=directory,
                                      env=env, capture_output=True, text=True, encoding='utf-8', timeout=60)

            result = run(root / 'Launch.cmd', '--init-settings')
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            for game in GAMES:
                self.assertTrue((root / game / 'settings.json').is_file())
                result = run(root / game / 'Launch.cmd', '--init-settings --config "custom config.json"')
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertTrue((root / game / 'custom config.json').is_file())
                self.assertFalse((root / game / '.venv').exists())
                result = run(root / game / 'Launch.cmd', '--action invalid')
                self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
