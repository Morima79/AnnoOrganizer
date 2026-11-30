"""Keep game-specific stamp semantics while sharing markup and controls."""
from html.parser import HTMLParser
from pathlib import Path
import shutil
import subprocess
import unittest

from shared.anno_stamp_catalog import cards_117, cards_1800, render_stamp_page, refresh_stamp_page

ROOT = Path(__file__).resolve().parents[1]


class Cards(HTMLParser):
    def __init__(self, page):
        super().__init__()
        self.cards = []
        self.selects = []
        self.feed(page)

    def handle_starttag(self, tag, attributes):
        values = dict(attributes)
        if tag == 'article':
            self.cards.append(values)
        if tag == 'select':
            self.selects.append(values['id'])


def entry(game):
    value = dict(name='My "Plan" & @@CARDS@@ <custom>', folder='Mine & Yours',
                 region='Latium' if game == 'anno117' else 'Alte Welt',
                 width=12, height=8, buildings=9, png='A & B/Plan.png', thumb='thumbs/Plan.jpg')
    if game == 'anno117':
        value.update(reserve=7, requirements=dict(ceres='no', cdlc='yes',
                     cdlc_packs=[dict(id='cdlc02', name='Blütezeit')], ceres_details=['One detail'], cdlc_details=[]))
    else:
        technology = {key: [] for key in ('townhalls', 'tradeunions', 'tractors', 'silos', 'required', 'optional', 'powerplants', 'unknown_guids')}
        technology.update(tractor='yes', silo='no', electricity='optional', townhall='yes', tradeunion='no',
                          tractor_count=2, silo_count=0, powerplant_count=0, townhall_count=1, tradeunion_count=0)
        value.update(streets=4, requirements=dict(state='no', packs=[], geometry_unknown=[], skin_unknown=False, technology=technology))
    return value


class StampCatalogTests(unittest.TestCase):
    def test_shared_cards_escape_identities_and_preserve_distinct_requirement_data(self):
        for game, renderer in [('anno117', cards_117), ('anno1800', cards_1800)]:
            with self.subTest(game=game):
                item = entry(game)
                cards = ''.join(renderer([item]))
                page = render_stamp_page(game, cards, '30.11.2026 12:00')
                parsed = Cards(page)
                self.assertEqual(len(parsed.cards), 1)
                self.assertEqual(parsed.cards[0]['data-folder'], item['folder'])
                self.assertIn('@@CARDS@@', page)
                self.assertIn('&lt;custom&gt;', page)
                self.assertNotIn('<custom>', page)
                self.assertIn('A%20%26%20B/Plan.png', page)
                self.assertEqual(parsed.selects[:3], ['region', 'folder', 'ceres' if game == 'anno117' else 'dlc'])
                if game == 'anno117':
                    self.assertEqual(parsed.cards[0]['data-ceres'], 'no')
                    self.assertEqual(parsed.cards[0]['data-packs'], 'cdlc02')
                    self.assertIn('7 Kacheln Ausbaureserve markiert', page)
                    self.assertNotIn('electricity', parsed.selects)
                else:
                    self.assertEqual(parsed.cards[0]['data-electricity'], 'optional')
                    self.assertEqual(parsed.cards[0]['data-townhall'], 'yes')
                    self.assertIn('4 Strassenkacheln', page)
                    self.assertNotIn('ceres', parsed.selects)

    def test_refresh_preserves_snapshot_cards_packs_timestamp_and_navigation(self):
        for game in ('anno117', 'anno1800'):
            with self.subTest(game=game):
                page = (ROOT / 'site' / game / 'stamps/index.html').read_text(encoding='utf-8')
                refreshed = refresh_stamp_page(page, game)
                self.assertEqual(Cards(page).cards, Cards(refreshed).cards)
                self.assertEqual(page, refreshed)

    def test_game_folders_have_no_presentation_templates_or_styles(self):
        for game in ('anno117', 'anno1800', 'anno1404'):
            for extension in ('*.html', '*.css', '*.js'):
                self.assertFalse(list((ROOT / game / 'tools').glob(extension)))

    @unittest.skipUnless(shutil.which('node'), 'Node.js is needed for catalogue runtime tests')
    def test_shared_filter_runtime(self):
        subprocess.run(['node', '--test', str(ROOT / 'tests/stamp_catalog_runtime.cjs')],
                       cwd=ROOT, check=True, capture_output=True, text=True, encoding='utf-8')
