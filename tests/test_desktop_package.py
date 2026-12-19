"""Validate portable resource selection, checksums and frozen worker routing."""
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
sys.path.insert(0, str(ROOT))
from build_desktop import (
    PREPARED_EDITION_LOGOS, hidden_imports, payload_files, pyinstaller_command, remove_embedded_sources, stage_payload,
)
from smoke_desktop import extract
from desktop.worker_client import WorkerClient
from desktop.settings_store import game_api
from desktop.settings_store import SettingsStore, atomic_save


class DesktopPackageTests(unittest.TestCase):
    def test_packaged_sources_are_removed_only_when_embedded_in_the_executable(self):
        redundant = {'desktop/app.py', 'shared/__init__.py', 'PIL/Image.py',
                     'xlsxwriter/workbook.py', 'tzdata/zoneinfo/Europe/__init__.py'}
        required = {'shared/anno_excel_export.py', 'anno1404/tools/analyze_saves.py', 'desktop/locales/de.json'}
        dependencies = {'PIL/optional.py', 'PIL/Image.pyi', 'tzdata/zoneinfo/Europe/Zurich'}
        with tempfile.TemporaryDirectory() as directory:
            resources = Path(directory).resolve()
            manifest = {}
            for name in redundant | required | dependencies:
                path = resources / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(name.encode('utf-8'))
                if name.startswith(('desktop/', 'shared/', 'anno1404/')):
                    manifest[name] = hashlib.sha256(path.read_bytes()).hexdigest()

            remove_embedded_sources(resources, manifest, {
                'desktop.app', 'shared', 'anno1404.tools.analyze_saves',
                'PIL.Image', 'xlsxwriter.workbook', 'tzdata.zoneinfo.Europe',
            })

            self.assertEqual(set(manifest), required)
            self.assertEqual({path.relative_to(resources).as_posix() for path in resources.rglob('*') if path.is_file()},
                             required | dependencies)
            for name, digest in manifest.items():
                self.assertEqual(hashlib.sha256((resources / name).read_bytes()).hexdigest(), digest)

    def test_packaged_1404_logos_render_identically_without_the_large_pngs(self):
        from shared.anno_gallery import edition_logo_markup

        originals = {name: (ROOT / name).read_bytes() for name in PREPARED_EDITION_LOGOS}
        with tempfile.TemporaryDirectory() as directory:
            payload = Path(directory).resolve()
            manifest = stage_payload(ROOT, payload, PREPARED_EDITION_LOGOS)
            self.assertEqual(set(manifest), {Path(name).with_suffix('.html').as_posix() for name in originals})
            for name, edition in PREPARED_EDITION_LOGOS.items():
                with self.subTest(edition=edition):
                    prepared = (payload / name).with_suffix('.html')
                    self.assertEqual(manifest[prepared.relative_to(payload).as_posix()],
                                     hashlib.sha256(prepared.read_bytes()).hexdigest())
                    self.assertFalse((payload / name).exists())
                    self.assertLess(prepared.stat().st_size, len(originals[name]) // 4)
                    self.assertEqual(edition_logo_markup(prepared.parent, edition),
                                     edition_logo_markup((ROOT / name).parent, edition))
                    self.assertEqual((ROOT / name).read_bytes(), originals[name])

    def test_frozen_demo_fixture_outputs_are_rebased_before_validation(self):
        from desktop.self_test import seed_demo_settings
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(sys, 'frozen', True, create=True), \
                    patch.object(sys, '_MEIPASS', str(ROOT), create=True):
                seed_demo_settings(Path(directory))
                for game in ('anno117', 'anno1800', 'anno1404'):
                    document = SettingsStore(Path(directory)).open_game(game)
                    self.assertEqual(document.view().output, Path(directory).resolve() / game / 'local-data')

    def test_public_payload_includes_shared_runtime_and_central_resources(self):
        tracked = subprocess.check_output(['git', 'ls-files', '--cached', '--others', '--exclude-standard', '-z'], cwd=ROOT).decode().rstrip('\0').split('\0')
        tracked = sorted({name for name in tracked if (ROOT / name).is_file()}
                         | {p.relative_to(ROOT).as_posix() for p in (ROOT / 'shared').glob('*.py')})
        names = payload_files(ROOT, tracked)
        self.assertNotIn('LICENSE', names)
        self.assertIn('desktop/assets/annoorganizer.ico', names)
        self.assertIn('anno1404/demo/manifest.json', names)
        self.assertIn('shared/anno_output_transaction.py', names)
        for resource in ('templates/stamp_catalog.html', 'templates/stamp_card.html',
                         'templates/stamp_filters.json', 'templates/stamp_catalog.js', 'templates/gallery_catalog.js',
                         'templates/map_grid.html', 'templates/map_grid.css',
                         'templates/gallery_viewer.html', 'templates/profile_ranking.html'):
            self.assertIn(resource, names)
        for source in (ROOT / 'shared').glob('*.py'):
            self.assertIn(source.relative_to(ROOT).as_posix(), names)
        for resource in ('map_gallery.html', 'stamp_gallery.html', 'map_catalog.html',
                         'game_settings.json', 'locales/de.json', 'locales/en.json'):
            self.assertIn('templates/' + resource, names)
        for game in ('anno117', 'anno1800', 'anno1404'):
            if game != 'anno1404':
                self.assertIn(game + '/docs/images/game-logo.png', names)
            self.assertFalse(any(name.startswith(game + '/docs/images/') and name.endswith('.jpg')
                                 for name in names))
            obsolete = [game + suffix for suffix in (
                '/tools/gallery_templates/map_gallery.html',
                '/tools/assets/annoorganizer.ico', '/docs/save-manager-guide.html',
                '/docs/images/save-manager-names.jpg')]
            self.assertEqual(payload_files(ROOT, [*tracked, *obsolete]), names)
        for edition in ('base', 'venice', 'history'):
            self.assertIn('anno1404/docs/images/game-logo-' + edition + '.png', names)
        catalog = json.loads((ROOT / 'templates/resource_icons.json').read_text(encoding='utf-8'))
        icons = {item['icon'] for game in catalog.values() for item in game.values()}
        icons.add('anno1404-seeds.png')
        for icon in icons:
            self.assertIn('templates/resource_icons/' + icon, names)
        self.assertIn('templates/resource_icons/README.md', names)
        self.assertNotIn('anno1404/docs/images/game-logo.png', names)
        self.assertFalse(any('local-data' in name or name.endswith('/settings.json') for name in names))
        with self.assertRaisesRegex(ValueError, 'Private or generated'):
            payload_files(ROOT, [*tracked, 'anno117/tools/settings.json'])

    def test_executable_and_runtime_share_a_multiresolution_icon(self):
        from PIL import Image
        command = pyinstaller_command(ROOT, Path('work'), Path('payload'))
        icon = Path(command[command.index('--icon') + 1])
        self.assertEqual(icon, ROOT / 'desktop/assets/annoorganizer.ico')
        with Image.open(icon) as image:
            self.assertEqual(image.format, 'ICO')
            self.assertTrue({(16, 16), (32, 32), (48, 48), (256, 256)} <= image.ico.sizes())

    def test_hidden_imports_include_external_dependencies_and_exclude_local_packages(self):
        imports = hidden_imports(ROOT, ['anno117/tools/analyze_saves.py',
                                        'anno1404/tools/analyze_saves.py',
                                        'anno1800/tools/analyze_saves.py',
                                        'shared/anno_settings.py',
                                        'shared/anno_file_formats.py'])
        self.assertIn('xml.etree', imports)
        self.assertTrue({'shared.anno_settings', 'shared.anno_execution',
                         'shared.anno_excel_export'}
                        .isdisjoint(imports))

    def test_frozen_client_restarts_executable_in_worker_mode(self):
        client = WorkerClient()
        with patch.object(sys, 'frozen', True, create=True), \
                patch('desktop.worker_client.Thread') as thread:
            client.start('anno1404', 'demo', 'settings.json')
        command = thread.call_args.kwargs['args'][0]
        self.assertEqual(command[:4], [sys.executable, '--worker', '--game', 'anno1404'])
        self.assertFalse(any(argument.endswith('launch.py') for argument in command))

    def test_frozen_resources_cannot_be_used_as_writable_output(self):
        with tempfile.TemporaryDirectory() as directory:
            resources = Path(directory)
            with patch.object(sys, 'frozen', True, create=True), \
                    patch.object(sys, '_MEIPASS', str(resources), create=True):
                with self.assertRaisesRegex(ValueError, 'interne Programmverzeichnis'):
                    game_api('anno1404').protect_output(resources / 'new-output', [])

    def test_frozen_settings_cannot_write_inside_resources(self):
        with tempfile.TemporaryDirectory() as directory:
            resources = Path(directory)
            with patch.object(sys, 'frozen', True, create=True), \
                    patch.object(sys, '_MEIPASS', str(resources), create=True):
                with self.assertRaises(ValueError):
                    SettingsStore(resources / 'private-data')
                with self.assertRaises(ValueError):
                    atomic_save(resources / 'private.json', {}, None)
            self.assertFalse(list(resources.iterdir()))

    def test_frozen_first_run_saves_settings_outside_resources_with_documents_output(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(sys, 'frozen', True, create=True), \
                    patch.object(sys, '_MEIPASS', str(ROOT), create=True), \
                    patch.object(game_api('anno1404'), 'documents_folder', return_value=Path(directory) / 'Documents'):
                document = SettingsStore(Path(directory)).open_game('anno1404')
                self.assertEqual(document.view().output, Path(directory).resolve() / 'Documents/AnnoOrganizer/Anno 1404')
                self.assertTrue(document.path.exists())

    def test_portable_entry_rejects_invalid_game_using_structured_events(self):
        result = subprocess.run([sys.executable, str(ROOT / 'desktop_entry.py'), '--worker',
                                 '--game', 'unknown'], capture_output=True, text=True, encoding='utf-8')
        self.assertEqual(result.returncode, 2)
        events = [json.loads(line) for line in result.stdout.splitlines()]
        self.assertEqual(events[-1]['payload']['error_code'], 'invalid_job')

    def test_extract_rejects_wrong_checksum_before_running_code(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            archive = root / 'app.zip'
            archive.write_bytes(b'not a zip')
            archive.with_suffix('.sha256').write_text('0' * 64 + '  app.zip', encoding='ascii')
            with self.assertRaisesRegex(ValueError, 'checksum mismatch'):
                extract(archive, root / 'extract')

    def test_extract_rejects_traversal(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            archive = root / 'app.zip'
            with zipfile.ZipFile(archive, 'w') as package:
                package.writestr('../outside.txt', 'must not escape')
            archive.with_suffix('.sha256').write_text(hashlib.sha256(archive.read_bytes()).hexdigest(), encoding='ascii')
            with self.assertRaisesRegex(ValueError, 'Unsafe archive entry'):
                extract(archive, root / 'extract')
            self.assertFalse((root / 'outside.txt').exists())


if __name__ == '__main__':
    unittest.main()
