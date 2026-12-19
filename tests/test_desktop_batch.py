"""Check cross-game preflight, sequential dispatch and batch cancellation."""
import json
import os
from pathlib import Path
import sys
import tempfile
import tkinter as tk
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from desktop.batch import prepare_all
from desktop.settings_store import ConfigDocument, GAMES, SettingsStore
from shared.anno_settings import output_cache_directory


def configured_games(folder):
    store = SettingsStore(folder / 'gui')
    documents = {}
    for game in GAMES:
        sources = folder / 'sources' / game
        sources.mkdir(parents=True)
        marker = 'config.rda' if game == 'anno117' else 'data0.rda'
        (sources / marker).write_bytes(b'preflight fixture, not parsed')
        data = dict(version=1, game=game, timezone='Europe/Zurich', game_data=str(sources),
                    account=str(sources), stamps=str(sources), save_folders=[str(sources)],
                    output=str(folder / 'outputs' / game))
        document = ConfigDocument(game, store.default_path(game), data)
        document.save()
        documents[game] = document
    return store, documents


class BatchPreflightTests(unittest.TestCase):
    def test_root_container_can_include_a_separate_save_archive(self):
        root = self.folder / 'Anno 1800'
        archive = root / 'Archiv - Save-Kopien'
        archive.mkdir(parents=True)
        self.documents['anno1800'].data.update(output=str(root), archive=str(archive),
                                               report_output=str(root / 'Auswertung'),
                                               stamp_output=str(root / 'Stempel'))
        plan = prepare_all(self.store, self.documents)
        self.assertIn(('anno1800', 'analyze'), [(job.game, job.action) for job in plan.jobs])

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        self.store, self.documents = configured_games(self.folder)

    def test_all_five_jobs_use_loaded_drafts_and_unopened_saved_configurations(self):
        draft = self.documents['anno1404']
        draft.data['report_output'] = str(self.folder / 'draft-reports')
        plan = prepare_all(self.store, {'anno1404': draft})
        jobs = plan.jobs
        self.assertEqual([(job.game, job.action) for job in jobs], [
            ('anno117', 'analyze'), ('anno117', 'stamps'), ('anno1800', 'analyze'),
            ('anno1800', 'stamps'), ('anno1404', 'analyze')])
        self.assertIs(jobs[-1].document, draft)
        self.assertFalse((self.folder / 'outputs').exists())

    def test_invalid_inputs_are_reported_for_each_game_before_any_work(self):
        self.documents['anno117'].data['timezone'] = 'invalid/timezone'
        self.documents['anno1404'].data['save_folders'] = []
        with self.assertRaises(ValueError) as error:
            prepare_all(self.store, self.documents)
        self.assertIn('anno117', str(error.exception))
        self.assertFalse((self.folder / 'outputs').exists())

    def test_only_installed_and_configured_game_is_planned(self):
        self.documents['anno1800'].data['game_data'] = str(self.folder / 'missing-installation')
        self.documents['anno1404'].data['save_folders'] = []
        plan = prepare_all(self.store, self.documents)
        self.assertEqual([(job.game, job.action) for job in plan.jobs], [('anno117', 'analyze'), ('anno117', 'stamps')])
        self.assertEqual(plan.skipped, (dict(game='anno1800', reason='missing_installation'),
                                        dict(game='anno1404', reason='missing_saves')))

    def test_skipped_games_inputs_are_still_protected(self):
        self.documents['anno1800'].data['game_data'] = str(self.folder / 'missing-installation')
        self.documents['anno117'].data['report_output'] = str(self.documents['anno1800'].view().path('account') / 'output')
        with self.assertRaisesRegex(ValueError, 'overlapping paths'):
            prepare_all(self.store, self.documents)

    def test_missing_stamp_folder_does_not_prevent_a_map_update(self):
        self.documents['anno117'].data['stamps'] = str(self.folder / 'missing-stamps')
        plan = prepare_all(self.store, self.documents)
        self.assertIn(('anno117', 'analyze'), [(job.game, job.action) for job in plan.jobs])
        self.assertNotIn(('anno117', 'stamps'), [(job.game, job.action) for job in plan.jobs])
        self.assertIn(dict(game='anno117', action='stamps', reason='missing_stamps'), plan.skipped)

    def test_outputs_cannot_overlap_other_games_outputs_or_inputs(self):
        for target in [self.documents['anno117'].view().output,
                       self.documents['anno117'].view().path('account') / 'nested-output']:
            self.documents['anno1800'].data['report_output'] = str(target)
            with self.subTest(target=target), self.assertRaisesRegex(ValueError, 'overlapping paths'):
                prepare_all(self.store, self.documents)

    def test_personal_report_cache_cannot_overlap_another_games_archive(self):
        report = self.documents['anno117'].view().report_output
        cache = output_cache_directory('anno117', 'reports', report)
        self.documents['anno1800'].data['archive'] = str(cache)
        with self.assertRaisesRegex(ValueError, 'anno117 / anno1800: overlapping paths'):
            prepare_all(self.store, self.documents)

    def test_demo_batch_only_requires_demo_inputs_and_an_installed_modern_game(self):
        for document in self.documents.values():
            document.data.update(account=str(self.folder / 'missing-saves'),
                                 stamps=str(self.folder / 'missing-stamps'), save_folders=[])
        self.documents['anno1800'].data['game_data'] = str(self.folder / 'missing-anno1800-installation')
        plan = prepare_all(self.store, self.documents, demo=True)
        self.assertEqual([(job.game, job.action) for job in plan.jobs], [('anno117', 'demo'), ('anno1404', 'demo')])
        self.assertEqual(plan.skipped, (dict(game='anno1800', reason='missing_installation'),))
        self.assertFalse((self.folder / 'outputs').exists())

    def test_demo_batch_does_not_accept_a_personal_report_folder_as_demo_output(self):
        self.documents['anno1800'].data['report_output'] = str(self.documents['anno1404'].view().demo_output / 'reports')
        with self.assertRaisesRegex(ValueError, 'overlapping demo output'):
            prepare_all(self.store, self.documents, demo=True)


