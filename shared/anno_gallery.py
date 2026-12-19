"""Render shared gallery frames with game-specific colours and embedded logos."""
import base64
from io import BytesIO
from html import escape, unescape
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import urlsplit
from urllib.request import url2pathname

HERE = Path(__file__).resolve().parent
from shared import anno_i18n as _i18n
from shared.anno_gallery_widgets import template as render_template
THEMES = {
    'anno117': {'label': 'Anno 117: Pax Romana', 'scheme': 'light', 'background': '#f1e5cc',
                'ink': '#263b37', 'muted': '#5d6657', 'heading': '#62461c', 'surface': '#fffaf0',
                'inset': '#e8dcc1', 'border': '#baa475', 'link': '#79551e'},
    'anno1800': {'label': 'Anno 1800', 'scheme': 'dark', 'background': '#173345',
                 'ink': '#edf3ee', 'muted': '#bdd0d6', 'heading': '#f3d9a4', 'surface': '#203f51',
                 'inset': '#284b5d', 'border': '#587580', 'link': '#a7dde5'},
    'anno1404': {'label': 'Anno 1404 History Edition', 'scheme': 'light', 'background': '#f3ead8',
                 'ink': '#4a3927', 'muted': '#75644c', 'heading': '#72501e', 'surface': '#fffaf0',
                 'inset': '#e8dbc0', 'border': '#c5ae7b', 'link': '#805b22'},
}

NAVIGATION_START = '<!-- gallery-navigation:start -->'
NAVIGATION_END = '<!-- gallery-navigation:end -->'
HOME_NAVIGATION = re.compile(r'<nav class="gallery-home-navigation"[^>]*>.*?</nav>', re.DOTALL)
LANGUAGE_RESOURCES = re.compile(r'<script id="gallery-language-resources" type="application/json">(.*?)</script>',
                                re.DOTALL)


def gallery_theme_css(game, selector=':root'):
    variables = ('--gallery-' + name + ':' + value for name, value in THEMES[game].items() if name != 'label')
    return selector + '{' + ';'.join(variables) + '}'


def set_home_navigation(page, navigation):
    """Replace only the generated home navigation slot, preserving other navigation."""
    before, start, remainder = page.partition(NAVIGATION_START)
    existing, end, after = remainder.partition(NAVIGATION_END)
    if not start or not end:
        return page
    return before + start + navigation + HOME_NAVIGATION.sub('', existing, count=1) + end + after


def link_gallery_home(page, href, *, demo=False):
    """Link an existing generated gallery and update its embedded translations."""
    resources = LANGUAGE_RESOURCES.search(page)
    if resources is None or NAVIGATION_START not in page:
        return page
    labels = _i18n.load_resources(HERE.parent / 'templates/locales')
    key = 'nav.demoHome' if demo else 'nav.localHome'
    fallback = escape(labels['de'][key])
    navigation = (f'<nav class="gallery-home-navigation" data-i18n-aria-label="{key}" '
                  f'aria-label="{fallback}"><a href="{escape(href)}" data-i18n="{key}">'
                  f'{fallback}</a></nav>')
    embedded = json.loads(resources[1])
    for language in ('de', 'en'):
        embedded[language][key] = labels[language][key]
    page = page[:resources.start(1)] + _i18n.script_json(embedded) + page[resources.end(1):]
    return set_home_navigation(page, navigation)


def preserve_gallery_home(target, page):
    """Retain an existing local home link when a CLI or worker replaces a gallery."""
    if target.is_file() and not target.is_symlink():
        try:
            previous = target.read_text(encoding='utf-8-sig')
        except UnicodeError:
            return page
        navigation = HOME_NAVIGATION.search(previous.partition(NAVIGATION_START)[2].partition(NAVIGATION_END)[0])
        if navigation:
            link = re.search(r'<a href="([^"]+)"', navigation[0])
            if link:
                try:
                    url = urlsplit(unescape(link[1]))
                    path = ('//' + url.netloc if url.netloc else '') + url.path
                    if url.scheme == 'file' and Path(url2pathname(path)).is_file():
                        return set_home_navigation(page, navigation[0])
                except (OSError, ValueError):
                    pass
    return page


def marker(page, name):
    match = re.search(r'<!-- gallery-' + name + r':start -->(.*?)<!-- gallery-' + name + r':end -->',
                      page, flags=re.DOTALL)
    if match is None:
        raise ValueError('Missing shared gallery section: ' + name)
    return match[1]


