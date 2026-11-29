"""Bundle canonical gallery templates with each independently usable Anno project."""
import argparse
import importlib.util
from pathlib import Path
import re
import shutil

ROOT = Path(__file__).resolve().parents[1]
guide_spec = importlib.util.spec_from_file_location('guide_renderer', ROOT / 'scripts/render_user_guide.py')
guide_renderer = importlib.util.module_from_spec(guide_spec)
guide_spec.loader.exec_module(guide_renderer)
render_user_guide = guide_renderer.render_user_guide
GUIDES = ((False, 'guide', 'user-guide', 'user-guide-117-*.jpg'),
          (True, 'save-manager-guide', 'save-manager-guide', 'save-manager-*.jpg'))


def render_page(name, extra=None):
    spec = importlib.util.spec_from_file_location('landing_i18n', ROOT / 'templates/anno_i18n.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    folder = ROOT / 'templates'
    values = {
        'LANGUAGE_RESOURCES': module.script_json(module.load_resources(folder / 'locales')),
        'LANGUAGE_RUNTIME': (folder / 'gallery_i18n.js').read_text(encoding='utf-8'),
        'LANGUAGE_CSS': (folder / 'gallery_i18n.css').read_text(encoding='utf-8'),
    }
    values.update(extra or {})
    template = (folder / name).read_text(encoding='utf-8')
    return re.sub(r'@@([A-Z_]+)@@', lambda match: values[match[1]], template)


def render_landing_page():
    return render_page('demo_index.html')


def sync(check=False):
    mismatches = []
    for game in ('anno117', 'anno1800', 'anno1404'):
        for name in ('anno_output_transaction.py', 'anno_output_lock.py', 'anno_settings.py', 'anno_worker.py', 'anno_execution.py', 'anno_gallery.py', 'anno_i18n.py', 'anno_save_summary.py', 'anno_save_statistics.py', 'anno_map_catalog.py', 'anno_map_markers.py', 'anno_map_variants.py', 'anno_game_settings.py', 'game_settings.json', 'map_catalog.html', 'map_catalog.js', 'map_gallery.html', 'map_gallery.css', 'map_viewer.html', 'map_viewer.js', 'map_ownership.js', 'stamp_gallery.html', 'stamp_gallery.css', 'stamp_viewer.js', 'gallery_i18n.js', 'gallery_i18n.css', 'gallery_scroll_top.js', 'gallery_scroll_top.css', 'locales/de.json', 'locales/en.json'):
            source = ROOT / 'templates' / name
            target = ROOT / game / 'tools' / (name if name.endswith('.py') else 'gallery_templates/' + name)
            if not target.is_file() or source.read_bytes() != target.read_bytes():
                mismatches.append(str(target.relative_to(ROOT)))
                if not check:
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(source, target)
    if check and (ROOT / 'site/index.html').read_text(encoding='utf-8') != render_landing_page():
        mismatches.append('site/index.html')
    if check:
        for save_manager, online_folder, offline_stem, pattern in GUIDES:
            for target, online in ((ROOT / 'site' / online_folder / 'index.html', True),
                                   (ROOT / 'docs' / (offline_stem + '.html'), False)):
                if not target.is_file() or target.read_text(encoding='utf-8') != render_user_guide(render_page, online=online, save_manager=save_manager):
                    mismatches.append(str(target.relative_to(ROOT)))
            for source in (ROOT / 'docs/images').glob(pattern):
                target = ROOT / 'site' / online_folder / 'images' / source.name
                if not target.is_file() or target.read_bytes() != source.read_bytes():
                    mismatches.append(str(target.relative_to(ROOT)))
    if check and mismatches:
        raise ValueError('Gallery template copies differ: ' + ', '.join(mismatches))
    print('Gallery template copies verified.' if check else f'Synchronised {len(mismatches)} gallery files.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    options = parser.add_mutually_exclusive_group()
    options.add_argument('--check', action='store_true')
    options.add_argument('--refresh-site', action='store_true',
                         help='Also update the demo landing page and frames of the five public galleries')
    args = parser.parse_args()
    sync(args.check)
    if args.refresh_site:
        (ROOT / 'site/index.html').write_text(render_landing_page(), encoding='utf-8', newline='\n')
        for save_manager, online_folder, offline_stem, pattern in GUIDES:
            for target, online in ((ROOT / 'site' / online_folder / 'index.html', True),
                                   (ROOT / 'docs' / (offline_stem + '.html'), False)):
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(render_user_guide(render_page, online=online, save_manager=save_manager), encoding='utf-8', newline='\n')
            images = ROOT / 'site' / online_folder / 'images'
            images.mkdir(parents=True, exist_ok=True)
            for source in (ROOT / 'docs/images').glob(pattern):
                shutil.copyfile(source, images / source.name)
        for game in ('anno117', 'anno1800', 'anno1404'):
            spec = importlib.util.spec_from_file_location('gallery_' + game,
                                                          ROOT / game / 'tools/anno_gallery.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            for kind in (('map',) if game == 'anno1404' else ('map', 'stamp')):
                folder = 'maps' if kind == 'map' else 'stamps'
                page = ROOT / 'site' / game / folder / 'index.html'
                page.write_text(module.render_gallery(page.read_text(encoding='utf-8'), game, kind),
                                encoding='utf-8', newline='\n')
        print('Refreshed the demo landing page and five gallery frames without reading game data.')
