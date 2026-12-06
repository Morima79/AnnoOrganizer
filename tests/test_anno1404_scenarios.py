"""Resolve scenario titles using verified identifiers and preserve custom names."""
from pathlib import Path
import unittest
from unittest.mock import patch
from xml.etree import ElementTree as ET

from anno1404.tools import analyze_saves as maps
from shared import anno_game_settings as labels, anno_map_catalog as catalog


class ScenarioTitleTests(unittest.TestCase):
    def game(self, **values):
        root = ET.Element('Root')
        for key, value in values.items():
            ET.SubElement(root, key).text = value
        return root

    def test_base_presets_use_variation_order_not_filename_or_scenario_id(self):
        for variation, name in enumerate(('Kurfürst', 'Baumeister', 'Diplomat',
                                          'Gildenmeister', 'Heerführer', 'Imperator')):
            game = self.game(GameTypeVariation=str(variation), ScenarioID='999')
            self.assertEqual(maps.scenario_title(game, 5), (name, f'5:{variation}'))

    def test_venice_menu_number_does_not_replace_physical_scenario_identifier(self):
        game = self.game(GameTypeVariation='41315000', ScenarioID='6')
        self.assertEqual(maps.scenario_title(game, 1), ('Der Fall di Mercante', '1:41315000'))
        game.find('ScenarioID').text = '15'
        self.assertEqual(maps.scenario_title(game, 1)[0], 'Der Fall di Mercante')
        game.find('GameTypeVariation').text = ''
        self.assertEqual(maps.scenario_title(game, 1), ('', ''))
        ET.SubElement(game, 'LevelFilename').text = 'ADDONDATA\\Levels\\Scenarios\\Scenario_15.www'
        self.assertEqual(maps.scenario_title(game, 1)[1], '1:41315000')

    def test_reloaded_scenario_retains_title_without_direct_level_filename(self):
        game = self.game(GameTypeVariation='41315000', LevelFilename='old-save.sww|save.sww')
        self.assertEqual(maps.scenario_title(game, 1)[1], '1:41315000')

    def test_unknown_conflicting_and_non_scenario_identifiers_do_not_guess(self):
        for mode, fields in [(1, {'ScenarioID': '6'}), (5, {'GameTypeVariation': '99'}),
                             (1, {'LevelFilename': 'custom/Scenario_15.www'}),
                             (1, {'GameTypeVariation': '41315000',
                                  'LevelFilename': 'addondata/levels/scenarios/scenario_04.www'}),
                             (0, {'GameTypeVariation': '41315000'}),
                             (4, {'GameTypeVariation': '3'})]:
            with self.subTest(mode=mode, fields=fields):
                self.assertEqual(maps.scenario_title(self.game(**fields), mode), ('', ''))

    def render(self, name, key='', seed=19412):
        row = dict(mode=1, scenario_name=name, scenario_key=key,
                   values=[seed, 'V-001', 'Szenario · '+name, 'History', '', 1, '', '',
                           '', '', '', '', '', '', '', '', '', '1280 x 1280', 1],
                   source=r'Profile\My <Save>.sww',
                   raw_settings={}, editions=[], profiles=[], timestamp=0, oldest=0,
                   totals={'play_ms': 0}, image='map.png')
        payload = dict(ranking=[], editions=[], rows=[row], updated='', total='', note='', sources=[])
        with patch.object(catalog, 'render_ranking', return_value=''), \
                patch.object(catalog, 'template', side_effect=lambda name, data: data['CARDS']), \
                patch.object(catalog, 'render_gallery', side_effect=lambda page, *args: page):
            return catalog.render_grid_page(payload, str)

    def test_official_titles_bind_both_languages_even_without_a_seed(self):
        for seed in (19412, None):
            html = self.render('Der Fall di Mercante', '1:41315000', seed)
            self.assertIn(' · <span class="map-save-name" data-i18n-ignore>My &lt;Save&gt;.sww</span></h2>', html)
            self.assertIn('data-i18n="mode.scenario"', html)
            self.assertIn('data-i18n="gameSetting.anno1404.ScenarioName.value.1:41315000"', html)
            self.assertNotIn('setting.unknownValue', html)
            self.assertNotIn('V-001', html)
        self.assertEqual(labels.value('anno1404', 'ScenarioName', ['5:3']), 'Gildenmeister')

    def test_explicit_custom_title_is_escaped_and_not_translated(self):
        title = 'Normal <script> & "my scenario"'
        game = self.game(LevelName=title, GameTypeVariation='41315000')
        self.assertEqual(maps.scenario_title(game, 1), (title, ''))
        html = self.render(title)
        self.assertIn('data-i18n-ignore', html)
        self.assertIn('&lt;script&gt; &amp; &quot;my scenario&quot;', html)
        self.assertNotIn('<script>', html)

    def test_title_is_carried_to_html_and_excel_without_changing_variant_identity(self):
        game = self.game(Seed='19412', GameType='1', ScenarioID='6', GameTypeVariation='41315000')
        stats = b'<Version>3</Version><PlayingTimeMilliSec>0</PlayingTimeMilliSec>'
        saves = []
        for variation in ('41315000', 'unmapped'):
            game.find('GameTypeVariation').text = variation
            archive = {'game2.xml': ET.tostring(game), 'stats.xml': stats, 'save.sww': b'data'}
            with patch.object(maps, 'read_archive', return_value=archive), \
                    patch.object(maps, 'binary_fields', return_value=iter(())), \
                    patch.object(maps, 'read_land', return_value=(1280, 1280, [('island',)], None)):
                saves.append(maps.read_save(Path('fixture.sww'), Path('.'), Path('.'), render=False))
        named = saves[0]
        self.assertEqual(named['modeLabel'], 'Szenario · Der Fall di Mercante')
        named.update(path='fixture.sww', name='fixture.sww', timestamp=0, map='map.png')
        row = maps.report([named], 1, [])['rows'][0]
        self.assertEqual(row['source'], 'fixture.sww')
        self.assertEqual(row['values'][2], named['modeLabel'])
        self.assertEqual(row['scenario_key'], '1:41315000')
        # Display titles are not additional variant inputs.
        with patch.object(maps, 'scenario_title', return_value=('Different title', '')), \
                patch.object(maps, 'read_archive', return_value={
                    'game2.xml': ET.tostring(self.game(Seed='19412', GameType='1',
                        ScenarioID='6', GameTypeVariation='41315000')),
                    'stats.xml': stats, 'save.sww': b'data'}), \
                patch.object(maps, 'binary_fields', return_value=iter(())), \
                patch.object(maps, 'read_land', return_value=(1280, 1280, [('island',)], None)):
            other = maps.read_save(Path('fixture.sww'), Path('.'), Path('.'), render=False)
        self.assertEqual(named['variant'], other['variant'])


if __name__ == '__main__':
    unittest.main()
