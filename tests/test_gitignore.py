"""Keep private files ignored while the approved public demos remain includable."""
from pathlib import Path
import subprocess
import unittest


ROOT = Path(__file__).resolve().parents[1]


class GitIgnoreTests(unittest.TestCase):
    def test_central_rules_protect_all_games_without_hiding_public_demos(self):
        private = ['settings.json', 'dist/package.zip', '.venv/cache.pyc']
        for game, suffix in (('anno117', 'a8s'), ('anno1800', 'a7s'), ('anno1404', 'sww')):
            private.extend(game + '/' + path for path in (
                'settings.json', 'settings.personal.local.json', 'local-data/map-gallery.html',
                'reports/map-gallery.html', 'logs/run.log', 'backups/save.zip',
                'accounts/Personal/Save.' + suffix, 'private/Save.' + suffix,
                'stamps/Private/Stamp', 'game/config.rda', 'tools/__pycache__/module.pyc',
                'Auswertung/result.html', 'Protokolle/run.log'))
        public = subprocess.check_output(
            ['git', 'ls-files', '-z', '--', 'anno117/demo', 'anno1800/demo', 'anno1404/demo', 'site'],
            cwd=ROOT).decode('utf-8').rstrip('\0').split('\0')
        self.assertTrue(public)
        candidates = private + public
        result = subprocess.run(['git', 'check-ignore', '--no-index', '--stdin', '-z'], cwd=ROOT,
                                input=('\0'.join(candidates) + '\0').encode('utf-8'),
                                capture_output=True, check=True)
        ignored = set(result.stdout.decode('utf-8').rstrip('\0').split('\0'))
        self.assertEqual(ignored, set(private))
