"""Check process reservations and failure-safe stamp publication on real files."""
import errno
import json
import shutil
import os
from pathlib import Path
import subprocess
import stat
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from shared.anno_output_lock import reserve_paths, output_paths
from shared.anno_output_transaction import (stamp_transaction, files_in, StagedTree,
                                     staging_directory, temporary_directory, publish_files,
                                     obsolete_map_images, stamp_metadata)
from shared.anno_settings import Settings


class UnchangedPublicationTests(unittest.TestCase):
    def test_skipped_files_do_not_collide_with_removal_rollback_backups(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            unchanged, changed, obsolete, locked = [root / name for name in
                                                    ('unchanged.png', 'changed.png', 'obsolete.png', 'locked.png')]
            for path in (unchanged, changed, obsolete, locked):
                path.write_bytes(path.name.encode())
            same, update = root / 'same.png', root / 'update.png'
            same.write_bytes(unchanged.read_bytes())
            update.write_bytes(b'new image')
            unlink = Path.unlink
            def fail_locked(path, *args, **kwargs):
                if path == locked:
                    raise PermissionError('locked image')
                return unlink(path, *args, **kwargs)
            with patch.object(Path, 'unlink', fail_locked), self.assertRaisesRegex(PermissionError, 'locked image'):
                publish_files([(same, unchanged), (update, changed)], root / 'previous', [obsolete, locked])
            for path in (unchanged, changed, obsolete, locked):
                self.assertEqual(path.read_bytes(), path.name.encode())

    def test_identical_files_are_neither_replaced_nor_backed_up(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, target = root / 'new.png', root / 'existing.png'
            source.write_bytes(b'unchanged image')
            target.write_bytes(source.read_bytes())
            before = target.stat()
            with patch('shared.anno_output_transaction.replace_file') as replace, \
                    patch('shared.anno_output_transaction.shutil.copy2') as backup:
                publish_files([(source, target)], root / 'previous')
            replace.assert_not_called()
            backup.assert_not_called()
            self.assertEqual(target.stat().st_mtime_ns, before.st_mtime_ns)
            self.assertEqual(target.stat().st_ino, before.st_ino)


@unittest.skipUnless(os.name == 'nt', 'Windows output reservations')
class OutputLockTests(unittest.TestCase):
    def test_terrain_cache_is_reserved_for_map_jobs_across_output_directories(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            settings = Settings.from_data('anno117', root / 'settings.json',
                                          dict(version=1, game='anno117', output='./output'))
            with patch('shared.anno_output_lock.user_cache_directory', return_value=root / 'cache'):
                self.assertIn(root / 'cache/terrain-cache', output_paths(settings, ['analyze']))
                self.assertNotIn(root / 'cache/terrain-cache', output_paths(settings, ['stamps']))

    def test_other_process_cannot_reserve_equal_or_nested_targets(self):
        program = '''
import sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
from shared.anno_output_lock import reserve_paths
try:
    with reserve_paths([Path(sys.argv[3])], directory=Path(sys.argv[2])):
        pass
except ValueError:
    sys.exit(7)
'''
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            registry = root / 'registry'
            with reserve_paths([root / 'reports'], directory=registry):
                for target in (root / 'reports', root / 'reports/images', root):
                    result = subprocess.run([sys.executable, '-c', program, str(ROOT),
                                             str(registry), str(target)], capture_output=True, timeout=20)
                    self.assertEqual(result.returncode, 7, result.stderr)
                result = subprocess.run([sys.executable, '-c', program, str(ROOT),
                                         str(registry), str(root / 'other')], capture_output=True, timeout=20)
                self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse(list(registry.glob('job-*.json')))

    def test_crashed_owner_leaves_no_permanent_reservation(self):
        program = '''
import os, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
from shared.anno_output_lock import reserve_paths
with reserve_paths([Path(sys.argv[3])], directory=Path(sys.argv[2])):
    os._exit(9)
'''
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            result = subprocess.run([sys.executable, '-c', program, str(ROOT),
                                     str(root / 'registry'), str(root / 'output')], timeout=20)
            self.assertEqual(result.returncode, 9)
            with reserve_paths([root / 'output'], directory=root / 'registry'):
                pass
            self.assertFalse(list((root / 'registry').glob('job-*.json')))


class StampTransactionTests(unittest.TestCase):
    @unittest.skipUnless(os.name == 'nt', 'Windows read-only directory attributes')
    def test_copied_readonly_directories_publish_and_cleanup_without_changing_references(self):
        references = self.stamps / 'references'
        references.chmod(stat.S_IREAD)
        self.cache.chmod(stat.S_IREAD)
        try:
            with stamp_transaction(self.settings, lambda: None) as staged:
                self.assertFalse(staged.stamp_cache.stat().st_file_attributes & 1)
                self.generate(staged)
            self.assertEqual((self.stamps / 'references/user.json').read_text(), 'keep reference')
            self.assertTrue(references.stat().st_file_attributes & 1)
            self.assertFalse(list(self.settings.output.rglob('.annoorganizer-stage-*')))
        finally:
            references.chmod(stat.S_IWRITE)
            self.cache.chmod(stat.S_IWRITE)

    @unittest.skipUnless(os.name == 'nt', 'Windows read-only cleanup')
    def test_cleanup_retries_readonly_working_directories(self):
        tree = StagedTree(self.cache, 'reports/stamp-gallery')
        tree.stage.chmod(stat.S_IREAD)
        tree.cleanup()
        self.assertFalse(tree.root.exists())

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.working = self.root / 'temporary'
        self.working.mkdir()
        self.temp_patch = patch.dict(os.environ, {'ANNOORGANIZER_TEMP_DIR': str(self.working)})
        self.temp_patch.start()
        self.addCleanup(self.temp_patch.stop)
        self.settings = Settings.from_data('anno117', self.root / 'settings.json', dict(
            version=1, game='anno117', output='./output'))
        self.stamps = self.settings.stamp_output
        self.cache_patch = patch('shared.anno_settings.user_cache_directory', return_value=self.root / 'appdata')
        self.cache_patch.start()
        self.addCleanup(self.cache_patch.stop)
        self.cache = self.settings.stamp_cache
        self.legacy = self.settings.report_output / 'stamp-gallery'
        for target in (self.stamps, self.cache):
            target.mkdir(parents=True)
        (self.stamps / 'stamp-gallery.html').write_text('old gallery', encoding='utf-8')
        (self.stamps / 'references').mkdir()
        (self.stamps / 'references/user.json').write_text('keep reference', encoding='utf-8')
        (self.cache / 'inventory.json').write_text('old inventory', encoding='utf-8')
        self.before = self.snapshot()

    def snapshot(self):
        return files_in(self.settings.output), files_in(self.cache)

    def generate(self, staged):
        (staged.stamp_output / 'library').mkdir(exist_ok=True)
        (staged.stamp_output / 'library/new.png').write_bytes(b'new resource')
        (staged.stamp_output / 'stamp-gallery.html').write_text('new gallery', encoding='utf-8')
        (staged.stamp_cache / 'inventory.json').write_text('new inventory', encoding='utf-8')

    def test_generation_failure_keeps_all_existing_outputs(self):
        with self.assertRaisesRegex(ValueError, 'cancelled'):
            with stamp_transaction(self.settings, lambda: None) as staged:
                self.generate(staged)
                raise ValueError('cancelled')
        self.assertEqual(self.snapshot(), self.before)
        self.assertFalse(list(self.settings.output.rglob('.annoorganizer-stage-*')))

    def legacy_inventory(self):
        self.legacy.mkdir(parents=True, exist_ok=True)
        (self.cache / 'inventory.json').replace(self.legacy / 'inventory.json')

    def test_stamp_inventory_migrates_to_appdata_after_success(self):
        self.legacy_inventory()
        with stamp_transaction(self.settings, lambda: None) as staged:
            inventory = stamp_metadata(staged, 'inventory.json')
            self.assertEqual(inventory, staged.stamp_cache / 'inventory.json')
            self.assertEqual(inventory.read_text(), 'old inventory')
        self.assertEqual((self.cache / 'inventory.json').read_text(), 'old inventory')
        self.assertFalse(self.legacy.exists())
        self.assertFalse((self.stamps / 'inventory.json').exists())

    @unittest.skipUnless(os.name == 'nt', 'Windows read-only legacy cache')
    def test_readonly_legacy_cache_is_removed_after_migration(self):
        self.legacy_inventory()
        (self.legacy / 'resident-index.json').write_text('resident index')
        self.legacy.chmod(stat.S_IREAD)
        try:
            with stamp_transaction(self.settings, lambda: None):
                pass
            self.assertFalse(self.legacy.exists())
            self.assertEqual((self.cache / 'resident-index.json').read_text(), 'resident index')
        finally:
            if self.legacy.exists():
                self.legacy.chmod(stat.S_IWRITE)

    def test_stamp_inventory_migration_rolls_back_with_failed_generation(self):
        self.legacy_inventory()
        before = self.snapshot()
        with self.assertRaisesRegex(ValueError, 'cancelled'):
            with stamp_transaction(self.settings, lambda: None) as staged:
                stamp_metadata(staged, 'inventory.json').write_text('partial inventory')
                raise ValueError('cancelled')
        self.assertEqual(self.snapshot(), before)

    def test_current_stamp_inventory_takes_precedence_and_preserves_unknown_legacy_files(self):
        (self.cache / 'inventory.json').write_text('current inventory')
        self.legacy.mkdir(parents=True)
        (self.legacy / 'inventory.json').write_text('older inventory')
        (self.legacy / 'user.txt').write_text('keep')
        with stamp_transaction(self.settings, lambda: None) as staged:
            self.assertEqual(stamp_metadata(staged, 'inventory.json').read_text(), 'current inventory')
        self.assertEqual((self.cache / 'inventory.json').read_text(), 'current inventory')
        self.assertFalse((self.legacy / 'inventory.json').exists())
        self.assertEqual((self.legacy / 'user.txt').read_text(), 'keep')

    def test_footprints_migrate_to_appdata_and_survive_later_refreshes(self):
        self.legacy.mkdir(parents=True)
        (self.legacy / 'footprints.json').write_text('cached footprints')
        for _ in range(2):
            with stamp_transaction(self.settings, lambda: None) as staged:
                self.assertEqual(stamp_metadata(staged, 'footprints.json').read_text(),
                                 'cached footprints')
            self.assertEqual((self.cache / 'footprints.json').read_text(), 'cached footprints')
            self.assertFalse(self.legacy.exists())
            self.assertFalse((self.stamps / 'footprints.json').exists())

    def test_success_publishes_and_preserves_user_references(self):
        with stamp_transaction(self.settings, lambda: None) as staged:
            self.generate(staged)
        self.assertEqual((self.stamps / 'stamp-gallery.html').read_text(), 'new gallery')
        self.assertEqual((self.cache / 'inventory.json').read_text(), 'new inventory')
        self.assertEqual((self.stamps / 'references/user.json').read_text(), 'keep reference')

    def test_publication_failure_rolls_back_resources_and_inventory(self):
        real_replace = os.replace
        def replace(source, target):
            if str(source).endswith('stamps' + os.sep + 'stamp-gallery.html') and 'rollback' not in str(source):
                raise PermissionError('locked gallery')
            return real_replace(source, target)
        with patch('shared.anno_output_transaction.os.replace', side_effect=replace):
            with self.assertRaisesRegex(PermissionError, 'locked gallery'):
                with stamp_transaction(self.settings, lambda: None) as staged:
                    self.generate(staged)
        self.assertEqual(self.snapshot(), self.before)

    def test_external_edit_aborts_before_publication(self):
        with self.assertRaisesRegex(ValueError, 'extern geändert'):
            with stamp_transaction(self.settings, lambda: None) as staged:
                self.generate(staged)
                (self.cache / 'inventory.json').write_text('external edit', encoding='utf-8')
        self.assertEqual((self.stamps / 'stamp-gallery.html').read_text(), 'old gallery')
        self.assertEqual((self.cache / 'inventory.json').read_text(), 'external edit')

    def test_failed_rollback_retains_recovery_data(self):
        real_replace = os.replace
        def replace(source, target):
            source = Path(source)
            if source.name == 'stamp-gallery.html' or 'rollback' in source.parts:
                raise PermissionError('locked output')
            return real_replace(source, target)
        with patch('shared.anno_output_transaction.os.replace', side_effect=replace):
            with self.assertRaisesRegex(OSError, 'Sicherungsdaten bleiben erhalten'):
                with stamp_transaction(self.settings, lambda: None) as staged:
                    self.generate(staged)
        manifests = list(self.working.rglob('RECOVERY.json'))
        self.assertEqual(len(manifests), 1)
        record = json.loads(manifests[0].read_text(encoding='utf-8'))[0]
        self.assertEqual(Path(record['backup']).read_text(), 'old inventory')
        self.assertTrue(Path(record['backup']).is_relative_to(self.working))

    def test_staging_is_outside_outputs_and_cleaned_after_success(self):
        with stamp_transaction(self.settings, lambda: None) as staged:
            work = staged.stamp_output.parent
            self.assertTrue(work.name.startswith('.annoorganizer-stage-'))
            self.assertTrue(work.is_relative_to(self.working))
            self.assertFalse(work.is_relative_to(self.settings.output))
            self.generate(staged)
        self.assertFalse(work.exists())

    def test_cross_volume_publication_and_removal(self):
        obsolete = self.stamps / 'obsolete.txt'
        obsolete.write_text('obsolete')
        with patch('shared.anno_output_transaction.os.replace', side_effect=OSError(errno.EXDEV, 'different volume')):
            with stamp_transaction(self.settings, lambda: None) as staged:
                self.generate(staged)
                (staged.stamp_output / 'obsolete.txt').unlink()
        self.assertFalse(obsolete.exists())
        self.assertEqual((self.stamps / 'stamp-gallery.html').read_text(), 'new gallery')
        self.assertFalse(list(self.working.iterdir()))

    def test_partial_cross_volume_copy_rolls_back(self):
        copy = shutil.copyfile
        failed = False
        def partial_copy(source, target, **kwargs):
            nonlocal failed
            if not failed and Path(target) == self.cache / 'inventory.json':
                failed = True
                Path(target).write_text('partial')
                raise OSError('copy interrupted')
            return copy(source, target, **kwargs)
        with patch('shared.anno_output_transaction.os.replace', side_effect=OSError(errno.EXDEV, 'different volume')), \
                patch('shared.anno_output_transaction.shutil.copyfile', side_effect=partial_copy):
            with self.assertRaisesRegex(OSError, 'copy interrupted'):
                with stamp_transaction(self.settings, lambda: None) as staged:
                    self.generate(staged)
        self.assertEqual(self.snapshot(), self.before)
        self.assertFalse(list(self.working.iterdir()))

    def test_map_partial_copy_restores_old_output(self):
        target = self.stamps / 'stamp-gallery.html'
        copy = shutil.copyfile
        with temporary_directory('.anno-map-') as name:
            stage = Path(name)
            source = stage / 'map.html'
            source.write_text('new map')
            def partial_copy(origin, destination, **kwargs):
                if Path(origin) == source:
                    Path(destination).write_text('partial map')
                    raise OSError('map interrupted')
                return copy(origin, destination, **kwargs)
            with patch('shared.anno_output_transaction.os.replace', side_effect=OSError(errno.EXDEV, 'different volume')), \
                    patch('shared.anno_output_transaction.shutil.copyfile', side_effect=partial_copy):
                with self.assertRaisesRegex(OSError, 'map interrupted'):
                    publish_files([(source, target)], stage / 'previous')
            self.assertEqual(target.read_text(), 'old gallery')
        self.assertFalse(stage.exists())

    def test_map_cleanup_preserves_all_linked_variants_and_unrelated_files(self):
        images = self.stamps / 'map-images'
        images.mkdir()
        for name in ('base.png', 'own.png', 'other flag.png', 'all.png', 'obsolete.png', 'notes.txt'):
            (images / name).write_text(name)
        (images / 'nested').mkdir()
        (images / 'nested/user.png').write_text('keep')
        html = ('<a href="map-images/base.png" data-owned-src="map-images/own.png" '
                'data-others-src="map-images/other%20flag.png" '
                'data-players-src="./map-images/all.png?version=1" '
                'data-settings=\'[invalid\'><img src="map-images/base.png"></a>')
        removals = obsolete_map_images(html, self.stamps)
        self.assertEqual(removals, [images / 'obsolete.png'])
        with temporary_directory('.anno-map-') as name:
            stage = Path(name)
            source = stage / 'map-gallery.html'
            source.write_text(html)
            publish_files([(source, self.stamps / 'map-gallery.html')], stage / 'previous', removals)
        self.assertFalse((images / 'obsolete.png').exists())
        self.assertTrue((images / 'notes.txt').exists())
        self.assertTrue((images / 'nested/user.png').exists())
        self.assertFalse((self.stamps / 'backups').exists())

    def test_map_publication_reuses_references_for_both_image_directories(self):
        from shared import anno_output_transaction as transaction
        images = self.stamps / 'map-images'
        images.mkdir()
        for name in ('live.png', 'obsolete.png'):
            (images / name).write_bytes(b'image')
        with temporary_directory('.anno-map-') as name:
            stage = Path(name)
            (stage / 'map-images').mkdir()
            live = stage / 'map-images/live.png'
            stale = stage / 'map-images/obsolete.png'
            live.write_bytes(b'image')
            stale.write_bytes(b'image')
            (stage / 'map-gallery.html').write_text('<a data-owned-src="map-images/live.png"></a>')
            with patch.object(transaction, 'referenced_map_images', wraps=transaction.referenced_map_images) as reader, \
                    patch.object(transaction, 'output_cache_directory', return_value=stage / 'cache'), \
                    patch.object(transaction, 'publish_files') as publish:
                transaction.publish_report_files('anno1800', stage, self.stamps,
                                                 [(live, images / live.name), (stale, images / stale.name)])
            reader.assert_called_once()
            pairs, _, removals = publish.call_args.args
            self.assertIn((live, images / 'live.png'), pairs)
            self.assertNotIn((stale, images / 'obsolete.png'), pairs)
            self.assertEqual(removals, [images / 'obsolete.png'])

    def test_map_cleanup_failure_restores_deleted_images_and_reports(self):
        first, second = self.stamps / 'first.png', self.stamps / 'second.png'
        first.write_text('first')
        second.write_text('second')
        target = self.stamps / 'stamp-gallery.html'
        unlink = Path.unlink

        def fail_second(path, *args, **kwargs):
            if path == second:
                raise PermissionError('image locked')
            return unlink(path, *args, **kwargs)

        with temporary_directory('.anno-map-') as name:
            stage = Path(name)
            source = stage / 'map-gallery.html'
            source.write_text('new report')
            with patch.object(Path, 'unlink', fail_second):
                with self.assertRaisesRegex(PermissionError, 'image locked'):
                    publish_files([(source, target)], stage / 'previous', [first, second])
        self.assertEqual(first.read_text(), 'first')
        self.assertEqual(second.read_text(), 'second')
        self.assertEqual(target.read_text(), 'old gallery')

    def test_empty_map_gallery_removes_all_old_pngs(self):
        images = self.stamps / 'map-images'
        images.mkdir()
        (images / 'old.png').write_text('old')
        self.assertEqual(obsolete_map_images('<p>No maps</p>', self.stamps), [images / 'old.png'])

    def test_map_failed_restore_keeps_backup_even_if_manifest_write_fails(self):
        target = self.stamps / 'stamp-gallery.html'
        with self.assertRaisesRegex(OSError, 'Sicherungsdaten bleiben erhalten'):
            with temporary_directory('.anno-map-') as name:
                stage = Path(name)
                source = stage / 'map.html'
                source.write_text('new map')
                def fail_replace(origin, destination):
                    Path(destination).write_text('partial map')
                    raise PermissionError('locked output')
                write = Path.write_text
                def fail_manifest(path, *args, **kwargs):
                    if path.name == 'RECOVERY.json':
                        raise PermissionError('manifest blocked')
                    return write(path, *args, **kwargs)
                with patch('shared.anno_output_transaction.os.replace', side_effect=fail_replace), \
                        patch.object(Path, 'write_text', fail_manifest):
                    publish_files([(source, target)], stage / 'previous')
        self.assertEqual((stage / 'previous/0').read_text(), 'old gallery')


class TemporaryStorageTests(unittest.TestCase):
    def setUp(self):
        environment = patch.dict(os.environ, {'ANNOORGANIZER_TEMP_DIR': ''})
        environment.start()
        self.addCleanup(environment.stop)

    def test_default_uses_user_temp(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch('shared.anno_output_transaction.tempfile.gettempdir', return_value=directory):
                with temporary_directory('.anno-test-') as name:
                    self.assertEqual(Path(name).parent, Path(directory).resolve())

    def test_override_takes_precedence_over_user_temp(self):
        with tempfile.TemporaryDirectory() as directory:
            preferred = Path(directory) / 'custom-temp'
            preferred.mkdir()
            with patch.dict(os.environ, {'ANNOORGANIZER_TEMP_DIR': str(preferred)}), \
                    patch('shared.anno_output_transaction.tempfile.gettempdir', return_value=directory):
                with temporary_directory('.anno-test-') as name:
                    self.assertEqual(Path(name).parent, preferred.resolve())

    def test_missing_override_falls_back_to_user_temp(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            with patch.dict(os.environ, {'ANNOORGANIZER_TEMP_DIR': str(base / 'missing')}), \
                    patch('shared.anno_output_transaction.tempfile.gettempdir', return_value=directory):
                with temporary_directory('.anno-test-') as name:
                    self.assertEqual(Path(name).parent, base.resolve())
                self.assertFalse(Path(name).exists())

    def test_unwritable_override_falls_back_to_user_temp(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            preferred = base / 'preferred'
            preferred.mkdir()
            allocate = tempfile.mkdtemp
            def denied(*args, **kwargs):
                if kwargs.get('dir') == preferred:
                    raise PermissionError('custom temp denied')
                return allocate(*args, **kwargs)
            with patch.dict(os.environ, {'ANNOORGANIZER_TEMP_DIR': str(preferred)}), \
                    patch('shared.anno_output_transaction.tempfile.gettempdir', return_value=directory), \
                    patch('shared.anno_output_transaction.tempfile.mkdtemp', side_effect=denied):
                with temporary_directory('.anno-test-') as name:
                    self.assertEqual(Path(name).parent, base.resolve())

    def test_onedrive_override_falls_back_to_user_temp(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            cloud = base / 'cloud'
            cloud.mkdir()
            with patch.dict(os.environ, {'ANNOORGANIZER_TEMP_DIR': str(cloud), 'OneDrive': str(cloud)}), \
                    patch('shared.anno_output_transaction.tempfile.gettempdir', return_value=directory):
                with temporary_directory('.anno-test-') as name:
                    self.assertEqual(Path(name).parent, base.resolve())
                self.assertFalse(list(cloud.iterdir()))

    def test_relative_override_falls_back_to_user_temp(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch.dict(os.environ, {'ANNOORGANIZER_TEMP_DIR': '.'}), \
                    patch('shared.anno_output_transaction.tempfile.gettempdir', return_value=directory):
                with temporary_directory('.anno-test-') as name:
                    self.assertEqual(Path(name).parent, Path(directory).resolve())

    def test_onedrive_temp_is_rejected_without_creating_work_files(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            with patch('shared.anno_output_transaction.tempfile.gettempdir', return_value=directory), \
                    patch.dict(os.environ, {'OneDrive': directory}):
                with self.assertRaisesRegex(OSError, 'ausserhalb von OneDrive'):
                    staging_directory()
            self.assertFalse(list(base.iterdir()))


if __name__ == '__main__':
    unittest.main()
