"""Generate and verify public website guides and resources."""
import argparse
from html.parser import HTMLParser
import importlib.util
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

ROOT = Path(__file__).resolve().parents[1]
guide_spec = importlib.util.spec_from_file_location('guide_renderer', ROOT / 'scripts/render_user_guide.py')
guide_renderer = importlib.util.module_from_spec(guide_spec)
guide_spec.loader.exec_module(guide_renderer)
render_user_guide = guide_renderer.render_user_guide
GUIDES = ((False, 'guide'), (True, 'save-manager-guide'))


class StaticMessages(HTMLParser):
    attributes = {'data-i18n', 'data-i18n-placeholder', 'data-i18n-aria-label',
                  'data-i18n-title', 'data-i18n-alt', 'data-i18n-content'}

    def __init__(self):
        super().__init__()
        self.keys = set()

    def handle_starttag(self, tag, attrs):
        self.keys.update(value for key, value in attrs if key in self.attributes)


def render_page(name, extra=None):
    spec = importlib.util.spec_from_file_location('landing_i18n', ROOT / 'shared/anno_i18n.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    folder = ROOT / 'templates'
    values = {
        'LANGUAGE_RUNTIME': (folder / 'gallery_i18n.js').read_text(encoding='utf-8'),
        'LANGUAGE_CSS': (folder / 'gallery_i18n.css').read_text(encoding='utf-8'),
    }
    values.update(extra or {})
    template = (folder / name).read_text(encoding='utf-8')
    before, marker, after = template.partition('@@LANGUAGE_RESOURCES@@')
    if not marker:
        raise ValueError('Missing website language resources: ' + name)
    before, after = (re.sub(r'@@([A-Z_]+)@@', lambda match: values[match[1]], part)
                     for part in (before, after))
    messages = StaticMessages()
    messages.feed(before + after)
    resources = module.load_resources(folder / 'locales')
    missing = messages.keys - resources['de'].keys()
    if missing:
        raise ValueError(f'Unknown website translations in {name}: {sorted(missing)}')
    keys = messages.keys | {key + '.one' for key in messages.keys if key + '.one' in resources['de']}
    selected = {language: {key: texts[key] for key in sorted(keys)} for language, texts in resources.items()}
    return before + module.script_json(selected) + after


def render_landing_page():
    return render_page('demo_index.html')


def sync(check=False):
    """Generate guides using the public site as the source for their screenshots."""
    mismatches = []
    pages = [(ROOT / 'site/index.html', render_landing_page())]
    for save_manager, online_folder in GUIDES:
        target = ROOT / 'site' / online_folder / 'index.html'
        pages.append((target, render_user_guide(render_page, save_manager=save_manager)))
    for target, content in pages:
        if not target.is_file() or target.read_text(encoding='utf-8') != content:
            mismatches.append(str(target.relative_to(ROOT)))
            if not check:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(content, encoding='utf-8', newline='\n')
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
                content = page.read_text(encoding='utf-8')
                if kind == 'stamp':
                    from shared.anno_stamp_catalog import refresh_stamp_page
                    content = refresh_stamp_page(content, game)
                page.write_text(module.render_gallery(content, game, kind), encoding='utf-8', newline='\n')
        print('Refreshed the demo landing page and five gallery frames without reading game data.')
