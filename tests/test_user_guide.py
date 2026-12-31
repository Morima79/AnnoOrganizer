"""Check generated website guides, screenshot assets and language handling."""
from html.parser import HTMLParser
from pathlib import Path
import shutil
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from sync_gallery_templates import render_page, render_user_guide
from build_desktop import PREPARED_EDITION_LOGOS, payload_files


class GuideImages(HTMLParser):
    def __init__(self):
        super().__init__()
        self.images = []

    def handle_starttag(self, tag, attrs):
        if tag == 'img':
            self.images.append(dict(attrs))


class UserGuideTests(unittest.TestCase):
    def test_website_guides_match_sources_and_have_complete_images(self):
        for name, manager, count in [('site/guide/index.html', False, 18),
                                     ('site/save-manager-guide/index.html', True, 4)]:
            with self.subTest(name=name):
                page = ROOT / name
                text = page.read_text(encoding='utf-8')
                self.assertEqual(text, render_user_guide(render_page, save_manager=manager))
                self.assertIn('data-guide-language="de"', text)
                self.assertIn('data-guide-language="en" hidden', text)
                self.assertNotIn('@@', text)
                images = GuideImages()
                images.feed(text)
                self.assertEqual(len(images.images), count)
                stem = 'save-manager-guide' if manager else 'desktop'
                markdown_images = []
                for suffix in ('.de.md', '.md'):
                    source = ROOT / 'docs' / (stem + suffix)
                    parser = GuideImages()
                    parser.feed(source.read_text(encoding='utf-8'))
                    markdown_images.extend((source.parent / image['src']).resolve() for image in parser.images)
                self.assertEqual([(page.parent / image['src']).resolve() for image in images.images],
                                 markdown_images)
                for image in images.images:
                    self.assertTrue(image.get('alt'))
                    self.assertTrue((page.parent / image['src']).is_file())

    def test_packaging_excludes_manuals_and_guide_only_templates(self):
        guide_files = [p.relative_to(ROOT).as_posix() for p in (ROOT / 'docs').rglob('*') if p.is_file()]
        for folder in ('guide', 'save-manager-guide'):
            guide_files.extend(p.relative_to(ROOT).as_posix() for p in (ROOT / 'site' / folder).rglob('*') if p.is_file())
        guide_files += ['README.md', 'README.de.md', 'templates/user_guide.html', 'templates/user_guide.js', 'templates/demo_index.html',
                        'docs/user-guide.html', 'docs/save-manager-guide.html']
        required = ['desktop/app.py', 'desktop/locales/de.json', 'desktop/locales/en.json',
                    'desktop/assets/annoorganizer.ico', 'shared/__init__.py',
                    'shared/anno_worker.py', 'shared/anno_settings.py', 'shared/anno_gallery.py',
                    'templates/map_gallery.html', 'templates/locales/de.json', 'templates/locales/en.json', *PREPARED_EDITION_LOGOS]
        selected = payload_files(ROOT, required + guide_files + ['LICENSE'])
        self.assertTrue(set(guide_files).isdisjoint(selected))
        self.assertEqual(set(required), set(selected))
        for stem, path in [('README', 'guide'), ('save-manager-README', 'save-manager-guide')]:
            for suffix, language in [('', 'en'), ('.de', 'de')]:
                text = (ROOT / 'packaging' / (stem + suffix + '.md')).read_text(encoding='utf-8')
                self.assertIn(f'https://morima79.github.io/AnnoOrganizer/{path}/?lang={language}', text)
                self.assertIn('(LICENSE)', text)
                self.assertIn('(LICENSE.de.md)', text)
                self.assertIn('(THIRD-PARTY-NOTICES.txt)', text)
                self.assertNotIn('.html', text)
        for path in ('guide', 'save-manager-guide'):
            self.assertIn(f'href="{path}/"', (ROOT / 'site/index.html').read_text(encoding='utf-8'))

    @unittest.skipUnless(shutil.which('node'), 'Node.js is needed for guide runtime tests')
    def test_runtime_language_selection(self):
        subprocess.run(['node', '--test', str(ROOT / 'tests/user_guide_runtime.cjs')], cwd=ROOT,
                       check=True, capture_output=True, text=True, encoding='utf-8')
