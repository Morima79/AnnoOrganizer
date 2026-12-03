"""Verify that game exporters and public demos embed the real logo assets."""
import base64
from html.parser import HTMLParser
import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Images(HTMLParser):
    def __init__(self):
        super().__init__()
        self.logos = []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == 'img' and attributes.get('class') == 'game-logo':
            self.logos.append(attributes)


class BrandingTests(unittest.TestCase):
    def test_demo_branding_and_repository_links_use_current_project(self):
        for language in ('de', 'en'):
            resources = json.loads((ROOT / 'templates/locales' / (language + '.json')).read_text(encoding='utf-8'))
            for key in ('nav.demos', 'demo.title', 'demo.meta', 'demo.eyebrow', 'demo.footer'):
                with self.subTest(language=language, key=key):
                    self.assertIn('ANNO - Organizer', resources[key])
        for page in (ROOT / 'site').rglob('index.html'):
            with self.subTest(page=page):
                text = page.read_text(encoding='utf-8')
                self.assertNotIn('anno' + 'tools', text.lower(), f'Obsolete project name in {page}')
                self.assertIn('annoorganizer.gallery.language', text)
                self.assertIn('>ANNO - Organizer', text)
        landing = (ROOT / 'site/index.html').read_text(encoding='utf-8')
        self.assertIn('https://github.com/Morima79/AnnoOrganizer/releases/latest', landing)

    def test_current_runtime_identifiers_have_no_obsolete_brand(self):
        paths = list((ROOT / 'shared').rglob('*.py'))
        paths += list((ROOT / 'templates').rglob('*.js'))
        paths += list((ROOT / 'desktop').rglob('*.py'))
        paths += list((ROOT / 'scripts').glob('*.py'))
        for path in paths:
            with self.subTest(path=path):
                self.assertNotIn('anno' + 'tools', path.read_text(encoding='utf-8').lower())

    def assert_logo(self, page, game):
        parser = Images()
        parser.feed(page)
        files = (['game-logo-base.png', 'game-logo-venice.png', 'game-logo-history.png']
                 if game == 'anno1404' else ['game-logo.png'])
        self.assertEqual(len(parser.logos), len(files))
        if game == 'anno1404':
            self.assertEqual([image['alt'] for image in parser.logos],
                             ['Anno 1404', 'Anno 1404: Venedig', 'Anno 1404 History Edition'])
            self.assertIn('class="gallery-edition-logos"', page)
        for image, filename in zip(parser.logos, files):
            self.assertIn('Anno ', image['alt'])
            self.assertTrue(image['src'].startswith('data:image/png;base64,'))
            data = base64.b64decode(image['src'].split(',', 1)[1], validate=True)
            self.assertEqual(data, (ROOT / game / 'docs/images' / filename).read_bytes())
            self.assertTrue(data.startswith(b'\x89PNG\r\n\x1a\n'))

    def test_each_game_embeds_its_logo(self):
        for game in ('anno117', 'anno1800', 'anno1404'):
            with self.subTest(game=game):
                spec = importlib.util.spec_from_file_location('branding_' + game,
                                                              ROOT / 'shared/anno_gallery.py')
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                self.assert_logo(module.render_gallery('<header><h1>Demo</h1></header>', game, 'map'), game)

    def test_all_five_public_galleries_include_the_correct_logo(self):
        for game in ('anno117', 'anno1800', 'anno1404'):
            for page in (ROOT / 'site' / game).rglob('index.html'):
                with self.subTest(page=page):
                    self.assert_logo(page.read_text(encoding='utf-8'), game)


if __name__ == '__main__':
    unittest.main()
