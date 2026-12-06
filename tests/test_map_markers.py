"""Only mark explicitly identified special islands, independent of their numbers."""
import importlib.util
from pathlib import Path
import unittest

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('map_markers', ROOT / 'shared/anno_map_markers.py')
markers = importlib.util.module_from_spec(spec)
spec.loader.exec_module(markers)


class MapMarkerTests(unittest.TestCase):
    def test_overflow_legend_uses_columns_with_equal_dimensions_for_all_ownership_views(self):
        from unittest.mock import patch
        source = Image.new('RGB', (1048, 1100), '#483a2b')
        ImageDraw.Draw(source).rectangle((24, 56, 1023, 1055), fill='#366d7c')
        font = ImageFont.load_default(size=23)
        entries = [(dict(role='barter', name=f'Bergkloster {i} · Bruder Hilarius'), 100, 100) for i in range(29)]
        rivals = [dict(name='Another player '+str(i), color='#22bb55') for i in range(3)]
        reserve = ['Eigene Inseln', *[p['name'] for p in rivals]]
        sizes = []
        for own, others in ((False, False), (True, False), (False, True), (True, True)):
            with patch.object(markers, 'draw_legend', wraps=markers.draw_legend) as legend, \
                    patch.object(markers, 'draw_owned_flag', wraps=markers.draw_owned_flag) as flags:
                image = markers.landscape_sheet(source, (24, 56, 1024, 1056), entries, font,
                    '#483a2b', '#366d7c', '#ddcc44' if own else None,
                    other_players=rivals if others else (), legend_reserve=reserve)
            sizes.append(image.size)
            self.assertGreater(image.width, 1430)
            self.assertEqual(image.height, 1100)
            self.assertEqual(legend.call_count, 2)
            shown = []
            for call in legend.call_args_list:
                draw, actual_entries, _, actual_font, width, scale = call.args
                shown.extend(actual_entries)
                self.assertLessEqual(56+markers.legend_height(draw, actual_entries, actual_font, width, scale), 1056)
                self.assertGreaterEqual(actual_font.size, 16)
            self.assertEqual(shown, entries)
            self.assertEqual([c.kwargs['first_number'] for c in legend.call_args_list],
                             [1, len(legend.call_args_list[0].args[1])+1])
            self.assertEqual(image.crop((24, 56, 1024, 1056)).tobytes(), source.crop((24, 56, 1024, 1056)).tobytes())
            if flags.call_args:
                self.assertLess(flags.call_args.args[1][1]+16, image.height-44)
        self.assertEqual(len(set(sizes)), 1)

    def test_map_title_keeps_seed_and_complete_filename_within_header(self):
        from unittest.mock import patch
        draw = ImageDraw.Draw(Image.new('RGB', (400, 62)))
        filename = 'Session Backup with a long name.a7s'
        with patch.object(draw, 'text', wraps=draw.text) as text:
            markers.draw_map_title(draw, 'Alte Welt', 12345, filename,
                                   ImageFont.load_default(size=28), (24, 12), 352, 'white')
        args, kwargs = text.call_args
        self.assertEqual(args[1], 'Alte Welt - 12345 - '+filename)
        self.assertLessEqual(draw.textlength(args[1], font=kwargs['font']), 352)

    def test_crowded_neutral_legend_fits_without_resizing_the_world(self):
        from unittest.mock import patch
        font = ImageFont.load_default(size=23)
        source = Image.new('RGB', (1048, 1100), '#483a2b')
        entries = [(dict(role='barter', name='Bergkloster · Bruder Hilarius'), 100, 100)] * 11
        rivals = [dict(name='Another player '+str(i), color='#22bb55') for i in range(3)]
        with patch.object(markers, 'draw_legend', wraps=markers.draw_legend) as legend, \
                patch.object(markers, 'draw_owned_flag', wraps=markers.draw_owned_flag) as flags:
            image = markers.landscape_sheet(source, (24, 56, 1024, 1056), entries, font,
                                           '#483a2b', '#366d7c', '#ddcc44', other_players=rivals)
        self.assertEqual(image.size, (1430, 1100))
        self.assertLess(legend.call_args.args[3].size, 23)
        self.assertGreaterEqual(legend.call_args.args[3].size, 12)
        self.assertLess(flags.call_args.args[1][1]+16, 1056)

    def test_enbesa_quest_profiles_have_a_separate_role_and_nate_remains_a_trader(self):
        data = b'''<Assets>
        <Asset><Values><Standard><GUID>119051</GUID></Standard><ThirdParty/><Trader/>
          <Text><LocaText><English><Text>Ketema</Text></English></LocaText></Text></Values></Asset>
        <Asset><BaseAssetGUID>119051</BaseAssetGUID><Values><Standard><GUID>120282</GUID></Standard>
          <Trader><GoodsTrader>0</GoodsTrader></Trader></Values></Asset>
        <Asset><BaseAssetGUID>120282</BaseAssetGUID><Values><Standard><GUID>120283</GUID></Standard>
          <Trader><ShipTrader>1</ShipTrader></Trader></Values></Asset>
        <Asset><BaseAssetGUID>120282</BaseAssetGUID><Values><Standard><GUID>120284</GUID></Standard></Values></Asset>
        <Asset><Values><Standard><GUID>77</GUID></Standard><ThirdParty/><Trader/><ItemCrafter/>
          <Text><LocaText><English><Text>Old Nate</Text></English></LocaText></Text></Values></Asset>
        <Asset><BaseAssetGUID>77</BaseAssetGUID><Values><Standard><GUID>117422</GUID></Standard>
          <Trader><GoodsTrader>0</GoodsTrader></Trader></Values></Asset>
        </Assets>'''
        result = markers.special_island_data(data)
        self.assertEqual(set(result['npcs']), {'119051', '77', '117422', '120282', '120283', '120284'})
        for guid in ('120282', '120283', '120284'):
            self.assertEqual(result['npcs'][guid]['role'], 'quest')
        self.assertEqual(markers.MARKERS['quest'][2], 'Quest')
        self.assertNotEqual(markers.MARKERS['quest'][1], markers.MARKERS['trader'][1])
        self.assertEqual(result['npcs']['119051']['role'], 'trader')
        self.assertEqual(result['npcs']['117422'], dict(name='Old Nate', role='trader'))

    def test_1800_sparse_palette_dataset_and_guid_texts_resolve_inherited_traders(self):
        data = b'''<Assets>
        <Asset><Values><Standard><GUID>77</GUID></Standard><ThirdParty/><Trader/><Text/>
          <ParticipantColors><Color14><ParticipantColor>-689152</ParticipantColor></Color14></ParticipantColors>
        </Values></Asset>
        <Asset><BaseAssetGUID>77</BaseAssetGUID><Values><Standard><GUID>117422</GUID></Standard><Text/></Values></Asset>
        <Asset><Values><Standard><GUID>100684</GUID></Standard><ItemCrafterBuilding/></Values></Asset>
        </Assets>'''
        texts = b'<TextExport><Texts><Text><GUID>77</GUID><Text>Alter Nate</Text></Text><Text><GUID>999</GUID><Text>Unrelated description</Text></Text></Texts></TextExport>'
        datasets = b'<DataSets><DataSet><Name>ParticipantColors</Name><Items><Item><Name>Color14</Name><Id>17</Id></Item></Items></DataSet></DataSets>'
        result = markers.special_island_data(data, texts, datasets)
        self.assertEqual(result['color_ids'], {'17': 'Color14'})
        self.assertEqual(result['colors']['Color14'], '#f57c00')
        self.assertEqual(result['npcs']['117422'], dict(name='Alter Nate', role='trader'))
        self.assertEqual(result['crafting_buildings'], [100684])

    def test_1800_palette_and_profile_colour_names_join_without_a_hardcoded_palette(self):
        data = b'''<Assets><Asset><Values><Standard><GUID>2002447</GUID></Standard>
          <Colors><Color1><ParticipantColor>-13807416</ParticipantColor></Color1></Colors>
          </Values></Asset><Asset><Values><Standard><GUID>11</GUID></Standard>
          <ConstructionAI/><Profile><DefaultColor>Color1</DefaultColor></Profile>
          <Text><LocaText><English><Text>Rival</Text></English></LocaText></Text>
          </Values></Asset></Assets>'''
        result = markers.special_island_data(data)
        self.assertEqual(result['colors']['Color1'], '#2d50c8')
        self.assertEqual(result['players']['11']['color_guid'], 'Color1')

    def test_player_flags_have_a_larger_colour_area_and_both_light_and_dark_edges(self):
        image = Image.new('RGB', (80, 80), '#889988')
        markers.draw_owned_flag(ImageDraw.Draw(image), (25, 40), '#22bb55')
        colors = image.getcolors()
        self.assertGreater(dict((color, count) for count, color in colors)[(34, 187, 85)], 170)
        self.assertIn((255, 255, 255), [color for _, color in colors])
        self.assertIn((16, 33, 42), [color for _, color in colors])
        self.assertEqual(image.getpixel((79, 79)), (136, 153, 136))

    def test_rival_profiles_inherit_ai_and_colour_but_exclude_neutral_participants(self):
        data = b'''<Assets>
        <Asset><Values><Standard><GUID>1</GUID></Standard><ConstructionAI/>
          <Participant><DefaultColor>12</DefaultColor></Participant></Values></Asset>
        <Asset><BaseAssetGUID>1</BaseAssetGUID><Values><Standard><GUID>2</GUID></Standard>
          <Text><OasisId>42</OasisId></Text></Values></Asset>
        <Asset><BaseAssetGUID>2</BaseAssetGUID><Values><Standard><GUID>3</GUID></Standard>
          <ThirdParty/><Text><OasisId>42</OasisId></Text></Values></Asset>
        <Asset><BaseAssetGUID>2</BaseAssetGUID><Values><Standard><GUID>4</GUID></Standard>
          <Trader/><Text><OasisId>42</OasisId></Text></Values></Asset>
        </Assets>'''
        texts = b'<Root><Texts><Text><LineId>42</LineId><Text>Rival Name</Text></Text></Texts></Root>'
        self.assertEqual(markers.special_island_data(data, texts)['players'],
                         {'2': {'name': 'Rival Name', 'color_guid': '12'}})

    def test_player_colour_is_resolved_from_the_games_ui_argb_value(self):
        data = b'<Assets><Asset><Values><Standard><GUID>120095</GUID></Standard><ParticipantColor><ParticipantUIColor><None>-16736672</None></ParticipantUIColor></ParticipantColor></Values></Asset></Assets>'
        self.assertEqual(markers.special_island_data(data)['colors']['120095'], '#009e60')

    def test_landscape_sheet_preserves_three_margins_and_centres_a_rectangular_view(self):
        source = Image.new('RGB', (28, 24), 'green')
        draw = ImageDraw.Draw(source)
        draw.rectangle((0, 0, 27, 5), fill='blue')
        draw.rectangle((4, 6, 23, 15), fill='red')
        result = markers.landscape_sheet(source, (4, 6, 24, 16), [],
                                         ImageFont.load_default(), 'black', 'yellow')
        self.assertEqual(result.size, (44, 34))
        self.assertEqual(result.getpixel((4, 6)), (255, 255, 0))
        self.assertEqual(result.getpixel((4, 11)), (255, 0, 0))
        self.assertEqual(result.getpixel((23, 20)), (255, 0, 0))
        self.assertEqual(result.getpixel((4, 25)), (255, 255, 0))
        self.assertEqual(result.getpixel((4, 26)), (0, 128, 0))
        self.assertEqual(result.getpixel((4, 0)), (0, 0, 255))
        self.assertEqual(result.getpixel((43, 0)), (0, 0, 0))

    def test_117_requires_an_explicit_special_island_path(self):
        for province in ('roman', 'celtic'):
            for role in ('pirate', 'trader'):
                path = f'data/base/provinces/{province}/islands/3rdparty/{province}_island_3rdparty_{role}_01.a7m'
                self.assertEqual(markers.island_role_117(path.upper().replace('/', '\\')), role)
        for path in ('islands/pool/roman_island_large_04.a7m',
                     'islands/campaign/roman_island_campaign_player_01.a7m',
                     'islands/3rdparty/unknown.a7m', 'islands/pool/fake_3rdparty_pirate_01.a7m'):
            self.assertIsNone(markers.island_role_117(path))

    def test_1800_reads_roles_from_metadata_and_excludes_unknown_types(self):
        records = [('a.a7m', 'PirateIsland', 'Pirate'),
                   ('b.a7m', 'ThirdParty', 'Trader'),
                   ('c.a7m', 'Starter', 'Human0'),
                   ('d.a7m', 'ThirdParty', '')]
        data = '<Assets>' + ''.join(
            '<Asset><Values><RandomIsland><FilePath>' + path + '</FilePath><IslandType>'
            + kind + '</IslandType><ThirdPartyParticipant>' + party
            + '</ThirdPartyParticipant></RandomIsland></Values></Asset>'
            for path, kind, party in records) + '</Assets>'
        self.assertEqual(markers.special_island_data(data.encode())['islands'], {
            'a.a7m': {'role': 'pirate', 'name': 'Name unbekannt'},
            'b.a7m': {'role': 'trader', 'name': 'Name unbekannt'}})

    def test_names_join_to_game_texts_for_both_profile_reference_formats(self):
        data = b'''<Assets>
        <Asset><Values><Standard><GUID>123</GUID></Standard><Text><OasisId>-42</OasisId></Text></Values></Asset>
        <Asset><Values><Standard><GUID>456</GUID></Standard><Text><LocaText><English><Text>Anne Harlow</Text></English></LocaText></Text><Profile><ParticipantID>ThirdPartyPirate</ParticipantID></Profile></Values></Asset>
        <Asset><Values><RandomIsland><FilePath>roman.a7m</FilePath><IslandType>ThirdParty</IslandType><ThirdPartyProfile>123</ThirdPartyProfile></RandomIsland></Values></Asset>
        <Asset><Values><RandomIsland><FilePath>moderate.a7m</FilePath><IslandType>PirateIsland</IslandType><ThirdPartyParticipant>ThirdPartyPirate</ThirdPartyParticipant></RandomIsland></Values></Asset>
        </Assets>'''
        texts = b'<Root><Texts><Text><LineId>-42</LineId><Text>Diana</Text></Text></Texts></Root>'
        result = markers.special_island_data(data, texts)['islands']
        self.assertEqual(result['roman.a7m'], {'role': 'trader', 'name': 'Diana'})
        self.assertEqual(result['moderate.a7m'], {'role': 'pirate', 'name': 'Anne Harlow'})

    def test_markers_have_distinct_colours_and_do_not_touch_unrelated_terrain(self):
        image = Image.new('RGB', (230, 80), '#214655')
        draw = ImageDraw.Draw(image)
        markers.draw_markers(draw, [({'role': 'pirate', 'name': 'Pirate'}, 30, 30),
                                    ({'role': 'trader', 'name': 'Trader'}, 100, 30),
                                    ({'role': 'quest', 'name': 'Quest'}, 170, 30)], ImageFont.load_default())
        self.assertNotEqual(image.getpixel((30, 24)), image.getpixel((100, 24)))
        self.assertNotEqual(image.getpixel((170, 24)), image.getpixel((100, 24)))
        self.assertEqual(image.getpixel((159, 79)), (33, 70, 85))


if __name__ == '__main__':
    unittest.main()