@unittest.skipUnless(os.name == 'nt', 'Windows Tk desktop')
class BatchUITests(unittest.TestCase):
    def setUp(self):
        from desktop.app import DesktopApp
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        self.store, self.documents = configured_games(self.folder)
        self.before = {game: doc.path.read_bytes() for game, doc in self.documents.items()}
        self.root = tk.Tk()
        self.root.withdraw()
        self.addCleanup(self.root.destroy)
        with patch('desktop.app.choose_language', return_value='de'):
            self.app = DesktopApp(self.root, directory=self.store.directory, game='anno1404')
        self.started = []
        self.start_patch = patch.object(self.app.client, 'start', side_effect=self.start)
        self.start_patch.start()
        self.addCleanup(self.start_patch.stop)
        self.error_patch = patch('desktop.app.messagebox.showerror')
        self.error = self.error_patch.start()
        self.addCleanup(self.error_patch.stop)
        self.notice_patch = patch('desktop.app.messagebox.showinfo')
        self.notice = self.notice_patch.start()
        self.addCleanup(self.notice_patch.stop)
        self.addCleanup(self.app.cleanup_snapshot)

    def start(self, game, action, config):
        self.started.append((game, action, Path(config)))
        self.app.client.running = True

    def finish(self, status='success', galleries=None):
        self.app.client.running = False
        self.app.client.events.put(dict(type='completed', payload=dict(status=status,
            galleries=galleries or [], logs=[], partial_output=False,
            message='fixture failure' if status == 'failed' else '')))
        self.app.poll()

    def test_five_workers_run_in_sequence_with_frozen_drafts_and_retained_settings(self):
        self.app.fields['report_output'].set(str(self.folder / 'unsaved-reports'))
        self.app.generate_all()
        self.assertEqual(len(self.started), 1)
        snapshot = Path(self.app.snapshot.name)
        config = ConfigDocument.load('anno1404', snapshot / 'anno1404/settings.json')
        self.assertEqual(config.view().report_output.resolve(), (self.folder / 'unsaved-reports').resolve())
        self.assertTrue(self.app.update_all_button.instate(['disabled']))
        for number in range(5):
            self.assertEqual(len(self.started), number + 1)
            self.finish()
        self.assertEqual([(game, action) for game, action, _ in self.started], [
            ('anno117', 'analyze'), ('anno117', 'stamps'), ('anno1800', 'analyze'),
            ('anno1800', 'stamps'), ('anno1404', 'analyze')])
        self.assertEqual(self.app.status, 'success')
        self.assertEqual(len(self.app.last_result['jobs']), 5)
        self.assertEqual(self.app.action.get(), 'analyze')
        self.notice.assert_not_called()
        self.assertIsNone(self.app.snapshot)
        self.assertFalse(snapshot.exists())
        for game, doc in self.documents.items():
            self.assertEqual(doc.path.read_bytes(), self.before[game])
        report = json.loads((self.store.directory / 'logs/all-games-last-run.json').read_text(encoding='utf-8'))
        self.assertEqual(len(report['result']['jobs']), 5)
        self.error.assert_not_called()

    def test_auto_open_waits_for_entire_batch_and_opens_all_generated_pages(self):
        self.app.auto_open.set(True)
        self.app.auto_open_home.set(True)
        self.app.generate_all()
        self.assertTrue(self.app.auto_open_checkbox.instate(['disabled']))
        pages = []
        with patch('desktop.app.webbrowser.open', return_value=True) as browser:
            for number in range(5):
                page = self.folder / ('gallery-' + str(number) + '.html')
                page.write_text('gallery', encoding='utf-8')
                pages.append(page)
                self.finish(galleries=[str(page)])
                self.assertEqual(browser.call_count, 0 if number < 4 else 5)
            self.assertEqual([call.args[0] for call in browser.call_args_list], [page.resolve().as_uri() for page in pages])
        self.assertFalse(self.app.gallery_home_path(demo=True).exists())

    def test_demo_selection_dispatches_only_demos_and_opens_their_home_after_the_batch(self):
        from desktop.gallery_home import write_homepage
        from shared.anno_execution import prepare_execution
        from shared.anno_gallery import marker, render_gallery

        private = self.app.document.view().report_output / 'map-gallery.html'
        private.parent.mkdir(parents=True)
        private.write_text('<html>Personal gallery</html>', encoding='utf-8')
        original_gallery = private.read_bytes()
        personal_home = write_homepage(self.app.store, self.app.documents, self.app.gallery_home_path().parent)
        original_home = personal_home.read_bytes()
        self.assertEqual(self.app.update_all_button.cget('text'), 'Alle Galerien aktualisieren')
        self.app.action.set('demo')
        self.assertEqual(self.app.update_all_button.cget('text'), 'Alle Demo-Galerien aktualisieren')
        self.app.action.set('stamps')
        self.assertEqual(self.app.update_all_button.cget('text'), 'Alle Galerien aktualisieren')
        self.app.action.set('demo')
        self.app.auto_open_home.set(True)
        self.app.generate_all()
        self.assertIn('Mitgelieferte Demo', self.app.status_text())
        demos = []
        with patch('desktop.app.webbrowser.open', return_value=True) as browser:
            for index, game in enumerate(GAMES):
                started_game, action, config = self.started[index]
                self.assertEqual((started_game, action), (game, 'demo'))
                view = ConfigDocument.load(game, config).view()
                plan = prepare_execution(view, ROOT / game, action)
                demo = plan.settings
                self.assertEqual(plan.tasks, ('analyze',) if game == 'anno1404' else ('analyze', 'stamps'))
                self.assertEqual(demo.report_output.resolve(), (view.demo_output / 'reports').resolve())
                galleries = [demo.report_output / 'map-gallery.html']
                if 'stamps' in plan.tasks:
                    galleries.append(demo.stamp_output / 'stamp-gallery.html')
                for gallery in galleries:
                    gallery.parent.mkdir(parents=True)
                    kind = 'map' if gallery.name == 'map-gallery.html' else 'stamp'
                    gallery.write_text(render_gallery('<header><h1>Demo</h1></header><article>Demo data</article>'
                                                      '<footer>Stand: 19.12.2026 10:00</footer>', game, kind),
                                       encoding='utf-8')
                demos.extend(galleries)
                self.finish(galleries=[str(gallery) for gallery in galleries])
                if index < len(GAMES) - 1:
                    browser.assert_not_called()
            demo_home = self.app.gallery_home_path(demo=True)
            browser.assert_called_once_with(demo_home.as_uri())
        self.assertEqual(len(self.started), len(GAMES))
        self.assertEqual(self.app.status, 'success')
        self.assertEqual(private.read_bytes(), original_gallery)
        self.assertEqual(personal_home.read_bytes(), original_home)
        home_html = demo_home.read_text(encoding='utf-8')
        self.assertNotIn(private.resolve().as_uri(), home_html)
        self.assertEqual(len(demos), 5)
        for gallery in demos:
            self.assertIn(gallery.resolve().as_uri(), home_html)
            self.assertIn(demo_home.as_uri(), marker(gallery.read_text(encoding='utf-8'), 'navigation'))
        self.assertTrue((self.store.directory / 'logs/all-demos-last-run.json').is_file())
        self.assertFalse((self.store.directory / 'logs/all-games-last-run.json').exists())
        self.error.assert_not_called()

    def test_combined_update_keeps_each_games_map_and_stamp_logs(self):
        self.app.generate_all()
        for number in range(5):
            game, action, _ = self.started[-1]
            log = self.folder / (game + '-' + action + '.log')
            log.write_text(game + '/' + action, encoding='utf-8')
            self.app.client.running = False
            self.app.client.events.put(dict(type='completed', payload=dict(
                status='success', galleries=[], logs=[str(log)], partial_output=False)))
            self.app.poll()
        for game in ('anno117', 'anno1800', 'anno1404'):
            self.app.switch_game(game)
            content = self.app.log_content().splitlines()
            self.assertIn(game + '/analyze', content)
            if game != 'anno1404':
                self.assertIn(game + '/stamps', content)
            for other in {'anno117', 'anno1800', 'anno1404'} - {game}:
                for action in ('analyze', 'stamps'):
                    self.assertNotIn(other + '/' + action, content)

    def test_preflight_failure_does_not_start_a_worker(self):
        self.app.fields['timezone'].set('invalid/timezone')
        self.app.generate_all()
        self.assertEqual(self.started, [])
        self.assertIsNone(self.app.snapshot)
        self.assertEqual(self.app.status, 'failed')
        self.error.assert_called_once()

    def make_other_games_unavailable(self):
        for game in ('anno117', 'anno1800'):
            self.documents[game].data['game_data'] = str(self.folder / ('missing-' + game))
            self.documents[game].save()

    def test_one_game_completes_and_reports_other_games_at_the_end(self):
        self.make_other_games_unavailable()
        self.app.generate_all()
        self.notice.assert_not_called()
        self.assertEqual(self.started[0][:2], ('anno1404', 'analyze'))
        self.finish()
        self.assertEqual(self.app.status, 'success')
        self.assertEqual(len(self.started), 1)
        self.assertEqual(len(self.app.last_result['skipped']), 2)
        self.notice.assert_called_once()
        self.assertIn('Anno 117', self.notice.call_args.args[1])
        self.assertIn('Anno 1800', self.notice.call_args.args[1])
        self.error.assert_not_called()

    def test_no_games_available_shows_setup_information_without_starting_workers(self):
        self.make_other_games_unavailable()
        self.app.folder_fields[0].set(str(self.folder / 'missing-saves'))
        self.app.generate_all()
        self.assertEqual(self.started, [])
        self.assertIsNone(self.app.snapshot)
        self.assertEqual(self.app.status, 'no_games')
        self.assertEqual(len(self.app.last_result['skipped']), 3)
        self.notice.assert_called_once()
        self.error.assert_not_called()

    def test_missing_games_notice_does_not_hide_worker_failure(self):
        self.make_other_games_unavailable()
        self.app.generate_all()
        self.finish('failed')
        self.assertEqual(self.app.status, 'failed')
        self.assertEqual(len(self.app.last_result['skipped']), 2)
        self.notice.assert_called_once()

    def test_missing_stamps_are_named_separately_from_unavailable_games(self):
        self.documents['anno117'].data['stamps'] = str(self.folder / 'missing-stamps')
        self.documents['anno117'].save()
        self.documents['anno1800'].data['game_data'] = str(self.folder / 'missing-installation')
        self.documents['anno1800'].save()
        self.app.folder_fields[0].set(str(self.folder / 'missing-saves'))
        self.app.generate_all()
        self.assertEqual(self.started[0][:2], ('anno117', 'analyze'))
        self.finish()
        self.assertEqual(self.app.status, 'success')
        self.assertEqual(len(self.started), 1)
        self.assertEqual(len(self.app.last_result['skipped']), 3)
        self.notice.assert_called_once()

    def test_cancellation_stops_queue_even_if_current_worker_completes_successfully(self):
        self.app.generate_all()
        self.app.cancel()
        self.finish(galleries=['already-published.html'])
        self.assertEqual(len(self.started), 1)
        self.assertEqual(self.app.status, 'cancelled')
        self.assertEqual(self.app.last_result['galleries'], ['already-published.html'])
        self.assertTrue(self.app.last_result['partial_output'])
        self.assertIsNone(self.app.batch)
        self.assertIsNone(self.app.snapshot)

    def test_failure_preserves_completed_outputs_and_stops_remaining_workers(self):
        self.app.generate_all()
        self.finish(galleries=['already-published.html'])
        self.finish('failed')
        self.assertEqual(len(self.started), 2)
        self.assertEqual(self.app.status, 'failed')
        self.assertTrue(self.app.last_result['partial_output'])
        self.assertIn('anno117 / stamps', self.app.details)
        self.assertEqual(self.app.last_result['galleries'], ['already-published.html'])
        self.assertIsNone(self.app.snapshot)

    def test_worker_start_failure_after_a_completed_job_is_reported_as_partial(self):
        self.app.generate_all()
        self.app.client.start.side_effect = OSError('Cannot start next worker')
        self.finish(galleries=['already-published.html'])
        self.assertEqual(self.app.status, 'failed')
        self.assertTrue(self.app.last_result['partial_output'])
        self.assertIn('Cannot start next worker', self.app.details)
        self.assertEqual(len(self.app.last_result['jobs']), 2)
        self.assertIsNone(self.app.snapshot)


if __name__ == '__main__':
    unittest.main()
