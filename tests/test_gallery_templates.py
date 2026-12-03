"""Protect shared gallery resources and preserve domain data when sharing frames."""
import importlib.util
from pathlib import Path
from html import escape
import json
import re
import shutil
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from sync_gallery_templates import sync


def load_renderer(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class GalleryTemplateTests(unittest.TestCase):
    def test_refresh_updates_saved_geometry_hint_without_changing_identities(self):
        resources = json.loads((ROOT / 'templates/locales/de.json').read_text(encoding='utf-8'))
        for game in ('anno117', 'anno1800', 'anno1404'):
            with self.subTest(game=game):
                module = load_renderer(ROOT / 'shared/anno_gallery.py', 'geometry_' + game)
                key = 'map.geometry' + game.removeprefix('anno')
                source = ('<header><h1>Maps</h1><p><span data-i18n="' + key
                          + '">Outdated terrain-only hint</span></p></header>'
                          + '<article data-profile="My profile">My profile</article>')
                page = module.render_gallery(source, game, 'map')
                header = module.marker(page, 'header')
                self.assertIn(escape(resources[key]), header)
                self.assertNotIn('Outdated terrain-only hint', header)
                self.assertIn('<article data-profile="My profile">My profile</article>', page)
                self.assertEqual(page, module.render_gallery(page, game, 'map'))

    @unittest.skipUnless(shutil.which('node'), 'Node.js is needed for stamp viewer runtime tests')
    def test_stamp_viewer_history_runtime(self):
        subprocess.run(['node', '--test', str(ROOT / 'tests/stamp_viewer_runtime.cjs'),
                        str(ROOT / 'tests/map_viewer_runtime.cjs'),
                        str(ROOT / 'tests/gallery_scroll_top_runtime.cjs')],
                       cwd=ROOT, check=True, capture_output=True, text=True, encoding='utf-8')

    def test_generated_guides_and_website_resources_match_the_central_sources(self):
        sync(check=True)

    def test_stamp_frame_preserves_filters_data_scripts_and_timestamp(self):
        module = load_renderer(ROOT / 'shared/anno_gallery.py', 'stamp_frame_test')
        script = '<script>const inventory=[{"name":"Custom layout"}];</script>'
        content = '<input id="search"><article data-townhall="yes">Custom layout</article>'
        source = ('<html><style>.preview{cursor:zoom-in}</style><header><h1>Stamps</h1></header>'
                  '<main>' + content + '<footer>Aktualisiert: 21.11.2026 22:00 · Old instructions</footer></main>'
                  + script + '</html>')
        page = module.render_gallery(source, 'anno1800', 'stamp')
        self.assertIn(content, page)
        self.assertIn(script, page)
        self.assertIn('.preview{cursor:zoom-in}', page)
        self.assertIn('<footer class="gallery-footer">', page)
        self.assertIn('Stand: 21.11.2026 22:00', page)
        self.assertIn('Stand: 21.11.2026 22:00', module.marker(page, 'header'))
        self.assertEqual(page.count('class="gallery-scroll-top"'), 1)
        self.assertNotIn('class="card-navigation"', page)
        self.assertNotIn('Old instructions', page)
        self.assertIn('--gallery-background:#173345', page)
        self.assertEqual(page, module.render_gallery(page, 'anno1800', 'stamp'))

    def test_stamp_headers_share_totals_without_nested_badges(self):
        for game in ('anno117', 'anno1800'):
            module = load_renderer(ROOT / 'shared/anno_gallery.py', 'totals_' + game)
            for cards, count, regions in [('', 0, 0),
                ('<article class="card" data-region="Latium &amp; Albion"></article>', 1, 1),
                ('<article class="card" data-region="A"></article>'
                 '<article class="card" data-region="A" hidden></article>'
                 '<article class="card other" data-region="B"></article>', 3, 2)]:
                source = ('<header><h1>Stamps</h1><div class="summary"><span><span>99 Stempel</span>'
                          '</span><span>99 Regionen</span></div></header>' + cards
                          + '<footer>Stand: 24.11.2026 12:00</footer>')
                page = module.render_gallery(source, game, 'stamp')
                header = module.marker(page, 'header')
                self.assertEqual(header.count('class="stamp-total"'), 2)
                self.assertNotIn('class="summary"', header)
                self.assertNotIn('<span><span', header)
                for key, value in [('stamp.total', count), ('stamp.regions', regions)]:
                    self.assertIn('data-i18n="' + key + ('.one' if value == 1 else '') + '"', header)
                    self.assertIn('&quot;count&quot;:' + str(value), header)
                self.assertEqual(page, module.render_gallery(page, game, 'stamp'))

    def test_all_public_snapshots_use_the_current_shared_frame(self):
        for game in ('anno117', 'anno1800', 'anno1404'):
            module = load_renderer(ROOT / 'shared/anno_gallery.py', 'snapshot_' + game)
            for kind in (('map',) if game == 'anno1404' else ('map', 'stamp')):
                folder = 'maps' if kind == 'map' else 'stamps'
                page = ROOT / 'site' / game / folder / 'index.html'
                text = page.read_text(encoding='utf-8')
                with self.subTest(page=page):
                    self.assertEqual(text, module.render_gallery(text, game, kind))
                    self.assertEqual(len(re.findall('class="game-logo"', text)),
                                     3 if game == 'anno1404' else 1)
                    self.assertNotIn('class="game-logo" style=', text)


if __name__ == '__main__':
    unittest.main()
