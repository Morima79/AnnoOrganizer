"""Generate and verify central offline guides and public website resources."""
import argparse
import importlib.util
from pathlib import Path
import re
import shutil
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

ROOT = Path(__file__).resolve().parents[1]
guide_spec = importlib.util.spec_from_file_location('guide_renderer', ROOT / 'scripts/render_user_guide.py')
guide_renderer = importlib.util.module_from_spec(guide_spec)
guide_spec.loader.exec_module(guide_renderer)
render_user_guide = guide_renderer.render_user_guide
GUIDES = ((False, 'guide', 'user-guide', 'user-guide-117-*.jpg'),
          (True, 'save-manager-guide', 'save-manager-guide', 'save-manager-*.jpg'))


def render_page(name, extra=None):
    spec = importlib.util.spec_from_file_location('landing_i18n', ROOT / 'shared/anno_i18n.py')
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
    """Generate guides and website image copies without duplicating game resources."""
    mismatches = []
    pages = [(ROOT / 'site/index.html', render_landing_page())]
    images = []
    for save_manager, online_folder, offline_stem, pattern in GUIDES:
        for target, online in ((ROOT / 'site' / online_folder / 'index.html', True),
                               (ROOT / 'docs' / (offline_stem + '.html'), False)):
            pages.append((target, render_user_guide(render_page, online=online, save_manager=save_manager)))
        images.extend((source, ROOT / 'site' / online_folder / 'images' / source.name)
                      for source in (ROOT / 'docs/images').glob(pattern))
    for target, content in pages:
        if not target.is_file() or target.read_text(encoding='utf-8') != content:
            mismatches.append(str(target.relative_to(ROOT)))
            if not check:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(content, encoding='utf-8', newline='\n')
    for source, target in images:
        if not target.is_file() or target.read_bytes() != source.read_bytes():
            mismatches.append(str(target.relative_to(ROOT)))
            if not check:
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, target)
    if check and mismatches:
        raise ValueError('Generated guides or website resources differ: ' + ', '.join(mismatches))
    print('Generated guides and website resources verified.' if check
          else f'Updated {len(mismatches)} generated guides and website resources.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    options = parser.add_mutually_exclusive_group()
    options.add_argument('--check', action='store_true')
    options.add_argument('--refresh-site', action='store_true',
                         help='Also update the demo landing page and frames of the five public galleries')
    args = parser.parse_args()
    sync(args.check)
    if args.refresh_site:
        for game in ('anno117', 'anno1800', 'anno1404'):
            spec = importlib.util.spec_from_file_location('gallery_' + game,
                                                          ROOT / 'shared/anno_gallery.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            for kind in (('map',) if game == 'anno1404' else ('map', 'stamp')):
                folder = 'maps' if kind == 'map' else 'stamps'
                page = ROOT / 'site' / game / folder / 'index.html'
                page.write_text(module.render_gallery(page.read_text(encoding='utf-8'), game, kind),
                                encoding='utf-8', newline='\n')
        print('Refreshed the demo landing page and five gallery frames without reading game data.')
