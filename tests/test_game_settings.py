"""Protect game-specific enum IDs, localisation contexts and unknown raw values."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('game_labels_test', ROOT/'shared/anno_game_settings.py')
labels = importlib.util.module_from_spec(spec)
spec.loader.exec_module(labels)


class GameSettingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = json.loads((ROOT/'templates/game_settings.json').read_text(encoding='utf-8'))
        cls.messages = {lang: json.loads((ROOT/'templates/locales'/f'{lang}.json').read_text(encoding='utf-8'))
                        for lang in ('de', 'en')}

    def test_catalog_keys_are_bilingual_and_have_enum_provenance(self):
        for game, options in self.catalog['games'].items():
            self.assertTrue(options)
            for key, option in options.items():
                with self.subTest(game=game, option=key):
                    for lang in ('de', 'en'):
                        self.assertIn(option['label'], self.messages[lang])
                    if option['label_origin'] == 'game':
                        self.assertIsNotNone(option['label_id'])
                    for value in option['values'].values():
                        self.assertTrue(value['enum'])
                        self.assertIn(value['key'], self.messages['de'])
                        self.assertIn(value['key'], self.messages['en'])

    def test_117_setup_island_size_and_generated_island_size_use_different_enums(self):
        self.assertEqual(labels.value('anno117', 'SetupStartSessionIslandSize', [0]), 'Groß')
        self.assertEqual(labels.value('anno117', 'GeneratedIslandSize', [0]), 'Klein')
        self.assertEqual(labels.value('anno117', 'SetupStartSessionIslandSize', [2]), 'Klein')
        self.assertEqual(labels.value('anno117', 'SetupResearchSpeed', [7]), 'Normal')
        self.assertEqual(labels.value('anno117', 'SetupRelocateBuildings', [2]), 'Gebührenpflichtig')

    def test_1800_island_sizes_are_not_world_size_labels(self):
        self.assertEqual(labels.value('anno1800', 'SetupStartSession', [0]), 'Klein')
        self.assertEqual(labels.value('anno1800', 'SetupStartSessionIslandSize', [0]), 'Mehrheitlich klein')
        self.assertEqual(labels.name('anno1800', 'SetupRawMaterial'), 'Erzvorkommen')
        self.assertEqual(labels.value('anno1800', 'SetupFertility', [0]), 'Spärlich')

    def test_1404_choices_use_declared_zero_based_order_and_keep_unknown_masks_raw(self):
        self.assertEqual(labels.value('anno1404', 'WorldSize', ['3']), 'riesig')
        self.assertEqual(labels.value('anno1404', 'StartCredit', ['3']), '80.000 Gold')
        self.assertEqual(labels.value('anno1404', 'IslandDifficulty', ['1']), 'normal')
        self.assertIn('99', labels.value('anno1404', 'WorldSize', ['99'], html=True))
        self.assertIn('setting.unknownValue', labels.value('anno1404', 'Disasters', ['31'], html=True))

    def test_1404_observed_menu_values_and_unobserved_masks(self):
        for key, raw, expected in (
                ('NeutralBuildingAmount', '1', 'normal'), ('Difficulty', '1', 'mittel'),
                ('Espionage', '256', 'aus'),
                ('TownAcquisition', '1', 'an'), ('StartHonour', '1', '100 Ruhm'),
                ('CorsairStrength', '1', 'schwach'), ('StartSituation', '0:1', 'Flaggschiff'),
                ('InitialTreaty', '1', 'Frieden'), ('Disasters', '0', 'aus')):
            with self.subTest(key=key):
                self.assertEqual(labels.value('anno1404', key, [raw]), expected)
                html = labels.value('anno1404', key, [raw], html=True)
                self.assertIn('data-i18n=', html)
                self.assertNotIn('setting.unknownValue', html)
        for key, raw in (('Espionage', '2'), ('Disasters', '31'),
                         ('StartSituation', '1:1'), ('RandomMap', '0'), ('RandomMap', '1')):
            with self.subTest(key=key, raw=raw):
                self.assertIn('setting.unknownValue', labels.value('anno1404', key, [raw], html=True))
        self.assertEqual(self.messages['en']['gameSetting.anno1404.StartCredit.value.3'], '80,000 gold')
        self.assertEqual(self.messages['en']['gameSetting.anno1404.StartHonour.value.1'], '100 honour')

    def test_1404_menu_groups_use_actual_treaty_and_preserve_raw_variant_settings(self):
        spec = importlib.util.spec_from_file_location('menu1404', ROOT/'anno1404/tools/analyze_saves.py')
        maps = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(maps)
        # Transcription of the observed menu/save pair, without private save content.
        game = ET.fromstring('<Root><GameType>0</GameType><InitialPeaceTreaty>0</InitialPeaceTreaty>'
                             '<m_InitialTreaty>1</m_InitialTreaty><StartWithWarehouse>0</StartWithWarehouse>'
                             '<StartShips>1</StartShips><Disasters/><Espionage>256</Espionage></Root>')
        raw = {key: game.findtext('.//' + key, '').strip() for key in maps.SETTINGS}
        original = raw.copy()
        shown = maps.display_settings(game, raw)
        self.assertEqual(raw, original)
        self.assertEqual(shown['StartSituation'], '0:1')
        self.assertEqual(shown['InitialTreaty'], '1')
        self.assertEqual(shown['Disasters'], '0')
        self.assertNotIn('StartShips', shown)
        self.assertNotIn('InitialPeaceTreaty', shown)
        self.assertEqual(raw['InitialPeaceTreaty'], '0')
        self.assertEqual(raw['Disasters'], '')
        missing = maps.display_settings(ET.fromstring('<Root><GameType>0</GameType></Root>'), {})
        self.assertEqual(missing['Disasters'], '')
        self.assertEqual(missing['InitialTreaty'], '')
        self.assertEqual(missing['StartSituation'], '')
        nonempty = ET.fromstring('<Root><GameType>0</GameType><Disasters>31</Disasters></Root>')
        self.assertEqual(maps.display_settings(nonempty, {'Disasters': '31'})['Disasters'], '31')

    def test_1404_second_comparison_resolves_only_observed_values(self):
        for key, raw, expected in (
                ('NeutralBuildingAmount', '0', 'aus'), ('StartSituation', '1:0', 'Kontor'),
                ('StartCredit', '0', '10.000 Gold'), ('StartHonour', '3', '300 Ruhm'),
                ('Espionage', '1', 'an'), ('TownAcquisition', '16777216', 'aus'),
                ('InitialTreaty', '2', 'Handel'),
                ('Disasters', '000001', 'Feuer an; übrige Katastrophen aus')):
            with self.subTest(key=key):
                self.assertEqual(labels.value('anno1404', key, [raw]), expected)
                self.assertNotIn('setting.unknownValue', labels.value('anno1404', key, [raw], html=True))
        for key, raw in (('EnableTraderQuests', '1'), ('MissionDifficulty', '3'),
                         ('Disasters', '000011'), ('Disasters', '1'), ('TownAcquisition', '16777218')):
            with self.subTest(key=key, raw=raw):
                self.assertIn('setting.unknownValue', labels.value('anno1404', key, [raw], html=True))
        self.assertEqual(self.messages['en']['gameSetting.anno1404.Disasters.value.000001'],
                         'Fire on; other disasters off')

    def test_1404_nested_disaster_bitset_keeps_leading_zeros_and_variant_distinction(self):
        spec = importlib.util.spec_from_file_location('disasters1404', ROOT/'anno1404/tools/analyze_saves.py')
        maps = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(maps)
        disabled = ET.fromstring('<Root><GameType>0</GameType><Disasters/></Root>')
        fire = ET.fromstring('<Root><GameType>0</GameType><Disasters><bitsetString>000001</bitsetString></Disasters></Root>')
        unknown = ET.fromstring('<Root><GameType>0</GameType><Disasters><bitsetString>000011</bitsetString></Disasters></Root>')
        raw = maps.read_settings(fire)
        self.assertEqual(raw['Disasters'], '000001')
        self.assertEqual(maps.display_settings(fire, raw)['Disasters'], '000001')
        self.assertEqual(maps.read_settings(disabled)['Disasters'], '')
        self.assertEqual(maps.display_settings(disabled, maps.read_settings(disabled))['Disasters'], '0')
        self.assertEqual(maps.read_settings(unknown)['Disasters'], '000011')
        saves = []
        for game in (disabled, fire):
            ET.SubElement(game, 'Seed').text = '12345'
            archive = {'game2.xml': ET.tostring(game), 'save.sww': b'',
                       'stats.xml': b'<Version>3</Version><PlayingTimeMilliSec>0</PlayingTimeMilliSec>'}
            with patch.object(maps, 'read_archive', return_value=archive), \
                    patch.object(maps, 'read_land', return_value=(64, 64, [('island',)], None)):
                saves.append(maps.read_save(Path('fixture.sww'), ROOT, ROOT, render=False))
        self.assertEqual(saves[0]['content'], saves[1]['content'])
        self.assertNotEqual(saves[0]['variant'], saves[1]['variant'])
        self.assertEqual(saves[1]['settings']['Disasters'], '000001')

    def test_1404_third_comparison_keeps_packed_council_values_explicit(self):
        for key, raw, expected in (
                ('NeutralBuildingAmount', '2', 'viel'), ('StartSituation', '2:0', 'Volles Kontor'),
                ('StartCredit', '1', '30.000 Gold'), ('StartHonour', '2', '200 Ruhm'),
                ('InitialTreaty', '3', 'Bündnis'), ('TownAcquisition', '33554432', 'aus'),
                ('TownAcquisition', '16777216', 'aus'), ('TownAcquisition', '1', 'an'),
                ('Disasters', '000010', 'Pest an; übrige Katastrophen aus')):
            with self.subTest(key=key, raw=raw):
                self.assertEqual(labels.value('anno1404', key, [raw]), expected)
                self.assertNotIn('setting.unknownValue', labels.value('anno1404', key, [raw], html=True))
        for key, raw in (('TownAcquisition', '33554434'), ('TownAcquisition', '2'),
                         ('Disasters', '100001'), ('Disasters', '000011'),
                         ('EnableTraderQuests', '1')):
            with self.subTest(key=key, raw=raw):
                self.assertIn('setting.unknownValue', labels.value('anno1404', key, [raw], html=True))
        self.assertEqual(self.messages['en']['gameSetting.anno1404.StartSituation.value.2:0'], 'Full warehouse')
        self.assertEqual(self.messages['en']['gameSetting.anno1404.InitialTreaty.value.3'], 'Alliance')
        self.assertEqual(self.messages['en']['gameSetting.anno1404.Disasters.value.000010'],
                         'Plague on; other disasters off')

    def test_unknown_values_and_identity_like_strings_are_never_relabelled(self):
        raw = '<Player & "1">'
        html = labels.value('anno117', 'UnknownSetting', [raw], html=True)
        self.assertIn('&lt;Player &amp; &quot;1&quot;&gt;', html)
        self.assertIn('data-i18n-ignore', html)
        self.assertIn('setting.unknownValue', html)
        self.assertNotIn('<Player', html)
        self.assertIn('stats.unavailable', labels.value('anno117', 'SetupFertility', [], html=True))

    def test_1404_base_comparisons_confirm_easy_and_exact_starting_gold(self):
        self.assertEqual(labels.value('anno1404', 'Difficulty', ['0']), 'leicht')
        self.assertEqual(labels.value('anno1404', 'StartCredit', ['2']), '50.000 Gold')
        self.assertEqual(self.messages['en']['gameSetting.anno1404.StartCredit.value.2'], '50,000 gold')

    def test_1404_base_comparisons_confirm_starting_situations_and_single_disasters(self):
        for start, name, mask, disaster in (
                ('3:0', 'Berstend volles Kontor', '00100', 'Wirbelsturm'),
                ('0:2', 'Flaggschiff mit Eskorte', '01000', 'Sandsturm'),
                ('0:3', 'Flaggschiff mit Armada', '10000', 'Gewitter')):
            with self.subTest(start=start, mask=mask):
                self.assertEqual(labels.value('anno1404', 'StartSituation', [start]), name)
                self.assertEqual(labels.value('anno1404', 'Disasters', [mask]),
                                 disaster + ' an; übrige Katastrophen aus')
                for option, raw in (('StartSituation', start), ('Disasters', mask)):
                    self.assertNotIn('setting.unknownValue',
                                     labels.value('anno1404', option, [raw], html=True))
        # Other bit combinations remain unverified despite the additional comparisons.
        for mask in ('00101', '11010', '100001', '1111111'):
            with self.subTest(mask=mask):
                self.assertIn('setting.unknownValue',
                              labels.value('anno1404', 'Disasters', [mask], html=True))

    def test_1404_gallery_omits_trader_quests_from_cached_and_current_rows(self):
        from shared import anno_map_catalog as catalog
        raw = {'EnableTraderQuests': '1', 'QuestFrequency': '2'}
        row = dict(mode=0, values=[55316, '001', 'Endlosspiel', 'History', '', 1, '', '',
                           '', '', '', '', '', '', '', '', '', '64 x 64', 1],
                   raw_settings=raw, editions=[], profiles=[], timestamp=0, oldest=0,
                   totals={'play_ms': 0}, image='map.png')
        payload = dict(ranking=[], editions=[], rows=[row], updated='', total='', note='', sources=[])
        for current in (False, True):
            if current:
                row['display_settings'] = raw.copy()
            with self.subTest(current=current), \
                    patch.object(catalog, 'render_ranking', return_value=''), \
                    patch.object(catalog, 'template', side_effect=lambda name, data: data['CARDS']), \
                    patch.object(catalog, 'render_gallery', side_effect=lambda page, *args: page):
                html = catalog.render_grid_page(payload, str)
                self.assertNotIn('EnableTraderQuests', html)
                self.assertNotIn('Händleraufträge', html)
                self.assertIn('gameSetting.anno1404.QuestFrequency', html)
                self.assertEqual(raw['EnableTraderQuests'], '1')

    def test_1404_complete_observed_sabotage_and_council_matrices(self):
        for raw, expected in [('0', 'aus'), ('1', 'an'), ('256', 'aus'), ('257', 'an')]:
            self.assertEqual(labels.value('anno1404', 'Espionage', [raw]), expected)
        for off, on in [('0', '1'), ('16777216', '16777217'),
                        ('33554432', '33554433'), ('50331648', '50331649')]:
            self.assertEqual(labels.value('anno1404', 'TownAcquisition', [off]), 'aus')
            self.assertEqual(labels.value('anno1404', 'TownAcquisition', [on]), 'an')
        for key, raw in [('Espionage', '258'), ('TownAcquisition', '50331650')]:
            self.assertIn('setting.unknownValue', labels.value('anno1404', key, [raw], html=True))
        self.assertEqual(labels.value('anno1404', 'Difficulty', ['2']), 'schwer')

    def test_1404_additional_disaster_masks_are_explicit_and_bilingual(self):
        for mask, expected in [('000100', 'Wirbelsturm'), ('001000', 'Sandsturm'),
                               ('010000', 'Gewitter'), ('100000', 'Vulkan')]:
            self.assertEqual(labels.value('anno1404', 'Disasters', [mask]),
                             expected + ' an; übrige Katastrophen aus')
        for mask, expected in [('11011', 'Wirbelsturm aus'), ('011011', 'Wirbelsturm und Vulkan aus'),
                               ('11111', 'Alle fünf Katastrophen an'),
                               ('111111', 'Alle sechs Katastrophen an')]:
            self.assertIn(expected, labels.value('anno1404', 'Disasters', [mask]))
            key = f'gameSetting.anno1404.Disasters.value.{mask}'
            self.assertIn(key, labels.value('anno1404', 'Disasters', [mask], html=True))
            self.assertIn(key, self.messages['en'])

    def test_1404_campaign_and_scenario_defaults_do_not_become_sandbox_labels(self):
        from anno1404.tools import analyze_saves as maps
        for mode in ('0', '1', '4', '5', '99', ''):
            for difficulty in ('0', '1', '2'):
                with self.subTest(mode=mode, difficulty=difficulty):
                    # Campaign gold is 12000/6000/2000 although StartCredit stays 1.
                    # Scenario 15 has an actual alliance despite m_InitialTreaty=0.
                    game = ET.fromstring(f'<Root><GameType>{mode}</GameType>'
                        f'<MissionDifficulty>{difficulty}</MissionDifficulty><Difficulty>0</Difficulty>'
                        '<StartCredit>1</StartCredit><StartHonour>2</StartHonour><StartItems>1</StartItems>'
                        '<StartWithWarehouse>0</StartWithWarehouse><StartShips>1</StartShips>'
                        '<m_InitialTreaty>0</m_InitialTreaty><InitialPeaceTreaty>0</InitialPeaceTreaty>'
                        '<RandomMap>0</RandomMap><EnableTraderQuests>1</EnableTraderQuests></Root>')
                    raw = maps.read_settings(game)
                    original = raw.copy()
                    shown = maps.display_settings(game, raw)
                    self.assertEqual(raw, original)
                    if mode == '0':
                        self.assertEqual(shown['StartCredit'], '1')
                        self.assertEqual(shown['InitialTreaty'], '0')
                        self.assertEqual(shown['StartSituation'], '0:1')
                        self.assertNotIn('MissionDifficulty', shown)
                    elif mode == '4':
                        self.assertEqual(shown, {'MissionDifficulty': difficulty})
                        self.assertEqual(labels.value('anno1404', 'MissionDifficulty', [difficulty]),
                                         {'0': 'leicht', '1': 'mittel', '2': 'schwer'}[difficulty])
                    else:
                        self.assertEqual(shown, {})
                    for internal in ('RandomMap', 'EnableTraderQuests', 'InitialPeaceTreaty'):
                        self.assertNotIn(internal, shown)
        self.assertEqual(labels.value('anno1404', 'InitialTreaty', ['0']), 'Krieg')
        self.assertEqual(self.messages['en']['gameSetting.anno1404.MissionDifficulty.value.2'], 'hard')

    def test_1404_gallery_filters_obsolete_display_fields_and_raw_fallback_by_mode(self):
        from shared import anno_map_catalog as catalog
        raw = {'RandomMap': '0', 'MissionDifficulty': '2', 'Difficulty': '0',
               'InitialTreaty': '0', 'StartCredit': '1', 'QuestFrequency': '2',
               'EnableTraderQuests': '1', 'InitialPeaceTreaty': '0'}
        for mode, allowed in [(0, 'QuestFrequency'), (4, 'MissionDifficulty'), (1, None), (5, None)]:
            for current in (False, True):
                row = dict(mode=mode, values=[55316, '001', 'mode', 'History', '', 1, '', '',
                    '', '', '', '', '', '', '', '', '', '64 x 64', 1], raw_settings=raw,
                    editions=[], profiles=[], timestamp=0, oldest=0, totals={'play_ms': 0}, image='map.png')
                if current:
                    row['display_settings'] = raw.copy()
                payload = dict(ranking=[], editions=[], rows=[row], updated='', total='', note='', sources=[])
                with self.subTest(mode=mode, current=current), \
                        patch.object(catalog, 'render_ranking', return_value=''), \
                        patch.object(catalog, 'template', side_effect=lambda name, data: data['CARDS']), \
                        patch.object(catalog, 'render_gallery', side_effect=lambda page, *args: page):
                    html = catalog.render_grid_page(payload, str)
                if allowed:
                    self.assertIn(f'gameSetting.anno1404.{allowed}', html)
                for key in ('RandomMap', 'EnableTraderQuests', 'InitialPeaceTreaty'):
                    self.assertNotIn(f'gameSetting.anno1404.{key}', html)
                if mode != 0:
                    for key in ('Difficulty', 'InitialTreaty', 'StartCredit', 'QuestFrequency'):
                        self.assertNotIn(f'gameSetting.anno1404.{key}', html)
                else:
                    self.assertNotIn('gameSetting.anno1404.MissionDifficulty', html)

    def test_1404_mode_filter_applies_to_excel_and_preserves_raw_report_metadata(self):
        from anno1404.tools import analyze_saves as maps
        source = ROOT/'anno1404/demo/saves/Demo-03/demo-03.sww'
        original = maps.read_save(source, ROOT, ROOT, render=False)
        for mode in (0, 1, 4, 5):
            for cached_display in (False, True):
                save = dict(original, mode=mode, path=str(source), name=source.name,
                            timestamp=0, map='map.png')
                save['settings'] = dict(original['settings'], MissionDifficulty='2', StartCredit='1')
                if cached_display:
                    save['display_settings'] = dict(save['settings'], InitialTreaty='0')
                else:
                    save.pop('display_settings', None)
                raw = save['settings'].copy()
                with self.subTest(mode=mode, cached_display=cached_display):
                    row = maps.report([save], 1, [])['rows'][0]
                    self.assertEqual(row['raw_settings'], raw)
                    self.assertEqual(row['mode'], mode)
                    offset = 19 + list(maps.DISPLAY_SETTINGS).index('StartCredit')
                    self.assertEqual(row['values'][offset], '30.000 Gold' if mode == 0 else None)
                    if mode == 4:
                        self.assertEqual(row['display_settings'], {'MissionDifficulty': '2'})
                    elif mode != 0:
                        self.assertEqual(row['display_settings'], {})

    def test_1404_old_metadata_caches_are_reread_without_changing_variant_identity(self):
        from anno1404.tools import analyze_saves as maps
        source = ROOT/'anno1404/demo/saves/Demo-03/demo-03.sww'
        fresh = maps.read_save(source, ROOT, ROOT, render=False)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            output, stage = root/'output', root/'stage'
            output.mkdir()
            stage.mkdir()
            cached_source = root/'saves'/'fixture.sww'
            cached_source.parent.mkdir()
            cached_source.write_bytes(b'fixture')
            stat = cached_source.stat()
            fresh = dict(fresh, map='map.png', map_variants={})
            (output/'map.png').write_bytes(b'existing image')
            for version in (5, 8, 9, 10, maps.CACHE_VERSION):
                obsolete = dict(fresh, display_settings={'RandomMap': '0', 'StartCredit': '3'})
                (output/maps.CACHE).write_text(json.dumps(dict(version=version,
                    renderer=maps.MAP_RENDER_VERSION, stable_images=1,
                    files={str(cached_source.resolve()): dict(
                        fingerprint=[stat.st_mtime_ns, stat.st_size], data=obsolete)})), encoding='utf-8')
                with self.subTest(version=version), \
                        patch.object(maps, 'cached_report_file', return_value=output/maps.CACHE), \
                        patch.object(maps, 'MapImageNames') as images, \
                        patch.object(maps, 'read_save', return_value=fresh) as read:
                    saves, count = maps.collect([cached_source.parent], stage, output, False)
                    self.assertEqual(count, 1)
                    self.assertEqual(saves[0]['variant'], fresh['variant'])
                    if version != maps.CACHE_VERSION:
                        self.assertEqual(saves[0]['display_settings'], fresh['display_settings'])
                        self.assertTrue(any(call.kwargs.get('render') is False for call in read.call_args_list))
                    else:
                        read.assert_not_called()

    def test_scoped_normal_translations_do_not_change_generic_message_binding(self):
        i18n_spec = importlib.util.spec_from_file_location('settings_i18n', ROOT/'shared/anno_i18n.py')
        i18n = importlib.util.module_from_spec(i18n_spec)
        i18n_spec.loader.exec_module(i18n)
        page = i18n.bind_messages('<p>Normal</p>' + labels.value('anno117', 'SetupFertility', [1], html=True)
                                  + labels.value('anno1404', 'IslandDifficulty', [1], html=True), self.messages, 'map')
        self.assertIn('data-i18n="value.normal"', page)
        self.assertIn('gameSetting.anno117.SetupFertility.value.1', page)
        self.assertIn('gameSetting.anno1404.IslandDifficulty.value.1', page)
        self.assertEqual(self.messages['en']['gameSetting.anno117.SetupFertility.value.1'], 'Regular')
        self.assertEqual(self.messages['en']['gameSetting.anno1404.IslandDifficulty.value.1'], 'medium')


if __name__ == '__main__':
    unittest.main()
