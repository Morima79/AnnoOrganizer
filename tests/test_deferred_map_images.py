"""Verify image reuse without intermediate copies or weakened publication checks."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from shared.anno_map_render_cache import MapRenderCache
from shared import anno_output_transaction as transaction


class DeferredMapImageTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name).resolve()
        self.output, self.stage = self.root / 'output', self.root / 'stage'
        for folder in (self.output, self.stage):
            (folder / 'map-images').mkdir(parents=True)
        self.images = {'map.png': b'base image', 'map-owned.png': b'ownership image'}
        cold = self.root / 'cold'
        (cold / 'map-images').mkdir(parents=True)
        for name, raw in self.images.items():
            (cold / 'map-images' / name).write_bytes(raw)
            (self.output / 'map-images' / name).write_bytes(raw)
        self.patch = patch('shared.anno_map_render_cache.cached_report_file',
                           return_value=self.output / MapRenderCache.filename)
        self.patch.start()
        self.addCleanup(self.patch.stop)
        cache = MapRenderCache('anno1800', self.output, cold)
        self.signature = cache.signature({'renderer': 1})
        self.metadata = {'projection': [1, 2]}
        cache.remember(self.signature, self.images, self.metadata)
        cache.write()
        shutil.copy2(cold / cache.filename, self.output / cache.filename)
        self.cache = MapRenderCache('anno1800', self.output, self.stage, materialize=False)
        self.assertEqual(self.cache.restore(self.signature), self.metadata)
        self.cache.write()
        self.html = '<a href="map-images/map.png" data-owned-src="map-images/map-owned.png">Map</a>'
        (self.stage / 'map-gallery.html').write_text(self.html, encoding='utf-8')
        (self.output / 'map-gallery.html').write_text('old report', encoding='utf-8')
        for name in transaction.REPORT_CACHE_FILES['anno1800']:
            if not (self.stage / name).exists():
                (self.stage / name).write_text('{}', encoding='utf-8')

    def publish(self):
        with patch.object(transaction, 'output_cache_directory', return_value=self.root / 'cache'):
            transaction.publish_report_files('anno1800', self.stage, self.output,
                [(self.stage / 'map-gallery.html', self.output / 'map-gallery.html')])

    def test_publication_preserves_reused_files_without_staging_copies(self):
        before = {name: (self.output / 'map-images' / name).stat().st_mtime_ns for name in self.images}
        self.assertEqual(list((self.stage / 'map-images').iterdir()), [])
        self.publish()
        self.assertEqual((self.output / 'map-gallery.html').read_text(encoding='utf-8'), self.html)
        for name, raw in self.images.items():
            self.assertEqual((self.output / 'map-images' / name).read_bytes(), raw)
            self.assertEqual((self.output / 'map-images' / name).stat().st_mtime_ns, before[name])
        self.assertFalse((self.output / transaction.REUSED_MAP_IMAGES).exists())

    def test_changed_or_missing_reused_image_aborts_before_publication(self):
        path = self.output / 'map-images/map-owned.png'
        for change in ('corrupt', 'same-size', 'remove'):
            with self.subTest(change=change):
                if change == 'corrupt':
                    path.write_bytes(b'changed externally')
                elif change == 'same-size':
                    previous = path.stat()
                    path.write_bytes(b'x' * len(self.images['map-owned.png']))
                    os.utime(path, ns=(previous.st_atime_ns, previous.st_mtime_ns))
                else:
                    path.unlink()
                with self.assertRaisesRegex(ValueError, 'Kartenbild wurde verändert oder fehlt'):
                    self.publish()
                self.assertEqual((self.output / 'map-gallery.html').read_text(encoding='utf-8'), 'old report')
                self.assertIsNone(self.cache.restore(self.signature))
                path.write_bytes(self.images['map-owned.png'])

    def test_invalid_reference_cannot_escape_the_image_directory(self):
        (self.stage / transaction.REUSED_MAP_IMAGES).write_text(json.dumps(dict(
            version=1, files={'../outside.png': hashlib.sha256(b'outside').hexdigest()})), encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'Ungültiger Verweis'):
            self.publish()
        self.assertEqual((self.output / 'map-gallery.html').read_text(encoding='utf-8'), 'old report')

    def test_redrawn_files_replace_deferred_references(self):
        for name in self.images:
            (self.stage / 'map-images' / name).write_bytes(b'new rendered image')
        self.cache.remember(self.signature, self.images, self.metadata)
        self.cache.write()
        self.assertFalse((self.stage / transaction.REUSED_MAP_IMAGES).exists())


if __name__ == '__main__':
    unittest.main()
