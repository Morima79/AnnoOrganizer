"""Exercise display-language choice, worker integrity and Tk state transitions."""
import io
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import time
import tkinter as tk
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from shared.anno_language import choose_language
from desktop.language import resources
from desktop.worker_client import WorkerClient
from shared.anno_window_state import visible_bounds, work_areas


class LogTailTests(unittest.TestCase):
    def test_large_log_reads_only_a_bounded_utf8_tail(self):
        from desktop.app import log_tail

        # The byte cut may occur inside a multibyte character or a Windows newline.
        data = (('alt' * 200_000 + '🚢' * 100_000 + '\r\nneu\rend').encode('utf-8') + b'\xff')
        expected = data.decode('utf-8', errors='replace').replace('\r\n', '\n').replace('\r', '\n')[-100_000:]
        stream = io.BytesIO(data)
        with patch.object(stream, 'read', wraps=stream.read) as read, patch.object(Path, 'open', return_value=stream):
            self.assertEqual(log_tail(Path('audit.log')), expected)
            read.assert_called_once_with(400_000)


class LanguageTests(unittest.TestCase):
    def test_display_language_and_saved_override(self):
        for language in ('de', 'de-DE', 'de-CH', 'de_AT', 'DE-ch'):
            self.assertEqual(choose_language(display_language=language), 'de')
        for language in ('', None, 'fr-CH', 'en-DE', 'it-CH'):
            with patch('shared.anno_language.windows_display_language', return_value=''):
                self.assertEqual(choose_language(display_language=language), 'en')
        self.assertEqual(choose_language('en', 'de-CH'), 'en')
        self.assertEqual(choose_language('de', 'en-US'), 'de')

    def test_resources_have_matching_keys_and_placeholders(self):
        de, en = resources('de'), resources('en')
        self.assertEqual(de.keys(), en.keys())
        for key in de:
            self.assertEqual(set(re.findall(r'{([^}]+)}', de[key])),
                             set(re.findall(r'{([^}]+)}', en[key])), key)


class WindowBoundsTests(unittest.TestCase):
    def test_removed_monitor_is_recovered_and_negative_monitor_positions_remain_valid(self):
        saved = dict(x=-1800, y=100, width=900, height=740)
        areas = [(-1920, 0, 0, 1080), (0, 0, 1920, 1080)]
        self.assertEqual(visible_bounds(saved, areas, (860, 720))['x'], -1800)
        self.assertEqual(visible_bounds(saved, areas[1:], (860, 720))['x'], 0)
        saved['x'] = 0
        self.assertEqual(visible_bounds(saved, areas, (860, 720))['x'], 0)

    def test_invalid_geometry_is_ignored_and_minimized_state_is_not_restored(self):
        areas = [(0, 0, 1920, 1080)]
        self.assertIsNone(visible_bounds({'width': 'huge'}, areas, (1, 1)))
        result = visible_bounds(dict(x=10, y=10, width=900, height=740, state='iconic'), areas, (860, 720))
        self.assertEqual(result['state'], 'normal')


class WorkerClientTests(unittest.TestCase):
    def events(self, status='success'):
        return [dict(protocol_version=1, run_id='job', type='started', payload={}),
                dict(protocol_version=1, run_id='job', type='finished',
                     payload=dict(status=status, galleries=[], logs=[], partial_output=False))]

    def run_fake(self, events, code):
        client = WorkerClient()
        with patch('desktop.worker_client.subprocess.Popen') as popen:
            process = popen.return_value.__enter__.return_value
            process.stdout = io.StringIO('\n'.join(json.dumps(e) for e in events))
            process.wait.return_value = code
            client._run(['fixture'])
        received = []
        while not client.events.empty():
            received.append(client.events.get_nowait())
        return received[-1]['payload']

    def test_success_requires_consistent_exit_and_complete_protocol(self):
        self.assertEqual(self.run_fake(self.events(), 0)['status'], 'success')
        self.assertEqual(self.run_fake(self.events(), 1)['status'], 'failed')
        self.assertEqual(self.run_fake(self.events()[:1], 0)['status'], 'failed')
        events = self.events()
        events[-1]['run_id'] = 'other'
        self.assertEqual(self.run_fake(events, 0)['status'], 'failed')
        self.assertEqual(self.run_fake([*self.events(), self.events()[0]], 0)['status'], 'failed')
        events = self.events()
        events[-1]['payload']['logs'] = None
        self.assertEqual(self.run_fake(events, 0)['status'], 'failed')

    def test_second_start_is_rejected(self):
        client = WorkerClient()
        client.running = True
        with self.assertRaises(ValueError):
            client.start('anno1404', 'demo', 'unused.json')


