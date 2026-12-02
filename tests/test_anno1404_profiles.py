"""Resolve unnamed scenario participants without changing profile identities."""
from pathlib import Path
import unittest
from unittest.mock import patch
from xml.etree import ElementTree as ET

from anno1404.tools import analyze_saves as maps


class ComputerProfileNameTests(unittest.TestCase):
    def configured(self, profile='1645026', identity='1', name='', role='Computer'):
        node = ET.Element('i')
        for key, text in [('Profile', profile), ('PlayerId', identity), ('Name', name)]:
            ET.SubElement(node, key).text = text
        kind = ET.SubElement(node, 'Type')
        if role.isdigit():
            kind.text = role
        else:
            ET.SubElement(kind, 'PlayerType').text = role
        return node

    def runtime(self, *participants):
        path = ['WorldConfig', 'm_GameEngine', 'm_Players']
        rows = []
        for identity, profile, name, encoding in participants:
            rows.append((path, 'i', b'', False))
            for key, text in [('m_PlayerID', identity), ('m_ProfileGUID', profile)]:
                rows.append((path+['i'], key, text.encode('utf-8'), True))
            rows.append((path+['i'], 'm_Name', name.encode(encoding), encoding == 'utf-8'))
        return rows

    def test_scenario_profiles_use_saved_utf8_and_utf16_names(self):
        expected = {'1645026': 'Giovanni di Mercante', '1645002': 'Karim',
                    '1645028': 'Guy Forcas', '1645000': 'Lord Richard Northburgh'}
        configured = [self.configured(profile=profile, identity=str(i))
                      for i, profile in enumerate(expected, 1)]
        rows = self.runtime(*[(str(i), profile, name, 'utf-16le' if i % 2 else 'utf-8')
                              for i, (profile, name) in enumerate(expected.items(), 1)])
        with patch.object(maps, 'binary_fields', return_value=iter(rows)):
            self.assertEqual(maps.computer_profile_names(configured, b'data'), expected)
        self.assertEqual([node.findtext('Name') for node in configured], ['', '', '', ''])

    def test_existing_names_are_preserved_without_scanning_runtime(self):
        configured = [self.configured(name='Custom <captain> & crew', role='2'),
                      self.configured(profile='1650011', identity='0', name='Human', role='Human')]
        with patch.object(maps, 'binary_fields') as scan:
            self.assertEqual(maps.computer_profile_names(configured, b'data'),
                             {'1645026': 'Custom <captain> & crew'})
            scan.assert_not_called()

    def test_unknown_profiles_and_conflicting_slots_are_not_guessed(self):
        for rows in [[], self.runtime(('2', '1645026', 'Different slot', 'utf-8')),
                     self.runtime(('1', '999999', 'Different profile', 'utf-8')),
                     self.runtime(('1', '1645026', '', 'utf-8')),
                     self.runtime(('1', '1645026', 'First', 'utf-8'),
                                  ('1', '1645026', 'Second', 'utf-8'))]:
            with self.subTest(rows=rows), patch.object(maps, 'binary_fields', return_value=iter(rows)):
                self.assertEqual(maps.computer_profile_names([self.configured()], b'data'),
                                 {'1645026': 'Profil 1645026'})
        rows = self.runtime(('1', '1645026', 'First', 'utf-8'),
                            ('2', '1645026', 'Second', 'utf-8'))
        with patch.object(maps, 'binary_fields', return_value=iter(rows)):
            self.assertEqual(maps.computer_profile_names([self.configured(identity='')], b'data'),
                             {'1645026': 'Profil 1645026'})

    def test_unique_profile_can_resolve_missing_metadata_slot(self):
        rows = self.runtime(('1', '1645026', 'Giovanni di Mercante', 'utf-16le'))
        with patch.object(maps, 'binary_fields', return_value=iter(rows)):
            self.assertEqual(maps.computer_profile_names([self.configured(identity='')], b'data'),
                             {'1645026': 'Giovanni di Mercante'})

    def test_read_save_uses_runtime_name_without_changing_variant_or_raw_settings(self):
        game = ET.fromstring('<Root><Seed>19412</Seed><GameType>1</GameType>'
                            '<ScenarioID>6</ScenarioID><GameTypeVariation>41315000</GameTypeVariation>'
                            '<FactionInfos/></Root>')
        player = self.configured()
        game.find('FactionInfos').append(player)
        stats = b'<Version>3</Version><PlayingTimeMilliSec>0</PlayingTimeMilliSec>'
        rows = self.runtime(('1', '1645026', 'Giovanni di Mercante', 'utf-16le'))
        saves = []
        for name in ('', 'Giovanni di Mercante'):
            player.find('Name').text = name
            archive = {'game2.xml': ET.tostring(game), 'stats.xml': stats, 'save.sww': b'data'}
            with patch.object(maps, 'read_archive', return_value=archive), \
                    patch.object(maps, 'binary_fields', return_value=iter(rows)), \
                    patch.object(maps, 'read_land', return_value=(1280, 1280, [('island',)], None)):
                saves.append(maps.read_save(Path('fixture.sww'), Path('.'), Path('.'), render=False))
        self.assertEqual(saves[0]['computers'], ['Giovanni di Mercante'])
        self.assertEqual(saves[0]['computers'], saves[1]['computers'])
        self.assertEqual(saves[0]['settings'], saves[1]['settings'])
        self.assertEqual(saves[0]['variant'], saves[1]['variant'])


if __name__ == '__main__':
    unittest.main()
