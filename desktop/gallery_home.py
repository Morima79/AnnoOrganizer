"""Build the offline overview of galleries from the desktop configurations."""
import ctypes
from html import escape
import os
from pathlib import Path

from desktop.language import resources
from desktop.settings_store import ConfigDocument, GAMES, ROOT
from shared.anno_gallery import THEMES, gallery_theme_css, link_gallery_home, logo_markup
from shared.anno_gallery_widgets import template
from shared.anno_i18n import script_json
from shared.anno_output_lock import canonical, overlaps, reserve_paths
from shared.anno_output_transaction import publish_files, temporary_directory
from shared.anno_settings import protect_output

PAGE_NAME = 'annoorganizer-start.html'
DEMO_PAGE_NAME = 'annoorganizer-demo-start.html'
PAGE_MARKER = '<!-- AnnoOrganizer local gallery home -->'
SHORTCUT_NAME = 'ANNO - Galerien.url'
SHORTCUT_MARKER = '[AnnoOrganizerGalleryHome]'
SHORTCUT_ICON = 'annoorganizer-gallery.ico'


def gallery_pages(view, *, demo=None):
    """Yield existing gallery entries in display order for one game."""
    candidates = [('map_gallery', view.report_output / 'map-gallery.html'),
                  ('demo_map_gallery', view.demo_output / 'reports/map-gallery.html')]
    if view.game != 'anno1404':
        candidates += [('stamp_gallery', view.stamp_output / 'stamp-gallery.html'),
                       ('demo_stamp_gallery', view.demo_output / 'stamps/stamp-gallery.html')]
    seen = set()
    for key, path in candidates:
        if demo is not None and key.startswith('demo_') != demo:
            continue
        if path not in seen and path.is_file():
            seen.add(path)
            yield key, path


def homepage_directory(store, value):
    folder = Path(os.path.expandvars(value)).expanduser() if value else Path('gallery-home')
    return (store.directory / folder).resolve()


def write_homepage(store, documents, folder, *, theme=None, demo=False):
    if theme is None:
        theme = store.preferences.get('gallery_home_theme', 'dark')
    if theme not in ('light', 'dark'):
        theme = 'dark'
    views = []
    for game in GAMES:
        try:
            document = documents.get(game)
            if document is None:
                path = store.preferences.get('configurations', {}).get(game, store.default_path(game))
                document = ConfigDocument.load(game, path)
            views.append(document.view())
        except (OSError, ValueError, KeyError):
            continue

    sources = [path for view in views for path in view.all_sources()]
    personal_outputs = set()
    if demo:
        personal_outputs = {canonical(path) for view in views for path in (view.report_output, view.stamp_output)}
    protect_output(folder, sources, container=True)
    if any(folder.is_relative_to(ROOT / name) for name in ('site', '.git', '.github')):
        raise ValueError(str(folder))

    title_key = 'demo_gallery_home' if demo else 'gallery_home'
    keys = ('language', title_key, 'gallery_home_empty', 'map_gallery', 'stamp_gallery',
            'demo_map_gallery', 'demo_stamp_gallery')
    messages = {lang: {key: labels[key] for key in keys}
                for lang, labels in (('de', resources('de')), ('en', resources('en')))}
    german = messages['de']
    sections, targets = [], set()
    for view in views:
        links = []
        for key, path in gallery_pages(view, demo=demo):
            target = path.resolve()
            if any(overlaps(canonical(target), output) for output in personal_outputs):
                continue
            links.append(f'<li><a href="{escape(target.as_uri())}" target="_blank" rel="noopener" '
                         f'data-i18n="{key}">{escape(german[key])}</a></li>')
            if not path.is_symlink() and not target.is_relative_to(ROOT / 'site'):
                targets.add(target)
        if links:
            filename = 'game-logo-history.png' if view.game == 'anno1404' else 'game-logo.png'
            image = ROOT / view.game / 'docs/images' / filename
            label = escape(THEMES[view.game]['label'])
            logo = logo_markup(image, '', display_height=57)
            sections.append(f'<section class="game" data-game="{view.game}">'
                            f'<h2 class="game-name">{label}</h2><div class="gallery-brand-row">{logo}</div>'
                            f'<ul>{"".join(links)}</ul></section>')
    content = ('<div class="games">' + '\n'.join(sections) + '</div>' if sections else
               f'<p data-i18n="gallery_home_empty">{escape(german["gallery_home_empty"])}</p>')
    templates = ROOT / 'templates'
    page = template('local_gallery_home.html', {
        'MARKER': PAGE_MARKER, 'CONTENT': content, 'TITLE': escape(german[title_key]), 'TITLE_KEY': title_key,
        'THEME': theme,
        'THEME_CSS': '\n'.join(gallery_theme_css(game, f':root[data-theme="{appearance}"]')
                               for appearance, game in (('light', 'anno117'), ('dark', 'anno1800'))),
        'LANGUAGE_CSS': (templates / 'gallery_i18n.css').read_text(encoding='utf-8'),
        'LANGUAGE_RESOURCES': script_json(messages),
        'LANGUAGE_RUNTIME': (templates / 'gallery_i18n.js').read_text(encoding='utf-8'),
    })
    destination = folder / (DEMO_PAGE_NAME if demo else PAGE_NAME)
    with reserve_paths([destination, *targets]):
        payload = page.encode('utf-8')
        changes = [] if existing_generated(destination, PAGE_MARKER) == payload else [(destination, payload)]
        for target in sorted(targets):
            original = target.read_bytes().decode('utf-8')
            linked = link_gallery_home(original, destination.as_uri(), demo=demo)
            if linked != original:
                protect_output(target.parent, sources)
                changes.append((target, linked.encode('utf-8')))
        publish_changes(changes)
    return destination


