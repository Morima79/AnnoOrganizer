"""Keep map identities distinct when cached or adopted filenames conflict."""
import hashlib
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from shared.anno_output_transaction import MapImageNames


def identity_key(identity):
    return hashlib.sha256(json.dumps(identity, sort_keys=True).encode()).hexdigest()


class MapImageNameTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.cache = self.root / 'cache'
        self.cache.mkdir()
        self.output = self.root / 'output'
        (self.output / 'map-images').mkdir(parents=True)
        cache_path = patch('shared.anno_output_transaction.output_cache_directory',
                           return_value=self.cache)
        cache_path.start()
        self.addCleanup(cache_path.stop)

    def allocator(self, stored):
        (self.cache / MapImageNames.filename).write_text(json.dumps(stored), encoding='utf-8')
        return MapImageNames('anno117', self.output)

    def test_duplicate_cached_names_are_repaired_and_remain_stable_after_reload(self):
        variants = ['shared.png'] + (['SHARED.png'] if os.name == 'nt' else [])
        for duplicate in variants:
            with self.subTest(duplicate=duplicate):
                names = self.allocator({identity_key([1]): 'shared.png', identity_key([2]): duplicate})
                self.assertEqual(names.name([1], 'unused.png'), 'shared.png')
                repaired = names.name([2], 'unused.png')
                self.assertNotEqual(os.path.normcase(repaired), 'shared.png')
                names.write(self.cache)
                reloaded = MapImageNames('anno117', self.output)
                self.assertEqual(reloaded.name([2], 'different.png'), repaired)
                self.assertEqual(reloaded.name([1], 'different.png'), 'shared.png')

    def test_occupied_generated_names_are_never_reused_for_another_identity(self):
        reserved = f'Map-{identity_key([2])[:24]}.png'
        second_reserved = f'Map-{identity_key([2])[:24]}-1.png'
        original = self.output / 'map-images' / reserved
        original.write_bytes(b'Existing map')
        names = self.allocator({identity_key([1]): reserved, identity_key([3]): second_reserved})
        allocated = names.name([2], 'missing.png')
        self.assertNotIn(allocated, (reserved, second_reserved))
        self.assertEqual(names.name([1], 'missing.png'), reserved)
        self.assertEqual(names.name([2], 'different.png'), allocated)
        self.assertEqual(original.read_bytes(), b'Existing map')

    def test_legacy_paths_cannot_escape_the_map_image_directory(self):
        outside = self.output / 'outside.png'
        outside.write_bytes(b'Unrelated image')
        names = self.allocator({})
        for identity, legacy in enumerate(('../outside.png', str(outside))):
            with self.subTest(legacy=legacy):
                allocated = names.name(identity, legacy)
                self.assertEqual(Path(allocated).name, allocated)
                self.assertTrue(allocated.startswith('Map-'))
        self.assertEqual(outside.read_bytes(), b'Unrelated image')

    def test_malformed_cached_names_do_not_break_allocation(self):
        invalid = ([], {'path': 'bad.png'}, None, '../bad.png', 'bad.txt')
        names = self.allocator({identity_key(i): value for i, value in enumerate(invalid)})
        allocated = [names.name(i, 'missing.png') for i in range(len(invalid))]
        self.assertEqual(len(set(allocated)), len(invalid))
        self.assertTrue(all(Path(name).name == name and name.endswith('.png') for name in allocated))
