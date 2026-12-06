"""Validate optional installed previews, archive formats and terrain registration."""
from array import array
from contextlib import nullcontext
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import struct
import tempfile
import unittest
import zlib

from PIL import Image

from anno1404.tools import analyze_saves as maps
from shared.anno_demo import demo_settings
from shared.anno_legacy_assets import IslandPreviews, legacy_index, legacy_asset
from shared.anno_settings import Settings

ROOT = Path(__file__).resolve().parents[1]


class IslandGraphicsTests(unittest.TestCase):
    def test_native_height_lookup_matches_all_signed_16_bit_values(self):
        values = array('h', range(-32768, 32768))
        import sys
        if sys.byteorder != 'little':
            values.byteswap()
        actual = maps.terrain_image(256, 256, memoryview(values.tobytes()))
        palette = [maps.WATER_COLOR, (203, 183, 129), (116, 151, 85),
                   (85, 119, 66), (115, 113, 82), (161, 148, 113)]
        expected = bytes(channel for height in range(-32768, 32768)
                         for channel in palette[0 if height <= 0 else 1 if height < 340 else
                                                2 if height < 1100 else 3 if height < 2500 else
                                                4 if height < 4000 else 5])
        self.assertEqual(actual.tobytes(), expected)

    def test_installed_1800_archive_is_not_mistaken_for_1404(self):
        from shared.anno_installation import find_game_data
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            wrong, right = root/'Anno 1800', root/'Custom installation'
            for path in (wrong, right):
                (path/'maindata').mkdir(parents=True)
                (path/'maindata/data0.rda').touch()
            (right/'Anno1404Addon.exe').touch()
            with patch('shared.anno_installation.registry_locations', return_value=([], [], [wrong, right])):
                find_game_data.cache_clear()
                self.addCleanup(find_game_data.cache_clear)
                self.assertEqual(find_game_data('anno1404'), (right/'maindata').resolve())

    def test_previews_follow_all_saved_rotations_and_preserve_water(self):
        original = Image.new('RGB', (2, 2))
        original.putdata([(100, 0, 0), (0, 100, 0), (0, 0, 100), (100, 100, 0)])
        # This asymmetric fixture makes a mirror or wrong turn visible.
        expected = [
            [(0, 0, 100), (100, 100, 0), (100, 0, 0), (0, 100, 0)],
            [(100, 0, 0), (0, 0, 100), (0, 100, 0), (100, 100, 0)],
            [(0, 100, 0), (100, 0, 0), (100, 100, 0), (0, 0, 100)],
            [(100, 100, 0), (0, 100, 0), (0, 0, 100), (100, 0, 0)],
        ]
        heights = memoryview(array('h', [0]*4 + [0, 500, 500, 0] + [0, 500, 0, 0] + [0]*4).tobytes())
        previews = SimpleNamespace(image=lambda _: original)
        for direction in range(4):
            island = ('island.isd', '1', '1', '2', '2', str(direction), '0', '0')
            actual = maps.terrain_image(4, 4, heights, [island], previews=previews)
            self.assertEqual([actual.getpixel(p) for p in ((1, 1), (2, 1), (1, 2))], expected[direction][:3])
            self.assertEqual(actual.getpixel((2, 2)), maps.WATER_COLOR)
            self.assertEqual(actual.getpixel((0, 0)), maps.WATER_COLOR)

    def test_missing_or_unreadable_preview_keeps_original_terrain(self):
        raw = memoryview(array('h', [0, 500, 1500, 3000]).tobytes())
        islands = [('missing.isd', '0', '0', '2', '2', '0', '0', '0')]
        expected = maps.terrain_image(2, 2, raw, islands).tobytes()
        def failed(_):
            raise ValueError('Unsupported image')
        for reader in (lambda _: None, failed):
            with self.subTest(reader=reader), self.assertLogs(maps.__name__, level='WARNING') if reader == failed else nullcontext():
                self.assertEqual(maps.terrain_image(2, 2, raw, islands,
                    previews=SimpleNamespace(image=reader)).tobytes(), expected)
        black = SimpleNamespace(image=lambda _: Image.new('RGB', (2, 2)))
        self.assertEqual(maps.terrain_image(2, 2, raw, islands, previews=black).tobytes(), expected)

    def test_graphic_style_does_not_shift_resource_outlines(self):
        from copy import deepcopy
        raw = memoryview(array('h', [500 if 4 <= x < 12 and 4 <= y < 12 else 0
                                     for y in range(16) for x in range(16)]).tobytes())
        row = dict(state='buildable', position=[4, 4], extent=[8, 8])
        inventory = dict(islands=[row], counts={'buildable': 1}, free=1)
        other = deepcopy(inventory)
        with tempfile.TemporaryDirectory() as directory:
            for name, target, preview in [('height', inventory, None), ('game', other,
                    SimpleNamespace(image=lambda _: Image.new('RGB', (8, 8), '#507030')))]:
                maps.draw_map(Path(directory)/(name+'.png'), 16, 16, raw,
                    dict(markers=[], areas=[], own_id=0), islands=[('i.isd','4','4','8','8','0','0','0')],
                    inventory=target, previews=preview)
        self.assertEqual(inventory, other)

    def test_demo_forces_heightmap_without_reading_installation(self):
        with tempfile.TemporaryDirectory() as directory:
            config = Settings.from_data('anno1404', Path(directory)/'settings.json',
                dict(version=1, game='anno1404', output=str(Path(directory)/'out'),
                     game_data='missing-installation', map_style='auto', save_folders=[]))
            demo = demo_settings(config, ROOT/'anno1404')
            self.assertEqual(demo.values['map_style'], 'heightmap')
            with patch.object(maps, 'CONFIG', demo), patch.object(maps, 'PREVIEW_SIGNATURE', None), \
                    patch.object(maps, 'PREVIEWS', None), patch.object(demo, 'path', side_effect=AssertionError('Installation read')):
                self.assertEqual(maps.island_previews(), (None, 'heightmap'))
            self.assertEqual(config.values['map_style'], 'auto')

    def test_legacy_archives_read_compressed_encrypted_and_resident_assets(self):
        payload = b'original island bytes'
        def encrypt(data):
            value = bytearray(data)
            state = 0xA2C2A
            for position in range(0, len(value)-1, 2):
                state = (state * 214013 + 2531011) & 0xffffffff
                key = (state >> 16) & 0x7fff
                value[position] ^= key & 255
                value[position+1] ^= key >> 8
            return value
        with tempfile.TemporaryDirectory() as directory:
            for flags in range(8):
                def pack(data):
                    if flags & 1:
                        data = zlib.compress(data)
                    return encrypt(data) if flags & 2 else data
                block = pack(payload)
                name = 'data/levels/islands/test.png'.encode('utf-16le').ljust(520, b'\0')
                entry = name + struct.pack('<5I', 0 if flags & 4 else 1048, len(block), len(payload), 0, 0)
                listing = pack(entry)
                offset = 1048 + len(block) + len(listing) + (8 if flags & 4 else 0)
                header = bytearray(1048)
                header[:36] = 'Resource File V2.0'.encode('utf-16le')
                struct.pack_into('<I', header, 1044, offset)
                footer = struct.pack('<2I', len(block), len(payload)) if flags & 4 else b''
                path = Path(directory)/f'data{flags}.rda'
                following = offset + 20 if flags % 2 else 0xffffffff
                path.write_bytes(header + block + listing + footer + struct.pack('<5I', flags, 1, len(listing), 540, following))
                with self.subTest(flags=flags):
                    record, = list(legacy_index(path))
                    self.assertEqual(record[0], 'data/levels/islands/test.png')
                    self.assertEqual(legacy_asset(record[1]), payload)

    def test_archive_change_invalidates_preview_signature(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root/'maindata').mkdir()
            archive = root/'maindata/data0.rda'
            archive.write_bytes(b'old')
            with patch('shared.anno_legacy_assets.legacy_index', return_value=iter([])):
                first = IslandPreviews(root, root/'cache').signature
                archive.write_bytes(b'new and different')
                second = IslandPreviews(root, root/'cache').signature
            self.assertNotEqual(first, second)
