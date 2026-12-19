"""Validate the portable, static public demo snapshots without installed games."""
import argparse
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit
from zipfile import BadZipFile, ZipFile

if __package__:
    from .publish_demo_workbooks import GAMES, workbook_images
else:
    from publish_demo_workbooks import GAMES, workbook_images


IMAGE_SUFFIXES = {'.png', '.jpg', '.jpeg', '.svg', '.webp'}
CSS_URL = re.compile(r'''url\(\s*["']?([^\s"')]+)["']?\s*\)''', re.IGNORECASE)


class References(HTMLParser):
    def __init__(self):
        super().__init__()
        self.references = []
        self.in_style = False

    def handle_starttag(self, tag, attrs):
        self.references.extend(value for key, value in attrs
                               if key in ('href', 'src', 'data-full', 'data-owned-src', 'data-others-src', 'data-players-src') and value)
        for key, value in attrs:
            if key == 'style' and value:
                self.references.extend(CSS_URL.findall(value))
        self.in_style = tag == 'style' or self.in_style

    def handle_data(self, data):
        if self.in_style:
            self.references.extend(CSS_URL.findall(data))

    def handle_endtag(self, tag):
        if tag == 'style':
            self.in_style = False


def validate_download(workbook, archive, published_maps):
    try:
        with ZipFile(archive) as package:
            if package.testzip() is not None:
                raise ValueError('Invalid offline ZIP: ' + str(archive))
            if workbook.name not in package.namelist() or package.read(workbook.name) != workbook.read_bytes():
                raise ValueError('Offline ZIP workbook differs from the separate download: ' + str(archive))
            images = workbook_images(workbook)
            expected = sorted([workbook.name, *images])
            if sorted(package.namelist()) != expected:
                raise ValueError('Offline ZIP does not match the workbook image links: ' + str(archive))
            for image in images:
                published = published_maps / image
                if published.is_file() and package.read(image) != published.read_bytes():
                    raise ValueError(f'Offline ZIP image differs from the public gallery: {archive.name} / {image}')
    except BadZipFile as error:
        raise ValueError('Invalid demo download ZIP: ' + str(archive)) from error


def validate_site(folder):
    folder = Path(folder).resolve()
    expected = ['index.html', 'guide/index.html', 'save-manager-guide/index.html', 'anno117/maps/index.html', 'anno117/stamps/index.html',
                'anno1800/maps/index.html', 'anno1800/stamps/index.html', 'anno1404/maps/index.html']
    for name in expected:
        if not (folder / name).is_file():
            raise ValueError('Missing demo page: ' + name)
    pages = list(folder.rglob('*.html'))
    if len(pages) != len(expected):
        raise ValueError('Expected one landing page, two user guides and five galleries')
    referenced = set()
    for page in pages:
        text = page.read_text(encoding='utf-8')
        if re.search(r'(?:(?<![A-Za-z])[A-Za-z]:[\\/]|file:/{2,}|OneDrive|LokaleDaten)', text):
            raise ValueError('Local machine path in ' + str(page))
        parser = References()
        parser.feed(text)
        for reference in parser.references:
            url = urlsplit(reference)
            if url.scheme or url.netloc or not url.path:
                continue
            target = (page.parent / unquote(url.path)).resolve()
            if not target.is_relative_to(folder):
                raise ValueError('Reference escapes site: ' + reference)
            if target.is_dir():
                target /= 'index.html'
            if not target.is_file():
                raise ValueError(f'{page}: missing target {reference}')
            referenced.add(target)
    allowed = IMAGE_SUFFIXES | {'.html'}
    downloads = {f'downloads/{game}-map-demo{suffix}'
                 for game in GAMES for suffix in ('.xlsx', '.zip')}
    for path in sorted(folder.rglob('*')):
        if not path.is_file() or path == folder / '.nojekyll':
            continue
        if path.suffix not in allowed and path.relative_to(folder).as_posix() not in downloads:
            raise ValueError('Unexpected public file: ' + str(path))
        if path.suffix in IMAGE_SUFFIXES and path not in referenced:
            raise ValueError('Unreferenced public image: ' + str(path))
    for game in GAMES:
        workbook = folder / f'downloads/{game}-map-demo.xlsx'
        archive = workbook.with_suffix('.zip')
        if workbook.exists() or archive.exists():
            if not workbook.is_file() or not archive.is_file():
                raise ValueError('Incomplete demo download pair: ' + game)
            validate_download(workbook, archive, folder / game / 'maps')
    print(f'Validated {len(pages)} pages, image/navigation references and demo downloads.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', nargs='?', type=Path, default=Path(__file__).resolve().parents[1] / 'site')
    validate_site(parser.parse_args().folder)
