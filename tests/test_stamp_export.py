"""Check common blueprint drawing and boundaries of generated-image cleanup."""
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from xml.etree.ElementTree import fromstring

from PIL import Image, ImageFont
from shared import anno_stamp_blueprint as blueprint
from shared.anno_stamp_export import remove_obsolete, stamp_paths


def example():
    assets = {guid: fromstring(f'<Asset><Template>{kind}</Template><Values><Standard>'
                              f'<Name>{kind}</Name></Standard></Values></Asset>')
              for guid, kind in ((1, 'Farmfield'), (2, 'Railway'), (3, 'Residence'))}
    entry = dict(name='Test plan', folder='', region='Test region', data=dict(
        buildings=[dict(guid=guid, pos=(x + 2, 2),
                        points=[(x, 0), (x + 4, 0), (x + 4, 4), (x, 4)])
                   for guid, x in ((1, 0), (3, 6))],
        polygons=[dict(guid=1, cells={(0, 6): 15, (1, 6): 5})],
        edges=[dict(guid=2, PosMin=(0, 8), PosMax=(10, 8))], reserve={(0, 10)}))
    return entry, assets


class StampExportTests(unittest.TestCase):
    def test_game_specific_field_and_railway_colours_are_preserved(self):
        entry, assets = example()
        font = ImageFont.load_default()
        with tempfile.TemporaryDirectory() as directory, \
                patch.object(blueprint.ImageFont, 'truetype', return_value=font):
            for game in ('anno117', 'anno1800'):
                with self.subTest(game=game):
                    target = Path(directory) / (game + '.png')
                    result = blueprint.render(game, entry, target, assets, {})
                    self.assertEqual(result, dict(width=10, height=11, buildings=2, reserve=1))
                    with Image.open(target) as image:
                        colours = {colour for _, colour in image.getcolors(image.width * image.height)}
                    self.assertEqual((212, 188, 127) in colours, game == 'anno1800')
                    self.assertEqual((102, 111, 119) in colours, game == 'anno1800')
                    self.assertIn((255, 218, 140), colours)

    def test_unknown_game_is_rejected_before_rendering(self):
        with self.assertRaises(ValueError):
            blueprint.render('anno1404', {}, None, {}, {})

    def test_cleanup_preserves_backups_unrelated_files_and_external_paths(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            library = root / 'library'
            (library / 'backups').mkdir(parents=True)
            for name in ('outside.png', 'library/backups/keep.png', 'library/notes.txt',
                         'library/user.png', 'library/old.png', 'library/live.png'):
                (root / name).write_bytes(b'original')
            previous = [dict(png=name, thumb=name) for name in (
                'outside.png', 'library/../outside.png', 'library/backups/keep.png',
                'library/notes.txt', 'library/old.png', 'library/live.png')]
            current = [dict(png='library/./live.png', thumb='library/live.png')]
            self.assertEqual(remove_obsolete(previous, current, library), 1)
            self.assertFalse((library / 'old.png').exists())
            for name in ('outside.png', 'library/backups/keep.png', 'library/notes.txt',
                         'library/user.png', 'library/live.png'):
                self.assertEqual((root / name).read_bytes(), b'original')

    def test_stamp_paths_validate_before_binding_game_specific_locations(self):
        for game in ('anno117', 'anno1800'):
            with self.subTest(game=game):
                calls = []
                settings = SimpleNamespace(game=game, output=Path('output'),
                    stamp_output=Path('stamps'), stamp_cache=Path('cache'),
                    path=lambda name: Path(name), validate=calls.append)
                paths = stamp_paths(settings, game)
                self.assertEqual(calls, ['stamps'])
                self.assertEqual(paths.library, Path('stamps'))
                self.assertEqual(paths.output, Path('stamps/library'))
                with self.assertRaises(ValueError):
                    stamp_paths(settings, 'anno1800' if game == 'anno117' else 'anno117')
                self.assertEqual(calls, ['stamps'])