@unittest.skipUnless(os.name == 'nt', 'Windows Tk desktop')
class DesktopUITests(unittest.TestCase):
    def test_destroying_progress_bar_cancels_its_autoincrement(self):
        def timers():
            return set(self.root.tk.splitlist(self.root.tk.call('after', 'info')))

        before = timers()
        bar = self.app.progress
        bar.start(15)
        self.assertEqual(len(timers() - before), 1)
        bar.destroy()
        self.assertEqual(timers(), before)

    def test_worker_progress_counts_translate_and_reset_at_stage_boundaries(self):
        self.app.status = 'running'
        self.app.client.running = True
        self.app.client.events.put(dict(type='progress', payload=dict(phase='scan', current=123, total=353)))
        self.app.poll()
        self.assertIn('Spielstände verarbeiten · 123 von 353', self.app.status_label.cget('text'))
        self.assertEqual(str(self.app.progress.cget('mode')), 'determinate')
        self.assertEqual(float(self.app.progress.cget('value')), 123)
        self.assertEqual(float(self.app.progress.cget('maximum')), 353)
        self.app.language = 'en'
        self.app.texts = resources('en')
        self.app.client.events.put(dict(type='progress', payload=dict(phase='scan', current=123, total=353)))
        self.app.poll()
        self.assertIn('Processing saves · 123 of 353', self.app.status_label.cget('text'))
        self.app.client.events.put(dict(type='progress', payload=dict(phase='scan', current=999, total=353)))
        self.app.poll()
        self.assertEqual(self.app.job_progress['current'], 123)
        self.app.client.events.put(dict(type='stage', payload=dict(action='analyze')))
        self.app.poll()
        self.assertIsNone(self.app.job_progress)
        self.assertEqual(str(self.app.progress.cget('mode')), 'indeterminate')
        self.app.client.running = False
        self.app.status = 'success'
        self.app.apply_busy()
        self.assertEqual(float(self.app.progress.cget('value')), 0)

    def setUp(self):
        from desktop.app import DesktopApp
        from desktop.self_test import seed_demo_settings
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        seed_demo_settings(self.folder / 'gui')
        self.original_configs = {game: (self.folder / 'gui' / game / 'settings.json').read_bytes()
                                 for game in ('anno117', 'anno1800', 'anno1404')}
        self.root = tk.Tk()
        self.root.withdraw()
        self.addCleanup(self.root.destroy)
        with patch('desktop.app.choose_language', return_value='de'):
            self.app = DesktopApp(self.root, directory=self.folder / 'gui', game='anno1404')
        self.errors = []
        self.app.error = lambda exc: self.errors.append(str(exc))
        notice_patch = patch('desktop.app.messagebox.showinfo')
        self.notice = notice_patch.start()
        self.addCleanup(notice_patch.stop)

    def test_display_name_uses_localized_product_title(self):
        self.assertEqual(self.root.title(), 'ANNO - Organizer')
        self.assertEqual(resources('de')['app_title'], 'ANNO - Organizer')
        self.assertEqual(resources('en')['app_title'], 'ANNO - Organizer')
        self.app.change_language('en')
        self.assertEqual(self.root.title(), 'ANNO - Organizer')

    def test_guide_button_opens_website_even_if_an_old_local_manual_exists(self):
        self.assertEqual(self.app.guide_button.cget('text'), 'Anleitung')
        page = self.folder / 'docs/user-guide.html'
        page.parent.mkdir()
        page.write_text('<html>Guide</html>', encoding='utf-8')
        for language in ('de', 'en'):
            self.app.change_language(language)
            with patch('desktop.app.ROOT', self.folder), patch('desktop.app.webbrowser.open', return_value=True) as browser:
                self.app.open_guide()
                browser.assert_called_once_with('https://morima79.github.io/AnnoOrganizer/guide/?lang=' + language)
        self.assertEqual(self.app.guide_button.cget('text'), 'User guide')

    def test_website_guide_reports_browser_failure(self):
        url = 'https://morima79.github.io/AnnoOrganizer/guide/?lang=de'
        with patch('desktop.app.ROOT', self.folder), patch('desktop.app.webbrowser.open', return_value=True) as browser:
            self.app.open_guide()
            browser.assert_called_once_with(url)
        with patch('desktop.app.ROOT', self.folder), patch('desktop.app.webbrowser.open', return_value=False):
            self.app.open_guide()
        self.assertIn(url, self.errors[-1])

    def test_language_switch_preserves_draft_and_selected_tab_and_persists(self):
        self.app.fields['output'].set(str(self.folder / 'Äusserer Ordner'))
        self.app.add_save_folder(str(self.folder / 'More Saves'))
        self.app.notebook.select(1)
        self.app.change_language('en')
        self.assertEqual(self.app.fields['output'].get(), str(self.folder / 'Äusserer Ordner'))
        self.assertTrue(any('More Saves' in field.get() for field in self.app.folder_fields))
        self.assertEqual(self.app.notebook.index('current'), 1)
        self.assertEqual(json.loads(self.app.store.preferences_path.read_text(encoding='utf-8'))['language'], 'en')
        self.assertEqual(self.app.document.path.read_bytes(), self.original_configs['anno1404'])
        self.assertEqual(self.errors, [])

    def test_game_switch_preserves_unsaved_fields_and_rejects_1404_stamps(self):
        self.app.fields['output'].set(str(self.folder / 'Changed'))
        self.app.switch_game('anno117')
        self.app.action.set('stamps')
        self.app.switch_game('anno1404')
        self.assertEqual(self.app.action.get(), 'analyze')
        self.assertEqual(self.app.fields['output'].get(), str(self.folder / 'Changed'))

    def test_117_save_archive_is_optional_and_persists(self):
        self.assertNotIn('archive', self.app.fields)
        self.app.switch_game('anno117')
        self.assertEqual(self.app.fields['archive'].get(), '')
        archive = self.folder / 'Save Copies'
        archive.mkdir()
        self.app.fields['archive'].set(str(archive))
        self.app.save()
        saved = json.loads(self.app.document.path.read_text(encoding='utf-8'))
        self.assertEqual(saved['archive'], str(archive))
        self.assertEqual(self.errors, [])

    def test_1404_uses_single_line_fields_and_preserves_multiple_paths(self):
        from tkinter import ttk
        installation = self.app.entries['game_data']
        folders_label = next(widget for widget in installation.master.winfo_children()
                             if isinstance(widget, ttk.Label) and widget.cget('text') == self.app.t('save_folders'))
        self.assertLess(int(installation.grid_info()['row']), int(folders_label.grid_info()['row']))
        self.assertLess(int(folders_label.grid_info()['row']), int(self.app.folder_rows.grid_info()['row']))
        self.assertIsInstance(self.app.folder_entries[0], ttk.Entry)
        long_path = str(self.folder / ('long path ' * 15).strip())
        self.app.folder_fields[0].set(long_path)
        self.app.add_save_folder(str(self.folder / 'Second Save Folder'))
        self.app.collect()
        self.assertEqual(self.app.document.data['save_folders'], [long_path, str(self.folder / 'Second Save Folder')])
        self.app.remove_save_folder(1)
        self.app.collect()
        self.assertEqual(self.app.document.data['save_folders'], [long_path])

    def test_selected_action_is_saved_per_game_and_restored_after_restart(self):
        from desktop.app import DesktopApp
        self.app.action_buttons['analyze'].invoke()
        self.app.switch_game('anno117')
        self.app.action_buttons['stamps'].invoke()
        self.app.switch_game('anno1404')
        self.assertEqual(self.app.action.get(), 'analyze')
        second = tk.Tk()
        second.withdraw()
        self.addCleanup(second.destroy)
        restarted = DesktopApp(second, directory=self.app.store.directory, game='anno1404')
        self.assertEqual(restarted.action.get(), 'analyze')
        restarted.switch_game('anno117')
        self.assertEqual(restarted.action.get(), 'stamps')
        restarted.action_buttons['demo'].invoke()
        saved = json.loads(restarted.store.preferences_path.read_text(encoding='utf-8'))
        self.assertEqual(saved['actions'], {'anno1404': 'analyze', 'anno117': 'demo'})
        self.assertEqual(restarted.document.path.read_bytes(), self.original_configs['anno117'])

    def test_auto_open_choice_is_optional_and_restored_after_restart(self):
        from desktop.app import DesktopApp
        self.assertFalse(self.app.auto_open.get())
        self.assertFalse(self.app.auto_home.get())
        self.assertFalse(self.app.auto_open_home.get())
        self.app.auto_open_checkbox.invoke()
        self.app.auto_home_checkbox.invoke()
        self.app.auto_open_home_checkbox.invoke()
        self.app.change_language('en')
        self.assertTrue(self.app.auto_open.get())
        self.assertTrue(self.app.auto_home.get())
        self.assertTrue(self.app.auto_open_home.get())
        second = tk.Tk()
        second.withdraw()
        self.addCleanup(second.destroy)
        restarted = DesktopApp(second, directory=self.app.store.directory, game='anno1404')
        self.assertTrue(restarted.auto_open.get())
        self.assertTrue(restarted.auto_home.get())
        self.assertTrue(restarted.auto_open_home.get())
        restarted.auto_open_checkbox.invoke()
        restarted.auto_home_checkbox.invoke()
        self.assertTrue(restarted.auto_open_home.get())
        restarted.auto_open_home_checkbox.invoke()
        self.assertIs(restarted.store.preferences['auto_open_galleries'], False)
        self.assertIs(restarted.store.preferences['auto_create_gallery_home'], False)
        self.assertIs(restarted.store.preferences['auto_open_gallery_home'], False)
        self.assertEqual(restarted.document.path.read_bytes(), self.original_configs['anno1404'])

    def test_auto_open_only_opens_current_successful_results_once(self):
        page = self.folder / 'new gallery.html'
        page.write_text('gallery', encoding='utf-8')
        self.app.auto_open.set(True)
        with patch('desktop.app.webbrowser.open', return_value=True) as browser:
            for status in ('failed', 'cancelled', 'success'):
                self.app.client.events.put(dict(type='completed', payload=dict(
                    status=status, galleries=[str(page), str(page)], logs=[], partial_output=False)))
                self.app.poll()
            browser.assert_called_once_with(page.resolve().as_uri())
            self.app.auto_open.set(False)
            self.app.client.events.put(dict(type='completed', payload=dict(
                status='success', galleries=[str(page)], logs=[], partial_output=False)))
            self.app.poll()
            self.assertEqual(browser.call_count, 1)

    def test_invalid_saved_action_falls_back_to_analyze(self):
        for actions in ([], {'anno1404': 'stamps'}, {'anno1404': 'unknown'}):
            self.app.store.preferences['actions'] = actions
            self.assertEqual(self.app.saved_action('anno1404'), 'analyze')

    def test_gallery_home_is_created_only_after_a_successful_export_with_the_option_enabled(self):
        from desktop.gallery_home import PAGE_NAME, homepage_directory
        from shared.anno_gallery import marker, render_gallery

        gallery = self.app.document.view().report_output / 'map-gallery.html'
        gallery.parent.mkdir(parents=True)
        gallery.write_text(render_gallery('<header><h1>Map</h1></header><article>Map data</article>',
                                          'anno1404', 'map'), encoding='utf-8')
        home = homepage_directory(self.app.store, '') / PAGE_NAME
        for enabled, status in ((False, 'success'), (True, 'failed'), (True, 'cancelled'), (True, 'success')):
            with self.subTest(enabled=enabled, status=status):
                self.app.auto_home.set(enabled)
                self.app.client.events.put(dict(type='completed', payload=dict(
                    status=status, galleries=[str(gallery)], logs=[], partial_output=False)))
                self.app.poll()
                should_create = enabled and status == 'success'
                self.assertEqual(home.is_file(), should_create)
                navigation = marker(gallery.read_text(encoding='utf-8'), 'navigation')
                self.assertEqual(home.as_uri() in navigation, should_create)

    def test_auto_open_gallery_home_is_independent_of_creation_and_opening_individual_galleries(self):
        from unittest.mock import call

        gallery = self.app.document.view().report_output / 'map-gallery.html'
        gallery.parent.mkdir(parents=True)
        gallery.write_text('<html>gallery</html>', encoding='utf-8')
        home = self.app.gallery_home_path()

        def complete(status='success'):
            self.app.client.events.put(dict(type='completed', payload=dict(
                status=status, galleries=[str(gallery)], logs=[], partial_output=False)))
            self.app.poll()

        self.app.auto_open_home.set(True)
        with patch('desktop.app.webbrowser.open', return_value=True) as browser:
            complete()
            browser.assert_not_called()
            self.assertFalse(home.exists())

            self.app.auto_home.set(True)
            complete()
            browser.assert_called_once_with(home.as_uri())
            self.assertTrue(home.is_file())

            self.app.auto_home.set(False)
            with patch('desktop.app.write_homepage') as write:
                browser.reset_mock()
                complete('failed')
                complete('cancelled')
                browser.assert_not_called()
                complete()
                browser.assert_called_once_with(home.as_uri())
                write.assert_not_called()

            browser.reset_mock()
            self.app.auto_open.set(True)
            complete()
            self.assertEqual(browser.call_args_list, [call(gallery.resolve().as_uri()), call(home.as_uri())])

    def test_selected_language_and_tabs_use_gold_without_padding_changes(self):
        from tkinter import ttk
        style = ttk.Style(self.root)
        self.assertEqual(style.lookup(self.app.language_buttons['de'].cget('style'), 'background'), '#cba56a')
        self.app.change_language('en')
        self.assertEqual(style.lookup(self.app.language_buttons['en'].cget('style'), 'background'), '#cba56a')
        self.assertNotEqual(self.app.language_buttons['de'].cget('style'), 'LanguageSelected.TButton')
        self.assertEqual(style.lookup('TNotebook.Tab', 'background', ('selected',)), '#cba56a')
        self.assertEqual(str(style.lookup('TNotebook.Tab', 'padding', ('selected',))),
                         str(style.lookup('TNotebook.Tab', 'padding', ('!selected',))))

    def test_gallery_split_button_uses_the_normal_button_border_and_height(self):
        from tkinter import ttk
        self.root.deiconify()
        self.root.update()
        group = self.app.gallery_button.master
        style = ttk.Style(self.root)
        self.assertEqual(style.layout(group.cget('style'))[0][0], style.layout('TButton')[0][0])
        self.assertGreater(self.app.gallery_button.winfo_x(), 0)
        self.assertEqual(group.winfo_height(), self.app.open_home_button.winfo_height())

    def test_about_is_owned_by_main_and_survives_language_changes(self):
        self.app.about()
        window = self.app.child_windows['about']
        self.assertEqual(str(window.transient()), str(self.root))
        self.assertEqual(window.cget('background'), self.root.cget('background'))
        self.app.about()
        self.assertIs(self.app.child_windows['about'], window)
        self.app.change_language('en')
        self.assertTrue(window.winfo_exists())
        self.assertEqual(window.title(), 'About')

    def test_window_geometry_survives_restart(self):
        from desktop.app import DesktopApp
        self.root.deiconify()
        self.root.geometry('950x780+100+120')
        self.root.update()
        self.app.window_state.remember_all()
        self.app.store.save_preferences()
        saved = self.app.store.preferences['windows']['main']
        expected = visible_bounds(saved, work_areas(self.root), (860, 720))
        second = tk.Tk()
        self.addCleanup(second.destroy)
        second.withdraw()
        DesktopApp(second, directory=self.app.store.directory, game='anno1404')
        second.deiconify()
        second.update()
        self.assertEqual(second.winfo_width(), expected['width'])
        self.assertEqual(second.winfo_height(), expected['height'])
        self.assertAlmostEqual(second.winfo_x(), expected['x'], delta=2)
        self.assertAlmostEqual(second.winfo_y(), expected['y'], delta=2)

    def test_maximizing_keeps_normal_bounds_for_restoration(self):
        self.root.deiconify()
        self.root.geometry('950x780+100+120')
        self.root.update()
        self.app.window_state.remember_all()
        normal = dict(self.app.store.preferences['windows']['main'])
        self.root.state('zoomed')
        self.root.update()
        self.app.window_state.remember_all()
        saved = self.app.store.preferences['windows']['main']
        self.assertEqual(saved, dict(normal, state='zoomed'))

    def test_about_restores_its_size_and_centres_over_the_current_main_window(self):
        self.root.deiconify()
        self.root.geometry('900x740+20+30')
        self.root.update()
        self.app.about()
        window = self.app.child_windows['about']
        window.geometry('500x300+130+150')
        self.root.update()
        self.app.close_child('about')
        saved = self.app.store.preferences['windows']['about']
        self.root.geometry('900x740+240+170')
        self.root.update()
        self.app.about()
        window = self.app.child_windows['about']
        self.root.update()
        size = visible_bounds(saved, work_areas(self.root), window.minsize())
        expected = visible_bounds(dict(size,
                                       x=self.root.winfo_x() + (self.root.winfo_width() - size['width']) // 2,
                                       y=self.root.winfo_y() + (self.root.winfo_height() - size['height']) // 2),
                                  work_areas(self.root), window.minsize())
        self.assertEqual(window.winfo_width(), expected['width'])
        self.assertEqual(window.winfo_height(), expected['height'])
        self.assertAlmostEqual(window.winfo_x(), expected['x'], delta=2)
        self.assertAlmostEqual(window.winfo_y(), expected['y'], delta=2)

    def test_save_retains_unknown_values(self):
        self.app.document.data['custom'] = {'keep': True}
        self.assertTrue(self.app.save())
        data = json.loads(self.app.document.path.read_text(encoding='utf-8'))
        self.assertEqual(data['custom'], {'keep': True})
        self.assertFalse(self.app.dirty())
        self.assertEqual(self.errors, [])

    def test_entries_use_a_bright_insertion_cursor(self):
        from tkinter import ttk
        style = ttk.Style(self.root)
        self.assertEqual(style.lookup('TEntry', 'insertcolor'), '#ffffff')
        self.assertEqual(str(style.lookup('TEntry', 'insertwidth')), '2')

    def test_failed_browser_launch_reports_the_existing_gallery_path(self):
        page = self.app.document.view().report_output / 'map-gallery.html'
        page.parent.mkdir(parents=True)
        page.write_text('<html>existing gallery</html>', encoding='utf-8')
        with patch('desktop.app.webbrowser.open', return_value=False), \
                patch('desktop.app.messagebox.showerror') as error:
            self.app.open_galleries()
        self.assertIn(str(page), error.call_args.args[1])
        self.assertIn(str(page), self.app.details)

    def test_worker_diagnostics_remain_available_after_temporary_job_cleanup(self):
        self.app.client.events.put(dict(type='completed', payload=dict(
            status='failed', galleries=[], logs=[], partial_output=False,
            message='Permission denied: output folder')))
        self.app.poll()
        log = self.app.store.directory / 'logs/anno1404-last-run.json'
        saved = json.loads(log.read_text(encoding='utf-8'))
        self.assertEqual(saved['result']['message'], 'Permission denied: output folder')
        self.assertEqual(saved['result']['status'], 'failed')
        self.assertIsNone(self.app.snapshot)

    def test_blank_root_is_rejected_and_blank_logs_use_appdata(self):
        self.app.fields['log_output'].set('')
        view = self.app.draft_view()
        self.assertFalse(view.log_output.is_relative_to(view.output))
        self.app.fields['output'].set('')
        self.app.collect()
        with self.assertRaisesRegex(ValueError, 'nicht leere'):
            self.app.document.view()

    def test_reports_resolve_separate_and_demo_destinations_and_open_with_windows(self):
        self.assertTrue(self.app.report_button.instate(['disabled']))
        self.assertEqual(self.app.report_choice.winfo_manager(), '')
        for game in ('anno1404', 'anno117', 'anno1800'):
            self.app.switch_game(game)
            self.app.fields['report_output'].set(str(self.folder / game / 'Separate Reports'))
            view = self.app.draft_view()
            paths = [view.report_output / (game + '-map-seeds.xlsx'),
                     view.demo_output / 'reports' / (game + '-map-seeds.xlsx')]
            for number, path in enumerate(paths):
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(b'workbook fixture')
                self.app.refresh_galleries()
                if number == 0:
                    self.assertEqual(self.app.report_button.winfo_manager(), 'grid')
                    self.assertEqual(self.app.report_choice.winfo_manager(), '')
                    with patch('desktop.app.os.startfile') as start:
                        self.app.report_button.invoke()
                    start.assert_called_once_with(path)
            self.app.refresh_galleries()
            self.assertEqual(self.app.report_button.winfo_manager(), '')
            self.assertEqual(self.app.report_choice.winfo_manager(), 'grid')
            self.assertTrue(self.app.report_button.instate(['!disabled']))
            self.assertEqual([path for _, path in self.app.available_reports()], paths)
            self.app.fill_report_menu()
            with patch('desktop.app.os.startfile') as start:
                self.app.report_menu.invoke(0)
                self.app.report_menu.invoke(1)
            self.assertEqual([call.args[0] for call in start.call_args_list], paths)
            with patch('desktop.app.os.startfile', side_effect=OSError('No file association')):
                self.app.open_report(paths[0])
            self.assertIn('No file association', self.errors)
            self.assertTrue(self.app.save())
            self.app.reload()
            self.assertEqual([path for _, path in self.app.available_reports()], paths)
            paths[0].unlink()
            self.assertEqual([path for _, path in self.app.available_reports()], paths[1:])
            self.app.refresh_galleries()
            self.assertEqual(self.app.report_button.winfo_manager(), 'grid')
            self.assertEqual(self.app.report_choice.winfo_manager(), '')
            with patch('desktop.app.os.startfile') as start:
                self.app.report_button.invoke()
            start.assert_called_once_with(paths[1])
            paths[1].unlink()
            self.app.report_button.invoke()
            self.assertTrue(self.app.report_button.instate(['disabled']))

    def test_demo_report_follows_demo_gallery_visibility(self):
        view = self.app.draft_view()
        filename = 'anno1404-map-seeds.xlsx'
        personal = view.report_output / filename
        demo = view.demo_output / 'reports' / filename
        for path in (personal, demo):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b'workbook fixture')
        self.app.refresh_galleries()
        self.assertEqual(self.app.report_choice.winfo_manager(), 'grid')

        self.app.show_gallery_home_settings()
        self.app.show_demo_galleries_checkbox.invoke()
        self.app.switch_game('anno1404')
        self.assertEqual([path for _, path in self.app.available_reports()], [personal])
        self.assertEqual(self.app.report_choice.winfo_manager(), '')
        self.assertEqual(self.app.report_button.winfo_manager(), 'grid')
        with patch('desktop.app.os.startfile') as start:
            self.app.report_button.invoke()
            self.app.open_report(demo)
        start.assert_called_once_with(personal)

        self.app.action_buttons['demo'].invoke()
        self.assertEqual(self.app.report_choice.winfo_manager(), 'grid')
        self.app.fill_report_menu()
        with patch('desktop.app.os.startfile') as start:
            self.app.report_menu.invoke(1)
        start.assert_called_once_with(demo)
        saved = json.loads(self.app.store.preferences_path.read_text(encoding='utf-8'))
        self.assertFalse(saved['show_demo_galleries'])
        self.app.action_buttons['analyze'].invoke()
        self.assertEqual(self.app.report_choice.winfo_manager(), '')
        self.assertEqual([path for _, path in self.app.available_reports()], [personal])

        personal.unlink()
        self.app.refresh_galleries()
        self.assertTrue(self.app.report_button.instate(['disabled']))
        self.assertTrue(demo.is_file())

        self.app.show_gallery_home_settings()
        self.app.show_demo_galleries_checkbox.invoke()
        self.app.switch_game('anno1404')
        self.assertTrue(self.app.report_button.instate(['!disabled']))
        with patch('desktop.app.os.startfile') as start:
            self.app.report_button.invoke()
        start.assert_called_once_with(demo)

    def test_logs_follow_game_selection_in_open_window_and_survive_restart(self):
        from desktop.app import DesktopApp
        log = self.folder / 'demo.log'
        log.write_text('1404 demo log', encoding='utf-8')
        self.app.record_result(result=dict(status='failed', logs=[str(log)], message='1404 diagnostic'))
        self.app.details = 'stale details'
        self.app.show_logs()
        self.assertIn('1404 demo log', self.app.log_text.get('1.0', 'end'))
        self.app.switch_game('anno1800')
        self.assertEqual(self.app.details, '')
        self.assertEqual(self.app.log_text.get('1.0', 'end-1c'), self.app.t('log_empty'))
        self.app.close_child('logs')
        self.app.switch_game('anno1404')
        self.app.show_logs()
        self.assertIn('1404 diagnostic', self.app.log_text.get('1.0', 'end'))
        second = tk.Tk()
        second.withdraw()
        self.addCleanup(second.destroy)
        restarted = DesktopApp(second, directory=self.app.store.directory, game='anno1404')
        restarted.show_logs()
        self.assertIn('1404 demo log', restarted.log_text.get('1.0', 'end'))
        log.unlink()
        self.assertIn('1404 diagnostic', restarted.log_content())
        record = self.app.store.directory / 'logs/anno1404-last-run.json'
        record.write_text('{invalid', encoding='utf-8')
        self.app.refresh_logs()
        self.assertNotIn('1404 demo log', self.app.log_text.get('1.0', 'end'))

    def test_main_window_uses_bundled_application_icon(self):
        from desktop.app import DesktopApp
        second = tk.Tk()
        second.withdraw()
        self.addCleanup(second.destroy)
        with patch.object(second, 'iconbitmap', wraps=second.iconbitmap) as icon:
            DesktopApp(second, directory=self.app.store.directory, game='anno1404')
        icon.assert_called_once_with(default=str(ROOT / 'desktop/assets/annoorganizer.ico'))

    def test_browse_starts_at_resolved_draft_or_nearest_existing_parent(self):
        source = self.app.document.path.parent / 'Saved Games'
        source.mkdir(parents=True)
        self.app.folder_fields[0].set('./Saved Games')
        with patch('desktop.app.filedialog.askdirectory', return_value='') as choose:
            self.app.browse_save_folder(self.app.folder_fields[0])
            self.assertEqual(Path(choose.call_args.kwargs['initialdir']), source.resolve())
        self.app.fields['output'].set('./Saved Games/New Output')
        self.app.entries['output'].selection_range(0, 4)
        with patch('desktop.app.filedialog.askdirectory', return_value=str(self.folder)) as choose:
            self.app.browse('output')
            self.assertEqual(Path(choose.call_args.kwargs['initialdir']), source.resolve())
        self.assertEqual(self.app.fields['output'].get(), str(self.folder))
        self.assertFalse(self.app.entries['output'].selection_present())
        self.assertEqual(self.app.entries['output'].index('insert'), len(str(self.folder)))
        self.app.folder_entries[0].selection_range(0, 4)
        with patch('desktop.app.filedialog.askdirectory', return_value=str(source)):
            self.app.browse_save_folder(self.app.folder_fields[0])
        self.assertFalse(self.app.folder_entries[0].selection_present())
        self.assertEqual(self.app.folder_entries[0].index('insert'), len(str(source)))

    def test_game_browse_shows_executables_and_resolves_data_from_bin(self):
        self.app.switch_game('anno1800')
        installation = self.folder / 'Anno 1800'
        data = installation / 'maindata'
        data.mkdir(parents=True)
        (data / 'data0.rda').write_bytes(b'fixture')
        binary = installation / 'Bin/Win64/Anno1800.exe'
        binary.parent.mkdir(parents=True)
        binary.write_bytes(b'fixture, never executed')
        self.app.fields['game_data'].set(str(data))
        with patch('desktop.app.filedialog.askopenfilename', return_value=str(binary)) as choose:
            self.app.browse('game_data')
            self.assertEqual(Path(choose.call_args.kwargs['initialdir']), installation.resolve())
            self.assertEqual(choose.call_args.kwargs['filetypes'][0][1], '*.exe')
        self.assertEqual(Path(self.app.fields['game_data'].get()), data.resolve())
        self.assertFalse(self.app.entries['game_data'].selection_present())
        self.assertEqual(self.app.entries['game_data'].index('insert'), len(str(data.resolve())))
        self.app.switch_game('anno117')
        original = self.app.fields['game_data'].get()
        with patch('desktop.app.filedialog.askopenfilename', return_value=str(binary)), \
                patch('desktop.app.messagebox.showerror') as error:
            self.app.browse('game_data')
        error.assert_called_once()
        self.assertEqual(self.app.fields['game_data'].get(), original)

    def test_existing_galleries_survive_restart_and_offer_individual_selection(self):
        self.app.switch_game('anno1800')
        self.app.fields['output'].set(str(self.folder / 'Output'))
        self.app.fields['report_output'].set(str(self.folder / 'Separate Reports'))
        self.app.fields['stamp_output'].set(str(self.folder / 'Separate Stamps'))
        view = self.app.draft_view()
        pages = [view.report_output / 'map-gallery.html', view.stamp_output / 'stamp-gallery.html',
                 view.demo_output / 'reports/map-gallery.html', view.demo_output / 'stamps/stamp-gallery.html']
        for page in pages:
            page.parent.mkdir(parents=True, exist_ok=True)
            page.write_text('<html>existing gallery</html>', encoding='utf-8')
        self.app.refresh_galleries()
        self.assertIsNone(self.app.last_result)
        self.assertTrue(self.app.gallery_button.instate(['!disabled']))
        self.assertEqual({path for _, path in self.app.available_galleries()}, set(pages))
        self.app.fill_gallery_menu()
        self.assertEqual(self.app.gallery_menu.index('end'), 3)
        with patch('desktop.app.webbrowser.open') as browser:
            self.app.gallery_menu.invoke(0)
            browser.assert_called_once_with(pages[0].as_uri())
            browser.reset_mock()
            self.app.open_galleries()
            self.assertEqual(browser.call_count, 4)
        self.app.collect()
        self.assertTrue(self.app.save())
        self.app.reload()
        self.assertTrue(self.app.gallery_button.instate(['!disabled']))
        pages[0].unlink()
        self.assertEqual(len(self.app.available_galleries()), 3)

    def test_demo_galleries_can_be_hidden_from_gallery_controls_and_shown_again(self):
        from desktop.app import DesktopApp

        view = self.app.document.view()
        personal = view.report_output / 'map-gallery.html'
        demo = view.demo_output / 'reports/map-gallery.html'
        for page in (personal, demo):
            page.parent.mkdir(parents=True)
            page.write_text(page.name, encoding='utf-8')
        self.assertEqual([path for _, path in self.app.available_galleries()], [personal, demo])

        self.app.show_gallery_home_settings()
        self.app.show_demo_galleries_checkbox.invoke()
        self.app.switch_game('anno1404')
        self.app.fill_gallery_menu()
        self.assertEqual(self.app.gallery_menu.index('end'), 0)
        self.assertEqual(self.app.gallery_menu.entrycget(0, 'label'), self.app.t('map_gallery'))
        with patch('desktop.app.webbrowser.open', return_value=True) as browser:
            self.app.open_galleries()
            browser.assert_called_once_with(personal.resolve().as_uri())
            browser.reset_mock()
            self.app.action_buttons['demo'].invoke()
            self.app.fill_gallery_menu()
            self.assertEqual(self.app.gallery_menu.index('end'), 1)
            self.app.gallery_menu.invoke(1)
            browser.assert_called_once_with(demo.resolve().as_uri())
            self.app.action_buttons['analyze'].invoke()
            self.app.fill_gallery_menu()
            self.assertEqual(self.app.gallery_menu.index('end'), 0)
            browser.reset_mock()
            self.app.action.set('demo')
            self.app.auto_open.set(True)
            self.app.client.events.put(dict(type='completed', payload=dict(
                status='success', galleries=[str(demo)], logs=[], partial_output=False)))
            self.app.poll()
            browser.assert_called_once_with(demo.resolve().as_uri())

        second = tk.Tk()
        second.withdraw()
        self.addCleanup(second.destroy)
        restarted = DesktopApp(second, directory=self.app.store.directory, game='anno1404')
        self.assertFalse(restarted.show_demo_galleries.get())
        self.assertEqual([path for _, path in restarted.available_galleries()], [personal])
        restarted.show_demo_galleries_checkbox.invoke()
        self.assertEqual([path for _, path in restarted.available_galleries()], [personal, demo])
        self.assertTrue(demo.is_file())

    def test_gallery_home_navigation_has_its_own_panel_and_keeps_the_game_draft(self):
        output = str(self.folder / 'Unsaved output')
        self.app.fields['output'].set(output)
        self.app.notebook.select(1)
        nav_buttons = self.app.home_settings_button.master.pack_slaves()
        self.assertLess(nav_buttons.index(self.app.home_settings_button), nav_buttons.index(self.app.guide_button))
        self.assertEqual(len(self.app.notebook.tabs()), 2)

        with patch('desktop.app.webbrowser.open') as browser:
            self.app.home_settings_button.invoke()
        browser.assert_not_called()
        self.assertEqual(self.app.home_panel.winfo_manager(), 'pack')
        self.assertEqual(self.app.game_panel.winfo_manager(), '')
        self.assertEqual(self.app.home_settings_button.cget('style'), 'Accent.TButton')
        self.assertEqual(self.app.open_home_button.master, self.app.gallery_button.master.master)
        self.assertEqual(self.app.gallery_group.winfo_manager(), '')
        self.assertEqual(self.app.open_home_button.winfo_manager(), 'pack')

        self.app.change_language('en')
        self.assertEqual(self.app.home_panel.winfo_manager(), 'pack')
        self.assertEqual(self.app.gallery_group.winfo_manager(), '')
        self.app.game_buttons['anno1404'].invoke()
        self.assertEqual(self.app.game_panel.winfo_manager(), 'pack')
        self.assertEqual(self.app.home_panel.winfo_manager(), '')
        self.assertEqual(self.app.gallery_group.winfo_manager(), 'pack')
        self.assertEqual(self.app.fields['output'].get(), output)
        self.assertEqual(self.app.notebook.index('current'), 1)

    def test_gallery_home_uses_all_configurations_and_can_create_a_desktop_shortcut(self):
        from desktop.gallery_home import PAGE_NAME, SHORTCUT_ICON, SHORTCUT_MARKER, SHORTCUT_NAME
        from desktop.settings_store import SettingsStore
        from shared.anno_gallery import marker, preserve_gallery_home, render_gallery

        folder = self.folder.resolve()
        other = self.app.store.open_game('anno1800').copy_to(folder / 'external' / 'settings.json')
        other.data['stamp_output'] = str(folder / 'Stempel & Häfen')
        other.save()
        self.app.store.select(other)
        stamps = other.view().stamp_output / 'stamp-gallery.html'
        stamps.parent.mkdir(parents=True)
        stamps.touch()
        maps = self.app.document.view().report_output / 'map-gallery.html'

        desktop = folder / 'Redirected desktop'
        desktop.mkdir()
        home = folder / 'Galerie Übersicht' / PAGE_NAME
        shortcut = desktop / SHORTCUT_NAME
        shortcut.write_text(f'[InternetShortcut]\nURL={home.as_uri()}\n\n{SHORTCUT_MARKER}\n', encoding='ascii')
        self.app.home_folder.set(str(home.parent))
        self.app.home_theme.set('light')
        with patch('desktop.gallery_home.windows_desktop', return_value=desktop):
            self.app.save_gallery_home(shortcut=True)

        preferences = SettingsStore(self.app.store.directory).preferences
        self.assertEqual(preferences['gallery_home_output'], str(home.parent))
        self.assertEqual(preferences['gallery_home_theme'], 'light')
        icon = home.with_name(SHORTCUT_ICON)
        shortcut_entries = shortcut.read_text(encoding='utf-16').splitlines()
        self.assertIn('URL=' + home.as_uri(), shortcut_entries)
        self.assertIn(f'IconFile={icon}', shortcut_entries)
        self.assertIn('IconIndex=0', shortcut_entries)
        self.assertEqual(icon.read_bytes(), (ROOT / 'desktop/assets/annoorganizer.ico').read_bytes())
        self.assertIn(stamps.as_uri(), home.read_text(encoding='utf-8'))
        self.assertNotIn(maps.as_uri(), home.read_text(encoding='utf-8'))

        maps.parent.mkdir(parents=True)
        original = render_gallery('<header><h1>Map</h1></header><article>Map data</article>', 'anno1404', 'map')
        maps.write_text(original, encoding='utf-8')
        with patch('desktop.app.webbrowser.open', return_value=True) as browser:
            self.app.open_gallery_home()
        browser.assert_called_once_with(home.as_uri())
        page = home.read_text(encoding='utf-8')
        self.assertIn(maps.as_uri(), page)
        self.assertIn('Anno 1404 History Edition', page)
        self.assertIn('"en"', page)
        self.assertIn('data-theme="light"', page)
        self.assertIn('[data-theme="light"]{--gallery-scheme:light;--gallery-background:#f1e5cc', page)
        self.assertIn('[data-theme="dark"]{--gallery-scheme:dark;--gallery-background:#173345', page)
        self.assertEqual(page.count('<img class="game-logo" src="data:image/png;base64,'), 2)
        self.assertEqual(page.count('target="_blank" rel="noopener"'), 2)
        linked = maps.read_text(encoding='utf-8')
        self.assertIn(f'href="{home.as_uri()}" data-i18n="nav.localHome"', marker(linked, 'navigation'))
        self.assertEqual(marker(linked, 'content'), marker(original, 'content'))
        self.assertEqual(preserve_gallery_home(maps, original), linked)

        new_home = folder / 'Anderer Galerieordner' / PAGE_NAME
        self.app.home_folder.set(str(new_home.parent))
        self.app.home_theme.set('dark')
        self.app.save_gallery_home()
        self.assertIn('data-theme="dark"', new_home.read_text(encoding='utf-8'))
        navigation = marker(maps.read_text(encoding='utf-8'), 'navigation')
        self.assertIn(new_home.as_uri(), navigation)
        self.assertNotIn(home.as_uri(), navigation)
        self.assertEqual(navigation.count('class="gallery-home-navigation"'), 1)
        new_home.unlink()
        self.assertEqual(preserve_gallery_home(maps, original), original)

    def test_gallery_home_protects_an_existing_unrelated_file(self):
        from desktop.gallery_home import PAGE_NAME

        home = self.folder.resolve() / PAGE_NAME
        home.write_text('custom page', encoding='utf-8')
        self.app.home_folder.set(str(home.parent))
        with patch('desktop.app.messagebox.showerror') as error:
            self.app.save_gallery_home()
        error.assert_called_once()
        self.assertEqual(home.read_text(encoding='utf-8'), 'custom page')
        self.assertNotIn('gallery_home_output', self.app.store.preferences)

    def test_busy_locks_interface_but_keeps_existing_galleries_readable(self):
        view = self.app.document.view()
        page = view.report_output / 'map-gallery.html'
        page.parent.mkdir(parents=True)
        page.write_text('<html>existing gallery</html>', encoding='utf-8')
        def start(*args):
            self.app.client.running = True
        selected = self.app.notebook.select()
        with patch.object(self.app.client, 'start', side_effect=start):
            self.app.generate()
        self.assertEqual(self.root.cget('cursor'), 'watch')
        self.assertTrue(all(control.instate(['disabled']) for control in self.app.controls))
        self.assertEqual(self.app.notebook.select(), selected)
        self.assertTrue(all(self.app.notebook.tab(tab, 'state') == 'disabled'
                            for tab in self.app.notebook.tabs() if tab != selected))
        self.assertTrue(self.app.cancel_button.instate(['!disabled']))
        self.assertTrue(self.app.gallery_button.instate(['!disabled']))
        self.assertTrue(self.app.gallery_menu_button.instate(['!disabled']))
        self.app.change_language('en')
        self.app.switch_game('anno1800')
        self.assertEqual(self.app.language, 'de')
        self.assertEqual(self.app.game, 'anno1404')
        self.app.client.running = False
        self.app.cleanup_snapshot()
        self.app.apply_busy()
        self.assertEqual(self.app.notebook.select(), selected)
        self.assertEqual(self.root.cget('cursor'), '')
        self.assertTrue(all(control.instate(['!disabled']) for control in self.app.controls))

    def test_close_requests_cancellation_waits_and_keeps_unsaved_changes_reviewable(self):
        self.app.fields['output'].set(str(self.folder / 'Unsaved output'))
        def start(*args):
            self.app.client.running = True
        with patch.object(self.app.client, 'start', side_effect=start):
            self.app.generate()
        with patch('desktop.app.messagebox.askyesno', return_value=False), \
                patch.object(self.app.client, 'cancel') as cancel:
            self.app.close()
            cancel.assert_not_called()
        with patch('desktop.app.messagebox.askyesno', return_value=True), \
                patch.object(self.app.client, 'cancel') as cancel:
            self.app.close()
            cancel.assert_called_once()
        self.assertTrue(self.app.closing)
        self.assertFalse(self.app.closed)
        self.assertIsNotNone(self.app.snapshot)
        self.app.client.running = False
        self.app.client.events.put(dict(type='completed', payload=dict(
            status='cancelled', galleries=[], logs=[], partial_output=False)))
        with patch('desktop.app.messagebox.askyesnocancel', return_value=None):
            self.app.poll()
        self.assertFalse(self.app.closing)
        self.assertFalse(self.app.closed)
        self.assertIsNotNone(self.app._poll_id)
        self.assertTrue(self.app.dirty())
        with patch('desktop.app.messagebox.askyesnocancel', return_value=False), \
                patch.object(self.app, 'finish_close') as finish:
            self.app.close()
            finish.assert_called_once()

    def test_use_then_import_external_config_preserves_source_and_destinations(self):
        source = self.folder / 'external.json'
        data = dict(version=1, game='anno1404', save_folders=['./Saves'],
                    output='./Private Output', custom={'keep': True})
        source.write_text(json.dumps(data), encoding='utf-8')
        before = source.read_bytes()
        with patch('desktop.app.filedialog.askopenfilename', return_value=str(source)), \
                patch('desktop.app.messagebox.askyesno', return_value=True):
            self.app.use_file()
            self.assertEqual(self.app.document.path, source.resolve())
            expected = self.app.document.view().output
            self.app.import_file()
        self.assertEqual(self.app.document.path, self.app.store.default_path('anno1404').resolve())
        self.assertEqual(self.app.document.view().output, expected)
        self.assertEqual(self.app.document.data['custom'], {'keep': True})
        self.assertEqual(source.read_bytes(), before)
        self.assertEqual(self.errors, [])

    def test_demo_runs_without_writing_personal_config_and_restores_controls(self):
        from desktop.gallery_home import write_homepage
        from shared.anno_gallery import marker

        self.app.store.preferences['gallery_home_output'] = str(self.folder / 'Overview')
        personal_gallery = self.app.document.view().report_output / 'map-gallery.html'
        personal_gallery.parent.mkdir(parents=True)
        personal_gallery.write_text('<html>personal gallery</html>', encoding='utf-8')
        personal_home = write_homepage(self.app.store, self.app.documents, self.app.gallery_home_path().parent)
        original_personal_home = personal_home.read_bytes()
        original_personal_gallery = personal_gallery.read_bytes()
        self.app.action.set('demo')
        self.app.auto_open_home.set(True)
        self.assertFalse(self.app.auto_home.get())
        self.assertFalse(self.app.auto_open.get())
        self.app.generate()
        self.notice.assert_called_once()
        self.assertIn(str(self.app.document.view().demo_output), self.notice.call_args.args[1])
        self.assertIn('Demo', self.app.status_text())
        self.assertTrue(self.app.generate_button.instate(['disabled']))
        self.assertEqual(self.app.document.path.read_bytes(), self.original_configs['anno1404'])
        # This includes a real export; match the single-game GUI smoke-test budget.
        deadline = time.monotonic() + 60
        with patch('desktop.app.webbrowser.open', return_value=True) as browser:
            while self.app.snapshot is not None and time.monotonic() < deadline:
                self.root.update()
                time.sleep(0.01)
        demo_home = self.app.gallery_home_path(demo=True)
        self.assertIsNone(self.app.snapshot,
                          f'Demo did not finish within 60 seconds: status={self.app.status}, '
                          f'worker_running={self.app.client.running}, details={self.app.details!r}')
        self.assertEqual(self.app.status, 'success', self.app.details)
        self.assertTrue(self.app.gallery_button.instate(['!disabled']))
        self.assertTrue(self.app.generate_button.instate(['!disabled']))
        self.assertEqual(self.app.document.path.read_bytes(), self.original_configs['anno1404'])
        self.assertTrue(all(Path(p).is_file() for p in self.app.last_result['galleries']))
        browser.assert_called_once_with(demo_home.as_uri())
        demo_html = demo_home.read_text(encoding='utf-8')
        self.assertIn('<title data-i18n="demo_gallery_home">Demo-Startseite</title>', demo_html)
        self.assertNotIn(personal_gallery.resolve().as_uri(), demo_html)
        for path in map(Path, self.app.last_result['galleries']):
            self.assertIn(path.resolve().as_uri(), demo_html)
            navigation = marker(path.read_text(encoding='utf-8'), 'navigation')
            self.assertIn(f'href="{demo_home.as_uri()}" data-i18n="nav.demoHome"', navigation)
        self.app.refresh_gallery_home(create=True)
        self.assertEqual(personal_home.read_bytes(), original_personal_home)
        self.assertEqual(demo_home.read_text(encoding='utf-8'), demo_html)
        self.assertEqual(personal_gallery.read_bytes(), original_personal_gallery)
        self.assertFalse(list((self.app.store.directory / 'runs').glob('job-*')))
        self.assertEqual(self.errors, [])

    def test_normal_generation_does_not_show_a_demo_notice(self):
        def start(*args):
            self.app.client.running = True
        self.app.action.set('analyze')
        with patch.object(self.app.client, 'start', side_effect=start):
            self.app.generate()
        self.notice.assert_not_called()
        self.assertNotIn('Demo', self.app.status_text())
        self.app.client.running = False
        self.app.cleanup_snapshot()

    def test_cancel_waits_for_completion_before_restoring_controls(self):
        def start(*args):
            self.app.client.running = True
        with patch.object(self.app.client, 'start', side_effect=start):
            self.app.generate()
        self.app.cancel()
        self.assertEqual(self.app.status, 'cancelling')
        self.assertTrue(self.app.generate_button.instate(['disabled']))
        self.app.client.running = False
        self.app.client.events.put(dict(type='completed', payload=dict(
            status='cancelled', galleries=[], logs=[], partial_output=False)))
        self.app.poll()
        self.assertEqual(self.app.status, 'cancelled')
        self.assertTrue(self.app.generate_button.instate(['!disabled']))
        self.assertTrue(self.app.gallery_button.instate(['disabled']))
        self.assertIsNone(self.app.snapshot)

    def test_invalid_configuration_cannot_keep_an_old_success_state(self):
        self.app.last_result = dict(status='success', galleries=['previous.html'], logs=[], partial_output=False)
        self.app.status = 'success'
        self.app.fields['output'].set(str(ROOT / 'desktop'))
        self.app.generate()
        self.assertEqual(self.app.status, 'failed')
        self.assertTrue(self.app.gallery_button.instate(['disabled']))
        self.assertIsNone(self.app.snapshot)
        self.assertFalse(self.app.client.running)
        self.assertTrue(self.errors)

    def test_missing_save_folder_is_reported_before_starting_a_worker(self):
        self.app.folder_fields[0].set(str(self.folder / 'missing-saves'))
        with patch.object(self.app.client, 'start') as start:
            self.app.generate()
        start.assert_not_called()
        self.assertIsNone(self.app.snapshot)
        self.assertEqual(self.app.status, 'failed')
        self.assertTrue(self.errors)

    def test_noninteractive_gui_smoke_covers_first_launch_and_worker(self):
        from desktop.self_test import run
        report = self.folder / 'gui-smoke.json'
        self.assertEqual(run(report, self.folder / 'self-test-state'), 0)
        self.assertEqual(json.loads(report.read_text(encoding='utf-8'))['status'], 'success')

    def test_single_game_smoke_updates_available_gallery_and_reports_missing_games(self):
        from desktop.self_test import run
        report = self.folder / 'single-game-smoke.json'
        self.assertEqual(run(report, self.folder / 'single-game-state', single_game=True), 0)
        result = json.loads(report.read_text(encoding='utf-8'))
        self.assertEqual(len(result['galleries']), 1)
        self.assertEqual({item['game'] for item in result['skipped']}, {'anno117', 'anno1800'})


if __name__ == '__main__':
    unittest.main()
