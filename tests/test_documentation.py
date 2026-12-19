"""Validate central documentation links and generation without game-folder copies."""
from html import unescape
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
GAMES = ('anno117', 'anno1800', 'anno1404')


class DocumentationTests(unittest.TestCase):
    def test_readmes_and_central_manuals_have_valid_local_links(self):
        pages = [*ROOT.glob('README*.md'), *(ROOT / 'docs').glob('*.md'),
                 *(ROOT / 'docs').glob('*.html')]
        for game in GAMES:
            pages.extend((ROOT / game).glob('README*.md'))
        for page in pages:
            content = re.sub(r'```.*?```', '', page.read_text(encoding='utf-8'), flags=re.S)
            targets = (re.findall(r'\[[^\]]*\]\(([^)]+)\)', content)
                       + re.findall(r'(?:href|src)=["\']([^"\']+)["\']', content))
            for target in targets:
                url = urlsplit(unescape(target.strip('<>')))
                if url.scheme or url.netloc or not url.path:
                    continue
                with self.subTest(page=page.relative_to(ROOT), target=target):
                    self.assertTrue((page.parent / unquote(url.path)).exists())

    def test_shared_resources_and_manuals_have_no_game_copies(self):
        for game in GAMES:
            with self.subTest(game=game):
                self.assertFalse(any((ROOT / game / 'tools/gallery_templates').rglob('*.*')))
                self.assertFalse((ROOT / game / 'tools/assets/annoorganizer.ico').exists())
                self.assertFalse(list((ROOT / game / 'docs').glob('*.md')))
                self.assertFalse(list((ROOT / game / 'docs').glob('*.html')))
                self.assertFalse(list((ROOT / game / 'docs/images').glob('save-manager-*.jpg')))
                self.assertTrue((ROOT / game / 'docs/images/game-logo.png').is_file())
        self.assertTrue((ROOT / 'desktop/assets/annoorganizer.ico').is_file())

    def test_generator_checks_without_writing_and_repairs_central_outputs(self):
        with tempfile.TemporaryDirectory() as directory:
            application = Path(directory).resolve()
            (application / 'scripts').mkdir()
            for name in ('sync_gallery_templates.py', 'render_user_guide.py'):
                shutil.copyfile(ROOT / 'scripts' / name, application / 'scripts' / name)
            for name in ('shared', 'templates', 'docs'):
                shutil.copytree(ROOT / name, application / name,
                                ignore=shutil.ignore_patterns('__pycache__'))
            for name in ('guide', 'save-manager-guide'):
                images = Path('site') / name / 'images'
                shutil.copytree(ROOT / images, application / images)
            guide = application / 'site/guide/index.html'
            guide.write_text('Outdated manual', encoding='utf-8')
            command = [sys.executable, '-B', str(application / 'scripts/sync_gallery_templates.py')]
            checked = subprocess.run([*command, '--check'], cwd=application,
                                     capture_output=True, text=True, encoding='utf-8')
            self.assertNotEqual(checked.returncode, 0)
            self.assertIn('Generated guides or website resources differ', checked.stderr)
            self.assertEqual(guide.read_text(encoding='utf-8'), 'Outdated manual')
            self.assertFalse((application / 'site/save-manager-guide/index.html').exists())
            generated = subprocess.run(command, cwd=application, capture_output=True,
                                       text=True, encoding='utf-8')
            self.assertEqual(generated.returncode, 0, generated.stdout + generated.stderr)
            self.assertEqual(guide.read_bytes(), (ROOT / 'site/guide/index.html').read_bytes())
            for pattern in ('user-guide-*.jpg', 'save-manager-*.jpg'):
                self.assertFalse(list((application / 'docs/images').glob(pattern)))
            verified = subprocess.run([*command, '--check'], cwd=application,
                                      capture_output=True, text=True, encoding='utf-8')
            self.assertEqual(verified.returncode, 0, verified.stdout + verified.stderr)
            screenshot = application / 'site/guide/images/user-guide-117-inputs-de.jpg'
            screenshot.unlink()
            missing = subprocess.run([*command, '--check'], cwd=application,
                                     capture_output=True, text=True, encoding='utf-8')
            self.assertNotEqual(missing.returncode, 0)
            self.assertIn('Missing guide screenshot', missing.stderr)
            self.assertFalse((application / 'docs/user-guide.html').exists())
            self.assertFalse((application / 'docs/save-manager-guide.html').exists())
            for game in GAMES:
                self.assertFalse((application / game).exists())
