"""Protect game-specific enum IDs, localisation contexts and unknown raw values."""
import hashlib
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

    def test_117_seed_uses_integer_identity_rendering_without_weakening_unknown_checks(self):
        self.assertEqual(labels.name('anno117', 'GameSeed'), 'Kartenseed')
        for raw in (31031979, 6936, 0, '00117', -1):
            self.assertEqual(labels.value('anno117', 'GameSeed', [raw]), str(raw))
            self.assertNotIn('setting.unknownValue', labels.row('anno117', 'GameSeed', [raw]))
        for raw in ('--1', '1.5', '<invalid>', '１２３'):
            self.assertIn('setting.unknownValue', labels.value('anno117', 'GameSeed', [raw], html=True))
        self.assertIn('stats.unavailable', labels.value('anno117', 'GameSeed', [], html=True))
        self.assertIn('setting.unknownValue', labels.value('anno117', 'FutureOption', [6936], html=True))
        self.assertEqual(self.messages['en']['gameSetting.anno117.GameSeed.label'], 'Map seed')

    def test_117_remaining_file_verified_values_do_not_invent_active_victory_targets(self):
        for key in ('EnableCampaign', 'EnableScenario'):
            for raw, expected in [(0, 'Aus'), (1, 'Ein')]:
                self.assertEqual(labels.value('anno117', key, [raw]), expected)
            self.assertIn('unbekannte Zuordnung', labels.value('anno117', key, [2]))
        expected = {
            'SetupLossCondition': {0: 'Rettung mit langsamer Liquidation', 1: 'Rettung mit schneller Liquidation', 2: 'Bankrott'},
            'SetupVictoryConditionAllOrOne': {2: 'Aus', 0: 'Eine', 1: 'Alle'},
            'SetupVictoryConditionDiplomacy': {1: 'Aus', 2: 'Ein'},
            'SetupVolcanoObsidianDeposits': {0: 'Reichlich', 1: 'Mittel', 2: 'Spärlich'},
            'SetupVolcanoSchedulerIntervalDuration': {0: 'Lang', 1: 'Mittel', 2: 'Inferno'},
            'SetupVolcanoSchedulerEruptionLength': {0: 'Kurz', 1: 'Mittel', 2: 'Lang'},
        }
        for key, values in expected.items():
            for raw, text in values.items():
                self.assertEqual(labels.value('anno117', key, [raw]), text)
            self.assertIn('unbekannte Zuordnung', labels.value('anno117', key, [99]))
        for suffix in ('Monuments', 'Investors', 'Population', 'Wealth', 'Income'):
            key = 'SetupVictoryCondition' + suffix
            self.assertEqual(labels.value('anno117', key, [0]), 'Aus')
            for raw in (1, 2, 3, 99):
                self.assertIn('unbekannte Zuordnung', labels.value('anno117', key, [raw]))

    def test_1800_island_sizes_are_not_world_size_labels(self):
        self.assertEqual(labels.value('anno1800', 'SetupStartSession', [0]), 'Klein')
        self.assertEqual(labels.value('anno1800', 'SetupStartSessionIslandSize', [0]), 'Mehrheitlich klein')
        self.assertEqual(labels.name('anno1800', 'SetupRawMaterial'), 'Erzvorkommen')
        self.assertEqual(labels.value('anno1800', 'SetupFertility', [0]), 'Spärlich')

    def test_1800_confirmed_menu_names_and_nonsequential_influence_ids(self):
        for raw, expected in [(0, 'Gering'), (1, 'Hoch'), (2, 'Mittel'), (3, 'Nicht festgelegt')]:
            self.assertEqual(labels.value('anno1800', 'SetupInfluence', [raw]), expected)
        for raw, expected in [(0, 'Normal'), (1, 'Fortgeschritten'), (2, 'Experte')]:
            for key in ('GameSetupDifficulty', 'SelectedDifficultyPreset'):
                self.assertEqual(labels.value('anno1800', key, [raw]), expected)
        for raw, expected in [(0, 'Gering'), (1, 'Mittel'), (2, 'Hoch')]:
            self.assertEqual(labels.value('anno1800', 'SetupSkyscraperMaintenance', [raw]), expected)
        for raw, expected in [(0, 'Mittel'), (1, 'Schwer'), (2, 'Aus')]:
            self.assertEqual(labels.value('anno1800', 'ThirdPartyDifficulty', [raw]), expected)
        for key, raw in [('GameSetupDifficulty', 12), ('SelectedDifficultyPreset', 99),
                         ('SetupInfluence', 4), ('SetupLossCondition', 99)]:
            self.assertIn('setting.unknownValue', labels.value('anno1800', key, [raw], html=True))
        self.assertEqual(self.messages['en']['gameSetting.anno1800.SetupLossCondition.label'], 'Loss condition')
        self.assertEqual(self.messages['en']['gameSetting.anno1800.SelectedDifficultyPreset.value.1'],
                         'Advanced')

    def test_1800_victory_targets_are_amounts_in_both_languages(self):
        targets = {'Monuments': (1, 2, 3), 'Investors': (1, 2500, 5000),
                   'Population': (5000, 10000, 25000), 'Wealth': (250000, 500000, 1000000),
                   'Income': (5000, 10000, 25000)}
        for suffix, amounts in targets.items():
            key = 'SetupVictoryCondition' + suffix
            self.assertEqual(labels.value('anno1800', key, [0]), 'Aus')
            for raw, amount in enumerate(amounts, 1):
                with self.subTest(setting=key, raw=raw):
                    self.assertEqual(labels.value('anno1800', key, [raw]), str(amount))
                    message = self.catalog['games']['anno1800'][key]['values'][str(raw)]['key']
                    self.assertEqual(self.messages['en'][message], str(amount))
                    self.assertIn(message, labels.value('anno1800', key, [raw], html=True))
            self.assertIn('setting.unknownValue', labels.value('anno1800', key, [4], html=True))

    def test_1800_setup_details_hide_dockworkers_and_preserve_raw_paths(self):
        import copy
        from anno1800.tools import analyze_saves as maps
        setup = [(('SetupDistributionWorkforce',), 2),
                 (('SetupDistributionWorkforce', 'value', 'id'), 1),
                 (('SetupInfluence', 'value', 'id'), 1),
                 (('SetupSkyscraperMaintenance', 'value', 'id'), 2),
                 (('ThirdParties', 'Profile'), 73),
                 (('ThirdParties', 'Difficulty', 'value', 'id'), 2),
                 (('SelectedDifficultyPreset', 'value', 'id'), 1),
                 (('SetupVictoryConditionPopulation',), 1),
                 (('UnknownField',), '<raw>')]
        original = copy.deepcopy(setup)
        html = maps.render_setup_settings(setup)
        self.assertNotIn('SetupDistributionWorkforce', html)
        self.assertNotIn('Hafenarbeiter', html)
        for key in ('SetupInfluence', 'SetupSkyscraperMaintenance', 'ThirdPartyDifficulty',
                    'SelectedDifficultyPreset', 'SetupVictoryConditionPopulation'):
            self.assertIn('gameSetting.anno1800.' + key, html)
        self.assertIn('Anne Harlow', html)
        self.assertNotIn('>73</code>', html)
        self.assertIn('&lt;raw&gt;', html)
        self.assertEqual(setup, original)

    def test_1800_traders_have_activation_states_and_pirates_have_difficulty(self):
        from anno1800.tools import analyze_saves as maps
        setup = []
        for profile, raw in [(73, 1), (76, 0), (29, 0), (46, 2), (78, 0)]:
            setup.extend([(('ThirdParties', 'Profile'), profile),
                          (('ThirdParties', 'Difficulty', 'value', 'id'), raw)])
        expected = ['Anne Harlow (Schwer)', 'Jean La Fortune (Mittel)',
                    'Isabel Sarmento (Aktiv)', 'Eli Bleakworth (Inaktiv)', 'Madame Kahina (Aktiv)']
        self.assertEqual(maps.third_party_labels(setup), expected)
        html = maps.render_setup_settings(setup)
        self.assertIn('ThirdPartyDifficulty.value.1', html)
        self.assertIn('ThirdPartyActivation.value.2', html)
        self.assertNotIn('ThirdParties/Difficulty/value/id', html)
        self.assertIn('ThirdPartyActivation.value.0', maps.third_party_labels(setup, html=True)[2])
        # A missing state belongs to its own profile, not to the following entry.
        missing = [(('ThirdParties', 'Profile'), 29),
                   (('ThirdParties', 'Profile'), 73),
                   (('ThirdParties', 'Difficulty', 'value', 'id'), 1)]
        self.assertEqual(maps.third_party_entries(missing), [[29, None], [73, 1]])
        self.assertIn('nicht verfügbar', next(label for label in maps.third_party_labels(missing)
                                             if label.startswith('Isabel Sarmento')))
        shuffled = []
        for profile, raw in [(78, 0), (73, 1), (46, 2)]:
            shuffled.extend([(('ThirdParties', 'Profile'), profile),
                             (('ThirdParties', 'Difficulty', 'value', 'id'), raw)])
        self.assertEqual(maps.third_party_labels(shuffled),
                         ['Anne Harlow (Schwer)', 'Eli Bleakworth (Inaktiv)', 'Madame Kahina (Aktiv)'])
        for profile, raw in [(29, 1), (999999, 0), (73, 9)]:
            unknown = [(('ThirdParties', 'Profile'), profile),
                       (('ThirdParties', 'Difficulty', 'value', 'id'), raw)]
            self.assertIn('setting.unknownValue', maps.third_party_labels(unknown, html=True)[0])
        self.assertEqual(self.messages['en']['gameSetting.anno1800.ThirdPartyActivation.value.0'], 'Active')
        self.assertEqual(self.messages['en']['gameSetting.anno1800.ThirdPartyActivation.value.2'], 'Inactive')

    def test_1800_catalog_summary_keeps_profile_states_after_variant_grouping(self):
        from datetime import datetime, timezone
        from anno1800.tools import analyze_saves as maps
        setup = [(('GameSeed',), 4321), (('SecondParties', 'Participant', 'value', 'id'), 24),
                 (('ThirdParties', 'Profile'), 73),
                 (('ThirdParties', 'Difficulty', 'value', 'id'), 1),
                 (('ThirdParties', 'Profile'), 29),
                 (('ThirdParties', 'Difficulty', 'value', 'id'), 0),
                 (('ActiveDLCs', 'DLC'), 410085)]
        row = dict(setup=setup, source='Spielkonto', path='Demo/example.a7s',
                   stamp=1760000000, time=0, play_ms=1000, campaign_id=123)
        groups = maps.bucket([row])
        with tempfile.TemporaryDirectory() as directory, \
                patch.object(maps, 'ACCOUNT', Path(directory)/'accounts'), \
                patch.object(maps, 'index_game', return_value={}), \
                patch.object(maps, 'map_marker_data', return_value={}), \
                patch.object(maps, 'MapImageNames'):
            result = maps.render_catalog([row], groups, [], Path(directory),
                                         datetime.now(timezone.utc), '0:00:01', [])
            text = (Path(directory)/'map-gallery.html').read_text(encoding='utf-8')
        self.assertTrue(any('Anne Harlow (Schwer)' in str(value) for value in result[0]['settings']))
        # Workbook summary cells contain a combined list rather than separate fields.
        summary = '\n'.join(str(value) for value in result[0]['settings'])
        self.assertIn('Isabel Sarmento (Aktiv)', summary)
        self.assertIn('Dächer der Stadt', summary)
        self.assertIn('Prinzessin Qing', summary)
        self.assertIn('ThirdPartyActivation.value.0', text)
        self.assertIn('setting.anno1800Group.world', text)
        self.assertNotIn('Sarmento (Mittel)', summary)

    def test_1800_seed_is_an_integer_identifier_not_an_unmapped_enum(self):
        from anno1800.tools import analyze_saves as maps
        for raw in (170310379, 0, '00117', -1):
            self.assertEqual(labels.value('anno1800', 'GameSeed', [raw]), str(raw))
            html = maps.render_setup_settings([(('GameSeed',), raw)])
            self.assertIn('gameSetting.anno1800.GameSeed.label', html)
            self.assertIn(f'>{raw}</span>', html)
            self.assertNotIn('setting.unknownValue', html)
        self.assertIn('setting.unknownValue', labels.value('anno1800', 'GameSeed', ['<invalid>'], html=True))
        self.assertIn('&lt;invalid&gt;', labels.value('anno1800', 'GameSeed', ['<invalid>'], html=True))
        self.assertIn('stats.unavailable', labels.value('anno1800', 'GameSeed', [], html=True))
        self.assertEqual(self.messages['en']['gameSetting.anno1800.GameSeed.label'], 'Map seed')

    def test_1800_folder_boundaries_apply_before_campaign_options_and_statistics(self):
        from anno1800.tools import analyze_saves as maps
        def save(folder, stamp, option=None, source='Spielkonto'):
            setup = [(('GameSeed',), 7351)]
            if option is not None: setup.append((('SetupMapType',), option))
            return dict(source=source, path=f'{folder}/{stamp}.a7s', stamp=stamp,
                        time=stamp, campaign_id=1, setup=setup)
        rows = [save('Kartensuche', 1, 1), save('Diverse', 2, 2), save('Kartensuche', 3)]
        groups = maps.bucket(rows)
        self.assertEqual(len(groups), 2)
        self.assertTrue(all(len({maps.save_folder(r) for r in saves}) == 1 for _, saves in groups))
        search = next((setup, saves) for setup, saves in groups if saves[0]['path'].startswith('Kartensuche'))
        self.assertEqual(dict(search[0])[('SetupMapType',)], 1)
        self.assertNotEqual(maps.campaign_key(7351, rows[0]), maps.campaign_key(7351, rows[1]))
        self.assertEqual(maps.save_folder(save('SUB/Folder', 1)), maps.save_folder(save('sub/folder', 2)))
        self.assertNotEqual(maps.save_folder(save('A/Folder', 1)), maps.save_folder(save('B/Folder', 1)))
        self.assertNotEqual(maps.save_folder(save('A/Folder', 1)), maps.save_folder(save('A/Folder', 1, source='Archiv')))
        moved = dict(rows[0], path='Diverse/moved.a7s')
        self.assertEqual(len(maps.bucket([rows[0], moved])), 2)

    def test_1800_detail_dlc_names_reuse_summary_mapping_and_preserve_unknown_ids(self):
        from anno1800.tools import analyze_saves as maps
        setup = [(('ActiveDLCs', 'DLC'), raw) for raw in (*maps.DLC, 999999999)]
        original = list(setup)
        html = maps.render_setup_settings(setup)
        for raw, name in maps.DLC.items():
            self.assertIn(name, html)
            self.assertEqual(maps.dlc_labels([raw]), [name])
            self.assertNotIn(f'>{raw}</code>', html)
        self.assertIn('>999999999</code>', html)
        self.assertIn('setting.unknownValue', html)
        self.assertIn('setting.dlcs', html)
        self.assertNotIn('ActiveDLCs/DLC', html)
        self.assertEqual(setup, original)

    def test_1800_confirmed_internal_types_and_enums_preserve_unknown_values(self):
        for key in ('EnableCampaign', 'EnableScenario', 'CreativeMode', 'Customizable',
                    'SetupLoseConditionIslandHealth'):
            self.assertEqual(labels.value('anno1800', key, [0]), 'Aus')
            self.assertEqual(labels.value('anno1800', key, [1]), 'Ein')
            self.assertIn('unbekannte Zuordnung', labels.value('anno1800', key, [2]))
        for raw, expected in [(0, 'Rettung mit langsamer Liquidation'),
                              (1, 'Rettung mit schneller Liquidation'), (2, 'Bankrott')]:
            self.assertEqual(labels.value('anno1800', 'SetupLossCondition', [raw]), expected)
        for key in ('GameSetupDifficulty', 'SelectedDifficultyPreset'):
            for raw, enum in [(11, 'ScenarioGGJ'), (13, 'Scenario02'), (15, 'Scenario03')]:
                self.assertEqual(labels.value('anno1800', key, [raw]), f'Szenariovoreinstellung ({enum})')
            self.assertIn('unbekannte Zuordnung', labels.value('anno1800', key, [12]))
        self.assertEqual(labels.value('anno1800', 'ActiveMods', [4908997]), '4908997')
        self.assertEqual(labels.value('anno1800', 'ActiveLocalMods', ['My <mod>']), 'My <mod>')
        self.assertIn('My &lt;mod&gt;', labels.value('anno1800', 'ActiveLocalMods', ['My <mod>'], html=True))
        for raw in ('--1', '1.5', '<invalid>'):
            self.assertIn('unbekannte Zuordnung', labels.value('anno1800', 'ActiveMods', [raw]))
        self.assertIn('unbekannte Zuordnung', labels.value('anno1800', 'PeerCount', [16]))

    def test_1800_region_and_participant_references_use_separate_identity_namespaces(self):
        from anno1800.tools import analyze_saves as maps
        setup = [(('Maps', 'Asset'), 180023), (('Maps', 'Asset'), 999999),
                 (('SecondParties', 'Participant', 'value', 'id'), 29),
                 (('SecondParties', 'Participant', 'value', 'id'), 72),
                 (('SecondParties', 'Participant', 'value', 'id'), 999999)]
        html = maps.render_setup_settings(setup)
        self.assertIn('Alte Welt', html)
        self.assertIn('Artur Gasparov', html)
        self.assertIn('Dr. Hugo Mercier', html)
        self.assertNotIn('Isabel Sarmento', html)
        self.assertEqual(html.count('data-i18n="setting.unknownValue"'), 2)
        self.assertIn('<span data-i18n-ignore>Artur Gasparov</span>', html)

    def test_1800_identity_lists_use_commas_and_keep_localised_states(self):
        from html.parser import HTMLParser
        from anno1800.tools import analyze_saves as maps

        class Text(HTMLParser):
            def __init__(self, source):
                super().__init__()
                self.parts = []
                self.feed(source)

            def handle_data(self, data):
                self.parts.append(data)

        setup = [(('ThirdParties', 'Profile'), 73),
                 (('ThirdParties', 'Difficulty', 'value', 'id'), 2),
                 (('ThirdParties', 'Profile'), 29),
                 (('ThirdParties', 'Difficulty', 'value', 'id'), 0)]
        result = maps.setting_list(maps.third_party_labels(setup, html=True))
        self.assertEqual(''.join(Text(result).parts), 'Anne Harlow (Aus), Isabel Sarmento (Aktiv)')
        self.assertIn('ThirdPartyDifficulty.value.2', result)
        self.assertIn('ThirdPartyActivation.value.0', result)
        self.assertNotIn('<ul', result)
        self.assertEqual(maps.setting_list([]), '')

    def test_1800_setup_groups_follow_menu_sections_without_losing_unknown_leaves(self):
        from anno1800.tools import analyze_saves as maps
        setup = [(('PeerCount',), 16), (('SetupVictoryConditionPopulation',), 1),
                 (('SetupStartShips',), 1), (('SetupRevenue',), 0),
                 (('GameSeed',), 170310379), (('EnableCampaign',), 1),
                 (('SecondParties', 'Participant', 'value', 'id'), 23),
                 (('SetupDistributionWorkforce',), 1), (('FutureOption',), '<raw>')]
        original = list(setup)
        html = maps.render_setup_settings(setup)
        order = [html.index('setting.anno1800Group.' + name) for name in
                 ('world', 'characters', 'features', 'start', 'victory', 'general', 'additional')]
        self.assertEqual(order, sorted(order))
        self.assertEqual(html.count('<section class="setup-group">'), 7)
        self.assertEqual(html.count('<dt>'), 8)
        additional = html[html.index('setting.anno1800Group.additional'):]
        self.assertIn('PeerCount', additional)
        self.assertIn('&lt;raw&gt;', additional)
        self.assertEqual(additional.count('data-i18n="setting.unknownValue"'), 2)
        self.assertNotIn('SetupDistributionWorkforce', html)
        self.assertEqual(setup, original)

    def test_menu_groups_preserve_rows_and_unknown_values_for_each_game(self):
        from html.parser import HTMLParser
        from shared import anno_game_settings as settings

        class Groups(HTMLParser):
            def __init__(self, page):
                super().__init__()
                self.groups = {}
                self.current = None
                self.feed(page)

            def handle_starttag(self, tag, attrs):
                key = dict(attrs).get('data-i18n', '')
                if 'Group.' in key:
                    self.current = key.rsplit('.', 1)[-1]
                    self.groups[self.current] = []

            def handle_data(self, data):
                if self.current:
                    self.groups[self.current].append(data)

        cases = {
            'anno117': [('SetupTaxes', 'balance'), ('SetupDistributionWorkforce', 'start'),
                        ('SetupVolcanoIncidents', 'world'), ('SetupStartEmperor', 'emperor'),
                        ('FutureOption', 'additional')],
            'anno1404': [('WorldSize', 'world'), ('InitialTreaty', 'players'),
                         ('StartSituation', 'start'), ('Espionage', 'start'),
                         ('FutureOption', 'additional')],
        }
        for game, pairs in cases.items():
            rows = [(key, f'<div><dt>{key}</dt><dd>&lt;raw-{key}&gt;</dd></div>') for key, _ in reversed(pairs)]
            result = settings.grouped_rows(game, rows)
            parsed = Groups(result)
            for key, group in pairs:
                self.assertIn(key, parsed.groups[group])
                self.assertIn(f'<raw-{key}>', parsed.groups[group])
                self.assertEqual(result.count(f'<dt>{key}</dt>'), 1)
            self.assertEqual(result.count('<section class="setup-group">'), len(parsed.groups))

    def test_grouped_settings_follow_verified_menu_sources_for_all_games(self):
        from html.parser import HTMLParser
        from shared import anno_game_settings as settings

        class Menu(HTMLParser):
            def __init__(self, source):
                super().__init__()
                self.groups = []
                self.rows = []
                self.feed(source)

            def handle_starttag(self, tag, attrs):
                attrs = dict(attrs)
                if 'Group.' in attrs.get('data-i18n', ''):
                    self.groups.append([attrs['data-i18n'].rsplit('.', 1)[-1], []])
                if 'data-setting' in attrs:
                    self.groups[-1][1].append(attrs['data-setting'])

        fixtures = json.loads((ROOT/'tests/fixtures/setup_menu_order.json').read_text(encoding='utf-8'))
        for game, fixture in fixtures.items():
            expected = fixture['groups']
            keys = [key for _, group in expected for key in group]
            rows = [(key, f'<div data-setting="{key}"><dt>{key}</dt><dd>value</dd></div>') for key in reversed(keys)]
            rows.insert(0, ('FutureOption', '<div data-setting="FutureOption"><dt>Future</dt><dd>raw</dd></div>'))
            page = settings.grouped_rows(game, rows)
            with self.subTest(game=game, source=fixture['source']):
                self.assertEqual(Menu(page).groups, expected + [['additional', ['FutureOption']]])
                self.assertEqual(page.count('data-setting='), len(keys) + 1)

    def test_117_export_groups_generated_and_saved_settings_without_repeating_identical_leaves(self):
        import copy
        from datetime import datetime, timezone
        from anno117.tools import analyze_saves as maps
        row = dict(identity=[7, 1, 'Sandkasten'], source='source', links=[],
                   generated=[dict(guid=3245, generation=dict(mapSize=1, islandSize=0))],
                   display_setup=dict(SetupFertility=(0,), SetupStartSessionIslandSize=(2,)),
                   sizes=[('Latium', 100, 200)], raw=dict(SetupFertility=[0], SetupStartSessionIslandSize=[2],
                   SetupTaxes=[0], SetupStartGoods=[0], FutureOption=['<raw>']),
                   profile_names=['Example'], profiles='Example', sort=dict(first=1, latest=2, totalTime=0),
                   settings=[1])
        victory = {'SetupVictoryCondition' + suffix: [number % 4]
                   for number, suffix in enumerate(('Monuments', 'Investors', 'Population',
                                                    'Wealth', 'Income', 'AllOrOne', 'Diplomacy'))}
        row['raw'].update(victory)
        original = copy.deepcopy(row)
        with tempfile.TemporaryDirectory() as directory:
            maps.write_html([row], 1, Path(directory), datetime.now(timezone.utc), '0:00:00', [])
            page = (Path(directory)/'map-gallery.html').read_text(encoding='utf-8').split('<script')[0]
        for group in ('balance', 'start', 'world', 'additional'):
            self.assertIn('setting.anno117Group.' + group, page)
        self.assertEqual(page.count('<dt><span data-i18n="gameSetting.anno117.SetupFertility.label"'), 1)
        self.assertIn('gameSetting.anno117.GeneratedIslandSize.label', page)
        self.assertIn('gameSetting.anno117.SetupStartSessionIslandSize.label', page)
        self.assertIn('&lt;raw&gt;', page)
        self.assertNotIn('gameSetting.anno117.SetupVictoryCondition', page)
        self.assertEqual(row, original)

    def test_victory_settings_are_hidden_only_for_117_and_do_not_leave_empty_groups(self):
        from shared import anno_game_settings as settings
        rows = [('SetupVictoryCondition' + suffix, settings.row('anno117', 'SetupVictoryCondition' + suffix, [99]))
                for suffix in ('Monuments', 'Investors', 'Population', 'Wealth', 'Income', 'AllOrOne', 'Diplomacy')]
        original = list(rows)
        page = settings.grouped_rows('anno117', rows)
        self.assertNotIn('SetupVictoryCondition', page)
        self.assertNotIn('<section', page)
        self.assertEqual(rows, original)
        for game in ('anno1800', 'anno1404'):
            page = settings.grouped_rows(game, rows)
            for _, row in rows:
                self.assertIn(row, page)

    def test_1404_grouping_preserves_mode_filters_and_map_information(self):
        from shared.anno_map_catalog import render_grid_page
        values = [None] * 19
        values[0], values[2], values[3], values[5], values[6], values[7] = 7, 'Endlosspiel', 'History', 1, 'Example', 'Bente'
        values[17], values[18] = '100 × 200', 12
        raw = dict(StartCredit='1', MissionDifficulty='2', EnableTraderQuests='1', RandomMap='1')
        for mode in (0, 4, 1):
            row = dict(values=values, raw_settings=raw, mode=mode, editions=['History'], profiles=['Example'],
                       timestamp=2, oldest=1, totals=dict(play_ms=1000, campaigns=1), image='map.png')
            payload = dict(rows=[row], ranking=[], editions={'History': 1}, updated='now', total='0:00:01', note='', sources=[])
            page = render_grid_page(payload, str).split('<script')[0]
            self.assertIn('class="map-settings"', page)
            self.assertIn('setting.anno1404Group.world', page)
            self.assertIn('setting.anno1404Group.players', page)
            self.assertIn('100 × 200', page)
            self.assertIn('>12</dd>', page)
            self.assertNotIn('gameSetting.anno1404.EnableTraderQuests.label', page)
            self.assertNotIn('gameSetting.anno1404.RandomMap.label', page)
            self.assertEqual('gameSetting.anno1404.StartCredit.label' in page, mode == 0)
            self.assertEqual('gameSetting.anno1404.MissionDifficulty.label' in page, mode == 4)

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
                    patch.object(maps, 'binary_fields', return_value=iter(())), \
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
            root = Path(directory).resolve()
            output, stage = root/'output', root/'stage'
            output.mkdir()
            stage.mkdir()
            cached_source = root/'saves'/'fixture.sww'
            cached_source.parent.mkdir()
            cached_source.write_bytes(b'fixture')
            stat = cached_source.stat()
            fresh = dict(fresh, map='map-images/map.png', map_variants={})
            image = b'existing image'
            for folder in (output, stage):
                (folder / 'map-images').mkdir()
                (folder / fresh['map']).write_bytes(image)
            cases = [(version, False) for version in (5, 8, 9, 10, maps.CACHE_VERSION)]
            for version, verified in [*cases, (maps.CACHE_VERSION, True)]:
                obsolete = dict(fresh, display_settings={'RandomMap': '0', 'StartCredit': '3'})
                entry = dict(fingerprint=[stat.st_mtime_ns, stat.st_size], data=obsolete)
                if verified:
                    entry['image_digests'] = {'map.png': hashlib.sha256(image).hexdigest()}
                (output/maps.CACHE).write_text(json.dumps(dict(version=version,
                    renderer=maps.MAP_RENDER_VERSION, stable_images=1,
                    preview_signature=maps.island_previews()[1],
                    files={str(cached_source.resolve()): entry})), encoding='utf-8')
                with self.subTest(version=version, verified=verified), \
                        patch.object(maps, 'cached_report_file', return_value=output/maps.CACHE), \
                        patch.object(maps, 'MapImageNames') as images, \
                        patch.object(maps, 'read_save', return_value=fresh) as read:
                    saves, count = maps.collect([cached_source.parent], stage, output, False)
                    self.assertEqual(count, 1)
                    self.assertEqual(saves[0]['variant'], fresh['variant'])
                    if version != maps.CACHE_VERSION:
                        self.assertEqual(saves[0]['display_settings'], fresh['display_settings'])
                        self.assertTrue(any(call.kwargs.get('render') is False for call in read.call_args_list))
                    elif verified:
                        read.assert_not_called()
                    else:
                        read.assert_called_once()
                        self.assertNotIn('metadata_only', read.call_args.kwargs)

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
