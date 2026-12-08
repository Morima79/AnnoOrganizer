"""Derived asset caches must invalidate safely and remain an optional shortcut."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from shared.anno_asset_tables import cached_asset_table


class AssetTableTests(unittest.TestCase):
    def test_warm_table_skips_parsing_and_tracks_sources_names_and_versions(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            source = root/'data0.rda'
            source.write_bytes(b'first')
            build = Mock(return_value={'players': {'0': 'Name'}, 'colors': ['red'], 'active': True})
            with patch('shared.anno_asset_tables.user_cache_directory', return_value=root/'cache'):
                expected = cached_asset_table('anno1800', 'names', [source], build)
                self.assertEqual(cached_asset_table('anno1800', 'names', [source], build), expected)
                self.assertEqual(build.call_count, 1)
                previous = source.stat()
                source.write_bytes(b'other')
                # Same-size writes can retain a timestamp on fast filesystems.
                os.utime(source, ns=(previous.st_atime_ns, previous.st_mtime_ns + 2_000_000_000))
                self.assertNotEqual(source.stat().st_mtime_ns, previous.st_mtime_ns)
                self.assertEqual(cached_asset_table('anno1800', 'names', [source], build), expected)
                self.assertEqual(build.call_count, 2)
                cached_asset_table('anno1800', 'names', [source], build, version=2)
                self.assertEqual(build.call_count, 3)
                cached_asset_table('anno1800', 'markers', [source], build)
                self.assertEqual(build.call_count, 4)
                extra = root/'data1.rda'
                extra.write_bytes(b'patch')
                cached_asset_table('anno1800', 'names', [source, extra], build)
                self.assertEqual(build.call_count, 5)

    def test_corrupt_or_unwritable_cache_preserves_builder_result(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source = root/'data.rda'
            source.write_bytes(b'asset')
            build = Mock(return_value={'0': 'Player'})
            with patch('shared.anno_asset_tables.user_cache_directory', return_value=root/'cache'):
                cached_asset_table('anno1800', 'names', [source], build)
                target = next((root/'cache/game-assets').glob('*.json'))
                damaged = json.loads(target.read_text(encoding='utf-8'))
                damaged['table']['0'] = 'Wrong name'
                for invalid in ('broken', '[]', '{"version":1}',
                                json.dumps(damaged),
                                json.dumps(dict(version=1, sources=[], table={}, digest='wrong'))):
                    target.write_text(invalid, encoding='utf-8')
                    self.assertEqual(cached_asset_table('anno1800', 'names', [source], build), {'0': 'Player'})
                target.unlink()
                with patch('shared.anno_asset_tables.tempfile.NamedTemporaryFile', side_effect=PermissionError):
                    self.assertEqual(cached_asset_table('anno1800', 'names', [source], build), {'0': 'Player'})
                self.assertFalse(list(target.parent.glob('.asset-table-*')))

    def test_changed_sources_during_build_are_not_cached(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source = root/'data.rda'
            source.write_bytes(b'first')
            def build():
                source.write_bytes(b'changed')
                return {'0': 'Player'}
            with patch('shared.anno_asset_tables.user_cache_directory', return_value=root/'cache'):
                self.assertEqual(cached_asset_table('anno1800', 'names', [source], build), {'0': 'Player'})
            self.assertFalse(list((root/'cache').rglob('*.json')))


if __name__ == '__main__':
    unittest.main()
