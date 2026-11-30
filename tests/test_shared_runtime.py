"""Keep shared modules unique and game configuration independent of import order."""
import importlib
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from desktop.settings_store import game_api
from shared import anno_settings

ROOT = Path(__file__).resolve().parents[1]
GAMES = ('anno117', 'anno1800', 'anno1404')


class SharedRuntimeTests(unittest.TestCase):
    def test_stamp_exporters_use_common_drawing_paths_and_cleanup(self):
        from shared.anno_execution import load_generator
        from shared import anno_stamp_blueprint, anno_stamp_export
        for game in ('anno117', 'anno1800'):
            module = load_generator(ROOT / game, 'stamps')
            self.assertIs(module.render, anno_stamp_blueprint.render)
            self.assertIs(module.renderer_signature, anno_stamp_blueprint.renderer_signature)
            self.assertIs(module.stamp_paths, anno_stamp_export.stamp_paths)
            self.assertIs(module.remove_obsolete, anno_stamp_export.remove_obsolete)

    def test_1800_reuses_the_common_archive_and_filedb_parsers(self):
        from shared.anno_execution import load_generator
        from shared import anno_file_formats
        analyzer = load_generator(ROOT / 'anno1800', 'analyze')
        for name in ('members', 'inflate', 'legacy_fields', 'fields', 'val', 'rda_index', 'read_asset'):
            with self.subTest(parser=name):
                self.assertIs(getattr(analyzer, name), getattr(anno_file_formats, name))

    def test_applications_share_window_state_and_language_selection(self):
        from desktop import app
        from shared import manage_saves, anno_language, anno_window_state, anno_ui, anno_save_ui
        self.assertIs(app.apply_theme, anno_ui.apply_theme)
        self.assertIs(anno_save_ui.apply_common_theme, anno_ui.apply_theme)
        self.assertIs(app.WindowState, anno_window_state.WindowState)
        self.assertIs(manage_saves.WindowState, anno_window_state.WindowState)
        self.assertIs(app.choose_language, anno_language.choose_language)
        self.assertIs(manage_saves.choose_language, anno_language.choose_language)

    def test_shared_python_modules_have_no_game_or_template_copies(self):
        modules = list((ROOT / 'shared').glob('*.py'))
        self.assertGreater(len(modules), 1)
        for module in modules:
            for folder in [ROOT / game / 'tools' for game in GAMES] + [
                    ROOT / 'templates', ROOT / 'templates/save_manager']:
                with self.subTest(module=module.name, folder=folder):
                    # Anno 1404 retains its distinct terrain-grid workbook writer.
                    if module.name == 'anno_excel_export.py' and folder == ROOT / 'anno1404/tools':
                        self.assertNotEqual((folder / module.name).read_bytes(), module.read_bytes())
                        continue
                    self.assertFalse((folder / module.name).exists())

    def test_all_desktop_games_use_the_same_module_and_settings_class(self):
        for game in GAMES:
            self.assertIs(game_api(game), anno_settings)
            self.assertIs(importlib.import_module('shared.anno_settings'), anno_settings)
        with self.assertRaises(ValueError):
            game_api('unknown')

    def test_default_settings_are_selected_per_game_in_one_process(self):
        with tempfile.TemporaryDirectory() as directory:
            application = Path(directory)
            for game in GAMES:
                folder = application / game
                folder.mkdir()
                (folder / 'settings.json').write_text(json.dumps(dict(
                    version=1, game=game, output='./result')), encoding='utf-8')
            with patch.object(anno_settings, 'PROJECT', application), patch.dict(
                    os.environ, {'ANNOORGANIZER_SETTINGS': ''}):
                for game in (*GAMES, *reversed(GAMES)):
                    settings = anno_settings.Settings(game)
                    self.assertEqual(settings.filename, (application / game / 'settings.json').resolve())
                    self.assertEqual(settings.output, (application / game / 'result').resolve())

    def test_outputs_cannot_replace_shared_or_game_sources(self):
        for relative in ('shared/results', 'templates/results', 'desktop/results',
                         'anno117/tools/results', 'anno1800/demo/results', 'anno1404/docs/results',
                         'anno117/.venv/results'):
            with self.subTest(relative=relative), self.assertRaises(ValueError):
                anno_settings.protect_output(ROOT / relative, [])