def logo_markup(image, label, *, display_height=None):
    """Hide alpha margins and embed a PNG sized for a double-density display."""
    from PIL import Image

    with Image.open(image) as bitmap:
        width, height = bitmap.size
        left, top, right, bottom = bitmap.convert('RGBA').getchannel('A').getbbox() or (0, 0, width, height)
        bitmap = bitmap.convert('RGBA')
    visible_width, visible_height = right - left, bottom - top
    scale = min(270 / width, 150 / height)
    if display_height is not None:
        scale = display_height / visible_height
    geometry = (f'--logo-width:{visible_width * scale:.6f}px;'
                f'--logo-aspect:{visible_width}/{visible_height};'
                f'--logo-image-width:{100 * width / visible_width:.6f}%;'
                f'--logo-left:{-100 * left / visible_width:.6f}%;'
                f'--logo-top:{-100 * top / visible_height:.6f}%')
    pixel_scale = min(1, 2 * scale)
    if pixel_scale < 1:
        bitmap = bitmap.resize((max(1, round(width * pixel_scale)),
                                max(1, round(height * pixel_scale))), Image.Resampling.LANCZOS)
    encoded = BytesIO()
    bitmap.save(encoded, format='PNG', optimize=True, icc_profile=None)
    original = image.read_bytes()
    optimized = encoded.getvalue()
    # Preserve the original compressed profile verbatim. Recompressing iCCP
    # produces different snapshot bytes with different bundled zlib versions.
    position = 8
    while position + 12 <= len(original):
        length = int.from_bytes(original[position:position + 4], 'big')
        end = position + length + 12
        if original[position + 4:position + 8] == b'iCCP':
            optimized = optimized[:33] + original[position:end] + optimized[33:]
            break
        position = end
    payload = min((original, optimized), key=len)
    data = base64.b64encode(payload).decode('ascii')
    return (f'<div class="gallery-logo" style="{geometry}">'
            f'<img class="game-logo" src="data:image/png;base64,{data}" alt="{escape(label)}"></div>')


ANNO1404_EDITION_LABELS = {'base': 'Anno 1404', 'venice': 'Anno 1404: Venedig',
                           'history': 'Anno 1404 History Edition'}


def edition_logo_markup(images, edition):
    image = images / f'game-logo-{edition}.png'
    prepared = image.with_suffix('.html')
    if not image.is_file() and prepared.is_file():
        return prepared.read_text(encoding='utf-8')
    return logo_markup(image, ANNO1404_EDITION_LABELS[edition], display_height=120)


class StampInventory(HTMLParser):
    """Count exported cards independently of filters and translated text."""
    def __init__(self, content):
        super().__init__(convert_charrefs=True)
        self.count = 0
        self.regions = set()
        self.feed(content)

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag == 'article' and 'card' in values.get('class', '').split():
            self.count += 1
            if values.get('data-region'):
                self.regions.add(values['data-region'])


def stamp_totals(content, resources):
    inventory = StampInventory(content)
    badges = []
    for key, count in [('stamp.total', inventory.count), ('stamp.regions', len(inventory.regions))]:
        key += '.one' if count == 1 else ''
        text = resources['de'][key]
        badges.append('<span class="stamp-total" data-i18n="' + key
                      + '" data-i18n-params="' + escape('{"count":' + str(count) + '}', quote=True)
                      + '">' + text.format(count=count) + '</span>')
    return '<div class="stamp-totals">' + ''.join(badges) + '</div>'