def windows_desktop():
    buffer = ctypes.create_unicode_buffer(32768)
    # CSIDL_DESKTOPDIRECTORY resolves the user's physical, possibly redirected desktop.
    if ctypes.windll.shell32.SHGetFolderPathW(None, 0x10, None, 0, buffer) != 0:
        raise OSError('Windows Desktop folder is unavailable.')
    return Path(buffer.value)


def write_shortcut(page):
    destination = windows_desktop() / SHORTCUT_NAME
    icon = page.with_name(SHORTCUT_ICON)
    icon_data = (ROOT / 'desktop/assets/annoorganizer.ico').read_bytes()
    content = (f'[InternetShortcut]\r\nURL={page.as_uri()}\r\n'
               f'IconFile={icon}\r\nIconIndex=0\r\n\r\n{SHORTCUT_MARKER}\r\n')
    # Windows INI files use a UTF-16 BOM for paths outside ASCII.
    payload = content.encode('ascii' if content.isascii() else 'utf-16')
    with reserve_paths([destination, icon]):
        previous = existing_generated(destination, SHORTCUT_MARKER)
        if icon.is_symlink() or (icon.exists() and icon.read_bytes() != icon_data):
            raise FileExistsError(str(icon))
        changes = [] if icon.is_file() else [(icon, icon_data)]
        if previous != payload:
            changes.append((destination, payload))
        publish_changes(changes)
    if changes:
        # SHCNE_UPDATEITEM and SHCNF_PATHW tell Explorer to refresh its icon.
        ctypes.windll.shell32.SHChangeNotify(0x2000, 5, ctypes.c_wchar_p(str(destination)), None)
    return destination


def existing_generated(destination, marker):
    """Read a previous generated file while rejecting unrelated destinations."""
    if destination.is_symlink():
        raise FileExistsError(str(destination))
    if destination.exists():
        previous = destination.read_bytes()
        encoding = 'utf-16' if previous.startswith((b'\xff\xfe', b'\xfe\xff')) else 'utf-8-sig'
        if marker not in previous.decode(encoding).splitlines()[:8]:
            raise FileExistsError(str(destination))
        return previous


def publish_changes(changes):
    if not changes:
        return
    with temporary_directory('anno-gallery-home-') as stage:
        stage = Path(stage)
        pairs = []
        for index, (target, data) in enumerate(changes):
            target.parent.mkdir(parents=True, exist_ok=True)
            source = stage / str(index)
            source.write_bytes(data)
            pairs.append((source, target))
        publish_files(pairs, stage / 'previous')
