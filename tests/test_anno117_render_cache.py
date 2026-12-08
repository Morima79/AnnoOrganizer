"""Warm 117 exports must retain full PNG sets and interactive island projections."""
import copy
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from anno117.tools import analyze_saves as maps
from shared.anno_output_transaction import MapImageNames, verify_reused_map_images


class RenderCacheTests(unittest.TestCase):
    def test_complete_sets_skip_assets_and_drawing_but_reject_damaged_or_changed_inputs(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            game, output = root / 'game', root / 'output'
            game.mkdir()
            archive = game / 'config.rda'
            archive.write_bytes(b'archive one')
            region = dict(guid=3245, size=[1000, 1000], shift=[0, 0], islands=[],
                          ownership=dict(color_guid=12, areas=[dict(area=7, position=[50, 50])],
                                         other_areas=[dict(profile=42, position=[200, 200])]),
                          island_inventory=dict(counts={'buildable': 1}, free=0, islands=[
                              dict(state='buildable', area=0, position=[0, 0], file='unknown.a7m', rotation=0)]))
            with patch('shared.anno_settings.user_cache_directory', return_value=root / 'cache'):
                results = []
                for phase in ('cold', 'warm', 'damaged', 'archives', 'caption', 'ownership', 'inventory'):
                    stage = root / phase
                    (stage / 'map-images').mkdir(parents=True)
                    if phase == 'damaged':
                        next((output / 'map-images').glob('*-owned.png')).write_bytes(b'broken')
                    if phase == 'archives':
                        archive.write_bytes(b'archive two with new content')
                    writer = maps.Maps(game, stage / 'map-images', output=output)
                    writer.image_names = MapImageNames('anno117', output)
                    writer.assets = {}
                    writer.participant_colors = {'12': '#22bb55', '13': '#cc3344'}
                    writer.player_profiles = {'42': dict(name='Rival', color_guid='13')}
                    current = copy.deepcopy(region)
                    if phase == 'ownership':
                        current['ownership']['areas'][0]['position'] = [75, 75]
                    if phase == 'inventory':
                        current['island_inventory']['free'] = 1
                    with patch.object(writer, 'load_assets', wraps=writer.load_assets) as assets, \
                            patch.object(writer, 'render', wraps=writer.render) as draw:
                        result = writer.render_cached(current, 7, 'new.a8s' if phase == 'caption' else 'save.a8s', 'variant')
                    self.assertEqual(draw.call_count, 0 if phase == 'warm' else 1, phase)
                    self.assertEqual(assets.call_count, draw.call_count, phase)
                    writer.render_cache.write()
                    writer.image_names.write(stage)
                    references = {Path(path).name for key, path in result.items() if key.endswith('path')}
                    verify_reused_map_images(stage, output, references)
                    pngs = {p.name: p.read_bytes() for p in (stage / 'map-images').glob('*.png')}
                    if phase == 'warm':
                        self.assertEqual(pngs, {})
                        pngs = {p.name: p.read_bytes() for p in (output / 'map-images').glob('*.png')}
                    self.assertEqual(len(pngs), 4)
                    results.append((result, current, pngs))
                    output.mkdir(exist_ok=True)
                    shutil.copytree(stage / 'map-images', output / 'map-images', dirs_exist_ok=True)
                    cache = maps.output_cache_directory('anno117', 'reports', output)
                    cache.mkdir(parents=True, exist_ok=True)
                    for filename in ('map-render-cache.json', MapImageNames.filename):
                        shutil.copy2(stage / filename, cache / filename)
                self.assertEqual(results[0], results[1])
                self.assertEqual(results[0], results[2])
                self.assertEqual(results[0], results[3])
                for index in (4, 5, 6):
                    self.assertNotEqual(results[0][-1], results[index][-1])


if __name__ == '__main__':
    unittest.main()