def render_gallery(page, game, kind):
    if kind not in ('map', 'stamp'):
        raise ValueError('Unknown gallery kind: ' + str(kind))
    theme = THEMES[game]
    title_match = re.search(r'<title\b[^>]*>(.*?)</title>', page, flags=re.DOTALL | re.IGNORECASE)
    title = title_match[1] if title_match else escape(theme['label'])
    folder = HERE.parent / 'templates'
    catalogue = ('id="search"' in page and 'id="region"' in page) if kind == 'stamp' else ('id="variants"' in page or 'id="cards"' in page)
    styles = []
    if catalogue and game == 'anno1404':
        styles.append((folder / 'map_grid.css').read_text(encoding='utf-8'))
    if not catalogue:
        for match in re.finditer(r'<style\b([^>]*)>(.*?)</style>', page, flags=re.DOTALL | re.IGNORECASE):
            if not re.search(r'id=["\']gallery-theme["\']', match[1]):
                styles.append(match[2])
    def keep_script(match):
        if re.search(r'id=["\'](?:gallery-(?:language-resources|i18n|stamp-viewer|map-viewer|map-ownership|scroll-top|catalog)|map-catalog-runtime|stamp-catalog-runtime)["\']', match[1]):
            return False
        return True
    scripts = '\n'.join(match[0] for match in re.finditer(r'<script\b([^>]*)>.*?</script>', page,
                         flags=re.DOTALL | re.IGNORECASE) if keep_script(match))
    if '<!-- gallery-content:start -->' in page:
        header, content, navigation, footer = (marker(page, name) for name in ('header', 'content', 'navigation', 'footer'))
    else:
        body = re.sub(r'<(?:style|script)\b[^>]*>.*?</(?:style|script)>', '', page,
                      flags=re.DOTALL | re.IGNORECASE)
        body = re.sub(r'<head\b[^>]*>.*?</head>', '', body, flags=re.DOTALL | re.IGNORECASE)
        body = re.sub(r'<title>.*?</title>', '', body, flags=re.DOTALL | re.IGNORECASE)
        body = re.sub(r'<!doctype[^>]*>|</?(?:html|body|main)\b[^>]*>|<meta\b[^>]*>', '', body,
                      flags=re.IGNORECASE)
        match = re.search(r'<header\b[^>]*>(.*?)</header>', body, flags=re.DOTALL | re.IGNORECASE)
        if match is None:
            raise ValueError('Gallery header missing')
        header = match[1]
        body = body[:match.start()] + body[match.end():]
        navigation_match = re.search(r'<nav\b[^>]*>.*?</nav>', body, flags=re.DOTALL | re.IGNORECASE)
        navigation = navigation_match[0] if navigation_match else ''
        if navigation_match:
            body = body[:navigation_match.start()] + body[navigation_match.end():]
        footer_match = re.search(r'<footer\b[^>]*>(.*?)</footer>', body, flags=re.DOTALL | re.IGNORECASE)
        footer = footer_match[1] if footer_match else ''
        if footer_match:
            body = body[:footer_match.start()] + body[footer_match.end():]
        content = body.strip()
    header = re.sub(r'<img\b[^>]*class=["\'][^"\']*\bgame-logo\b[^"\']*["\'][^>]*>', '', header,
                    flags=re.IGNORECASE).strip()
    if kind == 'stamp':
        header = re.sub(r'<p class="gallery-updated">.*?</p>', '', header, flags=re.DOTALL).strip()
        header = re.sub(r'<div\b[^>]*class=[\"\'](?:summary|stamp-totals)[\"\'][^>]*>.*?</div>', '', header, flags=re.DOTALL).strip()
        date = re.search(r'(?:Stand|Aktualisiert):\s*([^<·]+)', footer)
        if date is None:
            raise ValueError('Stamp gallery update timestamp missing')
        if 'data-i18n=' not in footer:
            footer = 'Stand: ' + date[1].strip()
    # Shared snapshots store footer text rather than a second nested footer element.
    footer = re.sub(r'^<footer[^>]*>(.*?)</footer>$', r'\1', footer.strip(), flags=re.DOTALL)
    content = re.sub(r'<p class="card-navigation">.*?</p>', '', content, flags=re.DOTALL)
    content = re.sub(r'<dialog\b[^>]*id="viewer"[^>]*>.*?</dialog>', '', content, flags=re.DOTALL).strip()
    if kind == 'stamp':
        header += '\n<p class="gallery-updated">' + footer + '</p>'
    images = HERE.parent / game / 'docs/images'
    if game == 'anno1404':
        logo = '<div class="gallery-edition-logos">' + ''.join(
            edition_logo_markup(images, edition) for edition in ANNO1404_EDITION_LABELS) + '</div>'
    else:
        logo = logo_markup(images / 'game-logo.png', theme['label'])
    theme_css = gallery_theme_css(game)
    scripts += '\n<script id="gallery-catalog">' + (folder / 'gallery_catalog.js').read_text(encoding='utf-8') + '</script>'
    if catalogue:
        runtime = 'stamp_catalog.js' if kind == 'stamp' else 'map_catalog.js'
        identifier = 'stamp-catalog-runtime' if kind == 'stamp' else 'map-catalog-runtime'
        scripts += '\n<script id="' + identifier + '">' + (folder / runtime).read_text(encoding='utf-8') + '</script>'
    if kind == 'map':
        scripts = re.sub(r'<script id="gallery-island-resources">.*?</script>', '', scripts, flags=re.DOTALL)
        scripts += '\n<script id="gallery-island-resources">' + (folder / 'island_resources.js').read_text(encoding='utf-8') + '</script>'
        scripts += '\n<script id="gallery-map-viewer">' + (folder / 'map_viewer.js').read_text(encoding='utf-8') + '</script>'
        scripts += '\n<script id="gallery-map-ownership">' + (folder / 'map_ownership.js').read_text(encoding='utf-8') + '</script>'
    scripts += '\n<script id="gallery-stamp-viewer">' + (folder / 'stamp_viewer.js').read_text(encoding='utf-8') + '</script>'
    scripts += '\n<script id="gallery-scroll-top">' + (folder / 'gallery_scroll_top.js').read_text(encoding='utf-8') + '</script>'
    resources = _i18n.load_resources(folder / 'locales')
    geometry_key = 'map.geometry' + game.removeprefix('anno')
    header = re.sub(
        r'(<span\b[^>]*\bdata-i18n=["\']' + re.escape(geometry_key) + r'["\'][^>]*>).*?(</span>)',
        lambda match: match[1] + escape(resources['de'][geometry_key]) + match[2],
        header, flags=re.DOTALL)
    navigation = re.sub(
        r'(<span\b[^>]*\bdata-i18n=["\']nav\.demos["\'][^>]*>).*?(</span>)',
        lambda match: match[1] + escape(resources['de']['nav.demos']) + match[2],
        navigation, flags=re.DOTALL)

    if kind == 'stamp':
        header += '\n' + stamp_totals(content, resources)
    language_switch = '<div class="gallery-language" role="group" aria-label="Sprache" data-i18n-aria-label="language.label"><button type="button" data-gallery-language="de" aria-pressed="true" lang="de">DE</button><button type="button" data-gallery-language="en" aria-pressed="false" lang="en">EN</button></div>'
    ownership_switch = ''
    if kind == 'map' and ('data-owned-src=' in content or 'data-others-src=' in content):
        ownership_switch = ('<div class="map-ownership-controls">'
                            '<label class="owned-map-switch"><input type="checkbox" data-owned-toggle disabled>'
                            '<span data-i18n="map.showOwned">Eigene Inseln markieren</span></label>'
                            '<label class="owned-map-switch"><input type="checkbox" data-others-toggle disabled>'
                            '<span data-i18n="map.showOthers">Andere Spieler markieren</span></label></div>')
    viewer = render_template('gallery_viewer.html', dict(
        CLASS='map-viewer' if kind == 'map' else 'stamp-viewer',
        HISTORY_KEY='annoMapViewer' if kind == 'map' else 'annoStampViewer',
        LANGUAGE_SWITCH=language_switch, OWNERSHIP_SWITCH=ownership_switch,
        ZOOM=('<button type="button" id="zoom" aria-pressed="false" data-i18n="viewer.originalSize">'
              'Originalgrösse</button>') if kind == 'map' else ''))
    template = (folder / (kind + '_gallery.html')).read_text(encoding='utf-8')
    replacements = {'TITLE': title, 'COMPONENT_CSS': '\n'.join(styles),
                    'THEME_CSS': theme_css, 'SHARED_CSS': '\n'.join(
                        (folder / name).read_text(encoding='utf-8') for name in
                        ('gallery_layout.css', kind + '_gallery.css', 'gallery_i18n.css', 'gallery_scroll_top.css')),
                    'GAME': game, 'LOGO': logo, 'HEADER': header, 'CONTENT': content,
                    'NAVIGATION': navigation, 'FOOTER': '<footer class="gallery-footer">' + footer + '</footer>' if footer else '',
                    'LANGUAGE_SWITCH': language_switch,
                    'OWNERSHIP_SWITCH': ownership_switch,
                    'LOCALIZATION': '<script id="gallery-language-resources" type="application/json">' + _i18n.script_json(resources) + '</script>\n<script id="gallery-i18n">' + (folder / 'gallery_i18n.js').read_text(encoding='utf-8') + '</script>',
                    'SCRIPTS': scripts,
                    'IMAGE_VIEWER': viewer}
    if kind == 'map':
        from shared.anno_island_gallery import icon_css
        replacements['SHARED_CSS'] += '\n' + (folder/'island_resources.css').read_text(encoding='utf-8') + '\n' + icon_css(game)
    # Substitute once so marker-looking text inside user data is not interpreted.
    rendered = re.sub(r'@@([A-Z_]+)@@', lambda match: replacements[match[1]], template)
    return _i18n.bind_messages(rendered, resources, kind)
