"""Use runtime DDS graphics consistently and reuse matching decoded terrain."""
from io import BytesIO
import importlib.util
from pathlib import Path
import sys
import struct
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('map117_terrain', ROOT / 'anno117/tools/analyze_saves.py')
maps = importlib.util.module_from_spec(spec)
with patch.object(sys, 'path', sys.path.copy()):
    spec.loader.exec_module(maps)


ISLAND = 'islands/roman_island_continental_01/roman_island_continental_01.a7m'
KEY = 'islands/roman_island_continental_01/_gamedata/roman_island_continental_01/gamemapimage'


def graphic(color):
    stream = BytesIO()
    Image.new('RGBA', (24, 24), color).save(stream, format='PNG')
    return stream.getvalue()


def mapper(root):
    result = maps.Maps.__new__(maps.Maps)
    result.directory = root / 'images'
    result.cache_directory = root / 'cache'
    result.assets = {KEY + '_0.dds': (str(root / 'game.rda'), 'dds'),
                     KEY + '.png': (str(root / 'game.rda'), 'png')}
    return result


class TerrainGraphicsTests(unittest.TestCase):
    def test_first_demo_exposes_settled_rivals_in_both_island_regions(self):
        regions = list(maps.maps_for(ROOT/'anno117/demo/saves/Demo-01/demo-01.a8s'))
        self.assertEqual(maps.read_save(ROOT/'anno117/demo/saves/Demo-01/demo-01.a8s')['seed'], 6936)
        owners_by_region = {}
        for region in regions:
            if region['guid'] in (3245, 6627):
                owners = {area['profile'] for area in region['ownership']['other_areas']}
                owners_by_region[region['guid']] = owners
                self.assertIn(31101, owners)
                self.assertEqual(region['ownership']['colors']['31099'], 91306)
                self.assertEqual(region['ownership']['colors']['31101'], 91307)
        self.assertEqual(set(owners_by_region), {3245, 6627})
        self.assertIn(31099, owners_by_region[3245])

    def test_demo_ownership_uses_current_player_colour_and_only_owned_areas(self):
        regions = list(maps.maps_for(ROOT/'anno117/demo/saves/Demo-03/demo-03.a8s'))
        self.assertEqual([(r['guid'], len(r['ownership']['areas'])) for r in regions],
                         [(3245, 2), (6627, 0), (149679, 6)])
        self.assertTrue(all(r['ownership']['color_guid'] == 120095 for r in regions))
        campaign = list(maps.maps_for(ROOT/'anno117/demo/saves/Demo-02/demo-02.a8s'))
        self.assertEqual(campaign[0]['ownership']['color_guid'], 91304)
        self.assertEqual(len(campaign[0]['ownership']['areas']), 1)

    def test_ambiguous_players_or_colours_do_not_produce_owned_markers(self):
        color = (('CorporationProfile', 'SetupSlots', 'Slot', 'ColorGuid'), struct.pack('<I', 12))
        for peers, colors in ((2, [color]), (1, [color, (color[0], struct.pack('<I', 13))])):
            header = [(('CorporationProfile', 'UsedPeerCount'), struct.pack('<I', peers)), *colors]
            with patch.object(maps, 'fields', side_effect=lambda raw: iter(header if raw == b'header' else [])):
                self.assertIsNone(maps.single_player_color(b'header', b'data'))

    def test_single_player_colour_ignores_ai_slot_colours(self):
        base = ('CorporationProfile', 'SetupSlots', 'Slot')
        header = [(('CorporationProfile', 'UsedPeerCount'), struct.pack('<I', 1))]
        for slot, color in ((0, 91304), (1, 91307), (2, 91306)):
            header.extend([(base+('ID', 'id'), struct.pack('<H', slot)),
                           (base+('ColorGuid',), struct.pack('<I', color))])
        with patch.object(maps, 'fields', side_effect=lambda raw: iter(header if raw == b'header' else [])):
            self.assertEqual(maps.single_player_color(b'header', b'data'), 91304)

    def test_settled_area_flags_require_buildings_belonging_to_each_current_owner(self):
        base = ('GameSessionManager', 'AreaInfo', '[]')
        entries = [(base, struct.pack('<I', 7)), (base+('OwnerProfile',), struct.pack('<I', 41)),
                   (base, struct.pack('<I', 8)), (base+('OwnerProfile',), struct.pack('<I', 42))]
        for area, owner, building, position in [(7, 41, True, (100, 0, 200)),
                                                 (7, 42, True, (900, 0, 900)),
                                                 (7, 41, False, (800, 0, 800)),
                                                 (8, 41, True, (700, 0, 700)),
                                                 (8, 42, True, (300, 0, 400))]:
            path = ('GameSessionManager', 'AreaManagers', f'AreaManager_{area}',
                    'AreaObjectManager', 'GameObject', 'objects', '[]')
            entries.extend([(path+('guid',), struct.pack('<I', 1000)),
                            (path+('OwnerProfile',), struct.pack('<I', owner)),
                            (path+('Position',), struct.pack('<3f', *position))])
            if building:
                entries.append((path+('Building', 'State'), struct.pack('<I', 1)))
        with patch.object(maps, 'fields', return_value=iter(entries)):
            self.assertEqual(maps.settled_areas(b'data'), [dict(area=7, profile=41, position=[100, 200]),
                                                          dict(area=8, profile=42, position=[300, 400])])

    def test_current_colours_remain_separate_for_each_participant(self):
        base = ('MetaGameManager', 'MetaGameObjectManager', 'MetaObjectMap', '[]')
        entries = []
        for profile, colors in [(41, [12]), (31101, [13]), (31099, [14, 15])]:
            entries.append((base+('guid',), struct.pack('<I', profile)))
            entries.extend((base+('MetaParticipant', 'CustomCompanyColorGuids', '[]'), struct.pack('<I', c))
                           for c in colors)
        with patch.object(maps, 'fields', return_value=iter(entries)):
            self.assertEqual(maps.participant_color_guids(b'data'), {'41': 12, '31101': 13})

    def test_rival_variants_use_current_colours_and_exclude_neutral_owners(self):
        from PIL import ImageFont
        font = ImageFont.load_default()
        region = dict(guid=3245, size=[1000, 1000], shift=[0, 0],
                      ownership=dict(color_guid=12, areas=[dict(area=7, position=[50, 50])],
                                     colors={'31101': 14}, other_areas=[
                                         dict(area=8, profile=31101, position=[150, 150]),
                                         dict(area=9, profile=37495, position=[250, 250])]),
                      islands=[dict(file=ISLAND, position=[50, 50], rotation=0)])
        with tempfile.TemporaryDirectory() as directory:
            instance = mapper(Path(directory)); instance.directory.mkdir()
            instance.participant_colors = {'12': '#22bb55', '13': '#112233', '14': '#cc3344'}
            instance.player_profiles = {'31101': dict(name='Rival Name', color_guid='13')}
            with patch.object(instance, 'tile', return_value=Image.new('RGBA', (10, 10), 'green')), \
                    patch.object(instance, 'bounds', return_value=((100, 100), (0, 0, 100, 100))), \
                    patch('PIL.ImageFont.truetype', return_value=font):
                result = instance.render(region)
            images = {key: Image.open(instance.directory/Path(result[key]).name)
                      for key in ('path', 'owned_path', 'others_path', 'all_path')}
            try:
                self.assertEqual(len({im.size for im in images.values()}), 1)
                for key, image in images.items():
                    self.assertEqual(image.getpixel((72, 825)) == (34, 187, 85), key in ('owned_path', 'all_path'))
                    self.assertEqual(image.getpixel((154, 743)) == (204, 51, 68), key in ('others_path', 'all_path'))
                    self.assertEqual(image.getpixel((236, 661)), images['path'].getpixel((236, 661)))
            finally:
                for image in images.values():
                    image.close()

    def test_owned_png_variant_retains_the_base_and_uses_the_selected_colour(self):
        from PIL import ImageFont
        font = ImageFont.load_default()
        region = dict(guid=3245, size=[1000, 1000], shift=[0, 0],
                      ownership=dict(color_guid=12, areas=[dict(area=7, position=[50, 50])]),
                      islands=[dict(file=ISLAND, position=[50, 50], rotation=0)])
        with tempfile.TemporaryDirectory() as directory:
            instance = mapper(Path(directory)); instance.directory.mkdir()
            instance.participant_colors = {'12': '#22bb55'}
            with patch.object(instance, 'tile', return_value=Image.new('RGBA', (10, 10), 'green')), \
                    patch.object(instance, 'bounds', return_value=((100, 100), (0, 0, 100, 100))), \
                    patch('PIL.ImageFont.truetype', return_value=font):
                result = instance.render(region)
            with Image.open(instance.directory/Path(result['owned_path']).name) as owned, \
                    Image.open(instance.directory/Path(result['path']).name) as base:
                self.assertEqual(owned.size, base.size)
                self.assertEqual(owned.getpixel((72, 825)), (34, 187, 85))
                self.assertNotEqual(owned.getpixel((72, 825)), base.getpixel((72, 825)))

    @staticmethod
    def egypt_objects(objects):
        base = ('GameSessionManager', 'AreaManagers', 'AreaManager_7',
                'AreaObjectManager', 'GameObject', 'objects', '[]')
        entries = []
        for guid, owner, identity, position, references in objects:
            for key, value in [('guid', guid), ('OwnerProfile', owner), ('ID', identity)]:
                entries.append((base+(key,), struct.pack('<Q', value)))
            if position is not None:
                entries.append((base+('Position',), struct.pack('<3f', *position)))
            for reference in references:
                entries.append((base+('SectorProject', 'SectorProjectBuildings', '[]', 'ObjectID'),
                                struct.pack('<Q', reference)))
        return entries

    def test_aegyptus_uses_harbor_ownership_and_the_projects_referenced_pyramids(self):
        entries = self.egypt_objects([
            (151180, 182192, 101, (100, 12, 1000), []),
            (153122, 153069, 2, (430, 1, 215), []),
            (155936, 153068, 3, (1306, 1, 1225), []),
            (153121, 153067, 4, (374, 1, 1671), []),
            (182160, 182192, 102, (300, 5, 1600), []),
            (182192, 182192, 5, None, [101, 102, 999]),
        ])
        with patch.object(maps, 'fields', return_value=iter(entries)):
            result = maps.egypt_map_markers(b'data')
        self.assertEqual([m.get('profile') for m in result], [153067, 153068, 153069, None])
        self.assertEqual(result[0]['position'], [374, 1671])
        self.assertEqual(result[-1], dict(role='project', name='Pyramidenbaustelle', position=[200, 1300]))

    def test_aegyptus_rejects_other_owners_non_harbors_and_unlinked_or_invalid_positions(self):
        entries = self.egypt_objects([
            (153122, 41, 1, (430, 1, 215), []),
            (153123, 153069, 2, (430, 1, 215), []),
            (153121, 153067, 3, (float('nan'), 1, 1671), []),
            (151180, 182192, 101, (100, 12, 1000), []),
            (182192, 41, 5, None, [101]),
        ])
        with patch.object(maps, 'fields', return_value=iter(entries)):
            self.assertEqual(maps.egypt_map_markers(b'data'), [])

    def test_caecilia_uses_her_existing_harbor_on_the_shared_continental_island(self):
        entries = self.egypt_objects([(145104,145051,1,(1980,0,2377),[])])
        with patch.object(maps,'fields',return_value=iter(entries)):
            self.assertEqual(maps.egypt_map_markers(b'data'),
                             [dict(profile=145051,role='trader',position=[1980,2377])])

    def test_aegyptus_demo_contains_two_traders_a_pirate_and_the_pyramid_site(self):
        regions = list(maps.maps_for(ROOT/'anno117/demo/saves/Demo-03/demo-03.a8s'))
        region = next(r for r in regions if r['guid'] == 149679)
        self.assertEqual([m['role'] for m in region['markers']], ['trader', 'trader', 'pirate', 'project'])
        self.assertAlmostEqual(region['markers'][-1]['position'][0], 211.7769, places=3)
        self.assertAlmostEqual(region['markers'][-1]['position'][1], 1393.2856, places=3)

    def test_special_island_marker_follows_albion_centering_on_landscape_sheet(self):
        from PIL import ImageFont
        font = ImageFont.load_default()
        region = dict(guid=6627, size=[1000, 1000], shift=[0, 0], islands=[dict(
            file='data/base/provinces/celtic/islands/3rdparty/celtic_island_3rdparty_pirate_01.a7m',
            position=[50, 50], rotation=0)])
        with tempfile.TemporaryDirectory() as directory:
            instance = mapper(Path(directory))
            instance.directory.mkdir()
            with patch.object(instance, 'tile', return_value=Image.new('RGBA', (10, 10), 'green')), \
                    patch.object(instance, 'bounds', return_value=((100, 100), (0, 0, 100, 100))), \
                    patch('PIL.ImageFont.truetype', return_value=font):
                result = instance.render(region)
            with Image.open(instance.directory / Path(result['path']).name) as image:
                self.assertEqual(image.size, (1201, 924))
                self.assertEqual(image.getpixel((426, 466)), (166, 50, 50))

    def test_opaque_and_translucent_black_shadows_are_softened_without_changing_terrain(self):
        image = Image.new('RGBA', (5, 1))
        image.putdata([(0, 0, 0, 255), (1, 1, 1, 255), (0, 0, 0, 128),
                       (40, 45, 50, 255), (180, 150, 60, 255)])
        result = maps.reduce_island_shadow(image)
        self.assertEqual(result.getpixel((0, 0)), (0, 0, 0, 64))
        self.assertLess(result.getpixel((1, 0))[3], 80)
        self.assertLess(result.getpixel((2, 0))[3], 40)
        for x in (3, 4):
            self.assertEqual(result.getpixel((x, 0)), image.getpixel((x, 0)))

    def test_albion_centering_balances_water_and_preserves_all_pixels(self):
        layer = Image.new('RGBA', (100, 100))
        tile = Image.new('RGBA', (30, 20), (90, 140, 80, 255))
        layer.paste(tile, (25, 70))
        result = maps.center_terrain(layer)
        self.assertEqual(result.getbbox(), (35, 40, 65, 60))
        self.assertEqual(result.crop(result.getbbox()).tobytes(), tile.tobytes())
        self.assertEqual(maps.center_terrain(Image.new('RGBA', (100, 100))).getbbox(), None)

    def test_region_palettes_keep_dark_terrain_below_the_previous_brightness(self):
        from PIL import ImageStat
        image = Image.new('RGBA', (5, 1))
        image.putdata([(value, value, value, 255) for value in (80, 110, 140, 170, 200)])
        for province, expected in (('roman', 155), ('celtic', 145), ('egypt', 165)):
            with self.subTest(province=province):
                result = maps.harmonize_terrain(image, province)
                self.assertAlmostEqual(ImageStat.Stat(result.convert('L')).mean[0], expected, delta=1)
                self.assertEqual(result.getchannel('A').tobytes(), image.getchannel('A').tobytes())

    def test_all_three_provinces_apply_their_palette_when_loading_dds(self):
        with tempfile.TemporaryDirectory() as directory:
            for province in ('roman', 'celtic', 'egypt'):
                with self.subTest(province=province):
                    instance = mapper(Path(directory))
                    instance.cache_directory = None
                    island = f'data/base/provinces/{province}/islands/sample/sample.a7m'
                    key = f'data/base/provinces/{province}/islands/sample/_gamedata/sample/gamemapimage_0.dds'
                    instance.assets = {key: ('game.rda', 'dds')}
                    with patch.object(maps, 'read_asset', return_value=graphic('green')), \
                            patch.object(maps, 'harmonize_terrain', wraps=maps.harmonize_terrain) as match:
                        self.assertIsNotNone(instance.tile(island))
                        match.assert_called_once()
                        self.assertEqual(match.call_args.args[1], province)

    def test_aegyptus_frames_all_four_quadrants_without_top_or_right_water(self):
        from PIL import ImageFont
        default_font = ImageFont.load_default()
        colors = {'x0_y0': 'blue', 'x0_y1': 'red', 'x1_y0': 'yellow', 'x1_y1': 'green'}
        def quadrant(island):
            name = Path(island).stem[-5:]
            return Image.new('RGBA', (16, 16), colors[name])
        region = dict(guid=149679, size=[2560, 2560], shift=[0, 0], islands=[])
        with tempfile.TemporaryDirectory() as directory:
            instance = mapper(Path(directory))
            instance.directory.mkdir()
            with patch.object(instance, 'tile', side_effect=quadrant), \
                    patch('PIL.ImageFont.truetype', return_value=default_font):
                result = instance.render(region)
            with Image.open(instance.directory / Path(result['path']).name) as image:
                self.assertEqual(image.size, (1201, 924))
                for point, color in (((150, 110), (255, 0, 0)), ((800, 100), (0, 128, 0)),
                                     ((150, 800), (0, 0, 255)), ((800, 800), (255, 255, 0))):
                    self.assertEqual(image.getpixel(point), color)
        self.assertEqual(region['size'], [2560, 2560])
        self.assertEqual(maps.map_view_size(dict(guid=3245, size=[2688, 2688])), (2688, 2688))
        self.assertEqual(maps.map_view_size(dict(guid=6627, size=[2032, 2032])), (2032, 2032))

    def test_tone_matching_reduces_the_gap_between_bright_and_dark_terrain(self):
        from PIL import ImageStat
        images = []
        for values in ((50, 80, 110, 140, 170), (130, 160, 190, 220, 250)):
            image = Image.new('RGBA', (5, 1))
            image.putdata([(value, value, value, 255) for value in values])
            images.append(image)
        before = [ImageStat.Stat(image.convert('L')).mean[0] for image in images]
        after = [ImageStat.Stat(maps.harmonize_terrain(image).convert('L')).mean[0]
                 for image in images]
        self.assertLess(abs(after[1] - after[0]), abs(before[1] - before[0]) / 4)

    def test_tone_matching_preserves_alpha_neutral_rocks_and_shading_order(self):
        image = Image.new('RGBA', (6, 1))
        pixels = [(40, 40, 40, 0), (60, 60, 60, 128),
                  (80, 80, 80, 255), (120, 120, 120, 255),
                  (160, 160, 160, 255), (200, 200, 200, 255)]
        image.putdata(pixels)
        result = maps.harmonize_terrain(image)
        self.assertEqual(result.getchannel('A').tobytes(), image.getchannel('A').tobytes())
        levels = []
        for x in range(6):
            red, green, blue, _ = result.getpixel((x, 0))
            self.assertEqual((red, green), (blue, blue))
            levels.append(red)
        self.assertEqual(levels, sorted(set(levels)))
        self.assertEqual(image.getpixel((2, 0)), pixels[2])

    def test_black_placeholders_do_not_bias_tone_matching(self):
        terrain = Image.new('RGBA', (10, 10), (100, 130, 60, 255))
        padded = Image.new('RGBA', (100, 100), (0, 0, 0, 255))
        padded.paste(terrain, (0, 0))
        result = maps.harmonize_terrain(padded)
        self.assertEqual(result.getpixel((0, 0)), maps.harmonize_terrain(terrain).getpixel((0, 0)))
        self.assertEqual(result.getpixel((99, 99)), (0, 0, 0, 255))

    def test_runtime_dds_is_required_even_when_a_png_preview_exists(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for use_dds in (True, False):
                instance = mapper(root)
                instance.cache_directory = None
                if not use_dds:
                    del instance.assets[KEY + '_0.dds']
                with patch.object(maps, 'read_asset', return_value=graphic('green')) as read:
                    image = instance.tile(ISLAND)
                    if use_dds:
                        self.assertEqual(image.getpixel((0, 0)), (0, 128, 0, 255))
                        self.assertEqual(read.call_args.args[0][-1], 'dds')
                    else:
                        self.assertIsNone(image)
                        read.assert_not_called()

    def test_regular_islands_are_cached_across_exporters_too(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'game.rda').write_bytes(b'game')
            regular = ISLAND.replace('continental', 'small')
            key = KEY.replace('continental', 'small')
            with patch.object(maps, 'read_asset', return_value=graphic('green')) as read:
                for _ in range(2):
                    instance = mapper(root)
                    instance.assets = {key + '_0.dds': (str(root / 'game.rda'), 'dds')}
                    self.assertIsNotNone(instance.tile(regular))
                self.assertEqual(read.call_count, 1)

    def test_continent_cache_survives_exporters_and_invalidates_after_game_changes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            archive = root / 'game.rda'
            archive.write_bytes(b'game version one')
            with patch.object(maps, 'read_asset', return_value=graphic('green')) as read:
                mapper(root).tile(ISLAND)
                mapper(root).tile(ISLAND)
                self.assertEqual(read.call_count, 1)
                archive.write_bytes(b'game version two with changed resources')
                mapper(root).tile(ISLAND)
                self.assertEqual(read.call_count, 2)

    def test_damaged_cached_image_is_regenerated(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'game.rda').write_bytes(b'game')
            with patch.object(maps, 'read_asset', return_value=graphic('green')) as read:
                mapper(root).tile(ISLAND)
                next((root / 'cache').glob('*.png')).write_bytes(b'incomplete cache')
                image = mapper(root).tile(ISLAND)
                self.assertEqual(image.getpixel((0, 0)), (0, 128, 0, 255))
                self.assertEqual(read.call_count, 2)

    def test_aegyptus_softens_land_overlap_without_changing_water_or_placeholders(self):
        tile = Image.new('RGBA', (40, 40), (200, 180, 140, 255))
        for background in ((100, 90, 70, 255), (100, 90, 70, 128),
                           (0, 0, 0, 0), (0, 0, 0, 255)):
            with self.subTest(background=background):
                layer = Image.new('RGBA', (60, 60), background)
                maps.composite_terrain(layer, tile, (10, 10))
                self.assertEqual(layer.getpixel((30, 30)), tile.getpixel((20, 20)))
                self.assertEqual(layer.getpixel((0, 0)), background)
                if background[0] == 100 and background[3] == 255:
                    edge = layer.getpixel((10, 30))
                    self.assertTrue(100 < edge[0] < 200)
                    self.assertEqual(edge[3], 255)
                else:
                    self.assertEqual(layer.getpixel((10, 30)), tile.getpixel((0, 20)))


if __name__ == '__main__':
    unittest.main()
