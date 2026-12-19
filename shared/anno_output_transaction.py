"""Stage gallery outputs outside OneDrive and retain failed-publication recovery."""
from contextlib import contextmanager
from html.parser import HTMLParser
import errno
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import tempfile
from urllib.parse import unquote, urlsplit
from shared.anno_gallery import preserve_gallery_home
from shared.anno_settings import output_cache_directory


REPORT_CACHE_FILES = {
    'anno117': ('anno117-scan.json', 'anno117-maps.json', 'anno117-statistics.json', 'map-render-cache.json'),
    'anno1800': ('anno-scan.json', 'anno-maps.jsonl', 'anno1800-statistics.json', 'map-render-cache.json'),
    'anno1404': ('.anno-1404-cache.json', 'anno1404-statistics.json'),
}
REPORT_LOCK_FILES = {'anno117': '.anno117-analysis.lock',
                     'anno1800': '.anno-analysis.lock', 'anno1404': '.anno-1404.lock'}
STAMP_CACHE_FILES = ('inventory.json', 'footprints.json', 'game-signature.json',
                     'rda-index.json', 'resident-index.json', 'object-definitions.json', 'source-checksums.json',
                     'analysis.json', 'assets.xml', 'texts_german.xml', 'templates.xml')
REUSED_MAP_IMAGES = 'map-reused-images.json'


class MapImageNames:
    """Keep logical map filenames in local state, independent of rendered content."""
    filename = 'map-image-names.json'

    def __init__(self, game, output):
        self.output = Path(output)
        cache = output_cache_directory(game, 'reports', output) / self.filename
        try:
            self.names = json.loads(cache.read_text(encoding='utf-8'))
            if not isinstance(self.names, dict):
                self.names = {}
        except (OSError, ValueError):
            self.names = {}
        self._owners = {}
        for key, name in self.names.items():
            if self._valid_name(name):
                self._owners.setdefault(os.path.normcase(name), key)

    @staticmethod
    def _valid_name(name):
        return isinstance(name, str) and Path(name).name == name and name.endswith('.png')

    def name(self, identity, legacy):
        key = hashlib.sha256(json.dumps(identity, sort_keys=True).encode()).hexdigest()
        name = self.names.get(key)
        if (not self._valid_name(name)
                or self._owners.get(os.path.normcase(name)) != key):
            # Adopt an existing image before allocating a new stable filename.
            if (self._valid_name(legacy) and os.path.normcase(legacy) not in self._owners
                    and (self.output / 'map-images' / legacy).is_file()):
                name = legacy
            else:
                name = f'Map-{key[:24]}.png'
                suffix = 0
                while os.path.normcase(name) in self._owners:
                    suffix += 1
                    name = f'Map-{key[:24]}-{suffix}.png'
            self.names[key] = name
            self._owners[os.path.normcase(name)] = key
        return name

    def write(self, stage):
        (Path(stage) / self.filename).write_text(json.dumps(self.names, sort_keys=True), encoding='utf-8')


def stamp_thumbnail(relative, previous, directory, output):
    """Preserve existing thumbnail names; allocate new ones from the PNG path."""
    if previous and isinstance(previous.get('thumb'), str):
        old = Path(output) / previous['thumb']
        if old.resolve().parent == Path(directory).resolve() and old.suffix.lower() == '.jpg':
            return old
    return Path(directory) / (hashlib.sha256(relative.encode()).hexdigest()[:16] + '.jpg')


class RecoveryError(OSError):
    """Publication left recovery files that must survive context cleanup."""


def outside_onedrive(path):
    """Reject configured and recognisable OneDrive locations after resolution."""
    path = Path(path).resolve()
    roots = [Path(os.environ[key]).resolve() for key in
             ('OneDrive', 'OneDriveConsumer', 'OneDriveCommercial') if os.environ.get(key)]
    return not any(path.is_relative_to(root) for root in roots) and not any(
        part.lower() == 'onedrive' or part.lower().startswith('onedrive - ') for part in path.parts)


def staging_directory(prefix='.annoorganizer-stage-'):
    """Allocate an owned working directory outside synchronised output folders."""
    configured = os.environ.get('ANNOORGANIZER_TEMP_DIR', '').strip()
    candidates = [Path(os.path.expandvars(configured)).expanduser()] if configured else []
    candidates.append(Path(tempfile.gettempdir()))
    for candidate in candidates:
        if not candidate.is_absolute() or not candidate.is_dir() or not outside_onedrive(candidate):
            continue
        try:
            return Path(tempfile.mkdtemp(prefix=prefix, dir=candidate)).resolve()
        except OSError:
            continue
    raise OSError('Kein beschreibbarer temporärer Ordner ausserhalb von OneDrive verfügbar.')


def cleanup_directory(root):
    """Remove only an owned working tree, retrying copied read-only attributes."""
    if root.is_symlink() or root.resolve() != root or getattr(root.lstat(), 'st_file_attributes', 0) & 0x400:
        raise ValueError('Temporärer Ausgabeordner ist nicht mehr sicher erreichbar.')
    def retry_readonly(function, path, exc_info):
        if not isinstance(exc_info[1], PermissionError):
            raise exc_info[1]
        path = Path(path)
        if path.is_symlink() or not path.resolve().is_relative_to(root):
            raise ValueError('Arbeitskopie ist nicht mehr sicher erreichbar: ' + str(path))
        path.chmod(path.stat().st_mode | stat.S_IWRITE)
        function(path)
    shutil.rmtree(root, onerror=retry_readonly)


@contextmanager
def temporary_directory(prefix):
    """Retain rollback files if publication could not restore an output."""
    root = staging_directory(prefix)
    keep = False
    try:
        yield str(root)
    except RecoveryError:
        keep = True
        raise
    finally:
        if not keep and not (root / 'RECOVERY.json').exists():
            cleanup_directory(root)


def replace_file(source, target):
    """Support different temporary/output volumes without masking other errors."""
    try:
        os.replace(source, target)
    except OSError as exc:
        if exc.errno != errno.EXDEV:
            raise
        # The caller journals before copying so a partially written file rolls back.
        shutil.copyfile(source, target)
        Path(source).unlink()


def restore_files(journal):
    """Return unresolved rollback records; unchanged locked files need no restore."""
    failures = []
    for target, backup in reversed(journal):
        try:
            if backup is None:
                target.unlink(missing_ok=True)
            elif not target.is_file() or fingerprint(target) != fingerprint(backup):
                replace_file(backup, target)
        except OSError:
            failures.append(dict(target=str(target), backup=str(backup) if backup else None))
    return failures


def referenced_map_images(html):
    """Collect image names once for staged and published output cleanup."""
    live = set()

    class References(HTMLParser):
        def handle_starttag(self, tag, attrs):
            for key, value in attrs:
                if value is None or not (key in ('href', 'src') or key.startswith('data-')):
                    continue
                if not value.startswith(('map-images/', './map-images/')):
                    continue
                url = urlsplit(value)
                if not url.scheme and not url.netloc:
                    path = Path(unquote(url.path))
                    if path.parent == Path('map-images'):
                        live.add(os.path.normcase(path.name))

    References().feed(html)
    return live


def obsolete_map_images(html, output, *, references=None):
    """Find unused generated PNGs, including ownership variants referenced by data attributes."""
    images = Path(output) / 'map-images'
    if not images.exists():
        return []
    if images.is_symlink() or getattr(images.lstat(), 'st_file_attributes', 0) & 0x400:
        raise ValueError('Kartenbildordner darf keine Verknüpfung sein: ' + str(images))
    live = referenced_map_images(html) if references is None else references
    return [path for path in images.iterdir()
            if path.suffix.lower() == '.png' and os.path.normcase(path.name) not in live
            and path.is_file() and not path.is_symlink()
            and not getattr(path.lstat(), 'st_file_attributes', 0) & 0x400]


def publish_files(pairs, backup_root, removals=()):
    """Publish map files with recovery data kept outside the final output tree."""
    backup_root.mkdir(parents=True)
    journal = []
    try:
        for source, target in pairs:
            if target.is_file() and fingerprint(source) == fingerprint(target):
                continue
            backup = backup_root / str(len(journal)) if target.is_file() else None
            if backup is not None:
                shutil.copy2(target, backup)
            journal.append((target, backup))
            replace_file(source, target)
        # Remove obsolete images only after the new reports have been published.
        for target in removals:
            backup = backup_root / str(len(journal))
            shutil.copy2(target, backup)
            journal.append((target, backup))
            target.unlink()
    except BaseException as original:
        failures = restore_files(journal)
        if failures:
            manifest = backup_root.parent / 'RECOVERY.json'
            try:
                manifest.write_text(json.dumps(failures, indent=2), encoding='utf-8')
            except OSError:
                pass
            raise RecoveryError('Wiederherstellung unvollständig. Sicherungsdaten bleiben erhalten: '
                                + str(backup_root.parent)) from original
        raise


def cached_report_file(game, output, name):
    """Read existing output-local metadata until successful publication migrates it."""
    if name not in REPORT_CACHE_FILES[game]:
        raise ValueError('Unknown report cache file: ' + str(name))
    target = output_cache_directory(game, 'reports', output) / name
    return target if target.is_file() else Path(output) / name


def publish_map_report(game, stage, output, workbook, *, workbook_source=None, workbook_references=()):
    """Publish map outputs together, preserving a separately configured workbook."""
    workbook.parent.mkdir(parents=True, exist_ok=True)
    images = output / 'map-images'
    images.mkdir(exist_ok=True)
    for target in (workbook, *(output / name for name in ('map-gallery.html', *REPORT_CACHE_FILES[game]))):
        if target.exists() and not target.is_file():
            raise ValueError(f'Ausgabeziel ist keine Datei: {target}')
    pairs = [(source, images / source.name) for source in (stage / 'map-images').glob('*.png')]
    pairs.append((stage / (workbook_source or workbook.name), workbook))
    pairs.append((stage / 'map-gallery.html', output / 'map-gallery.html'))
    publish_report_files(game, stage, output, pairs, workbook_references=workbook_references)


def publish_report_files(game, stage, output, pairs, *, workbook_references=()):
    """Publish deliverables and internal state together, then remove legacy state."""
    cache = output_cache_directory(game, 'reports', output)
    cache.mkdir(parents=True, exist_ok=True)
    page = stage / 'map-gallery.html'
    html = page.read_text(encoding='utf-8')
    linked = preserve_gallery_home(output / page.name, html)
    if linked != html:
        page.write_text(linked, encoding='utf-8', newline='\n')
    workbook_references = set(workbook_references)
    references = referenced_map_images(html)
    references.update(workbook_references)
    verified = verify_reused_map_images(stage, output, references)
    if workbook_references:
        staged = {os.path.normcase(source.name) for source, target in pairs if target.parent == output / 'map-images'}
        missing = workbook_references - verified - staged
        if missing:
            raise ValueError('Kartenbild für den Excel-Bericht fehlt: ' + ', '.join(sorted(missing)))
    unused = set(obsolete_map_images(html, stage, references=references))
    pairs = [(source, target) for source, target in pairs if source not in unused]
    pairs.extend((stage / name, cache / name) for name in REPORT_CACHE_FILES[game])
    if (stage / MapImageNames.filename).is_file():
        pairs.append((stage / MapImageNames.filename, cache / MapImageNames.filename))
    removals = obsolete_map_images(html, output, references=references)
    removals.extend(Path(output) / name for name in
                    (*REPORT_CACHE_FILES[game], REPORT_LOCK_FILES[game])
                    if (Path(output) / name).is_file())
    publish_files(pairs, stage / 'previous', removals)


def fingerprint(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def reused_map_image_digests(stage):
    """Read the registered images without opening the PNGs."""
    manifest = Path(stage) / REUSED_MAP_IMAGES
    if not manifest.is_file():
        return {}
    document = json.loads(manifest.read_text(encoding='utf-8'))
    if (not isinstance(document, dict) or document.get('version') != 1
            or not isinstance(document.get('files'), dict)):
        raise ValueError('Ungültige Liste wiederverwendeter Kartenbilder.')
    for name, expected in document['files'].items():
        if (Path(name).name != name or '\\' in name or not name.endswith('.png')
                or not isinstance(expected, str) or len(expected) != 64
                or any(c not in '0123456789abcdef' for c in expected)):
            raise ValueError('Ungültiger Verweis auf ein wiederverwendetes Kartenbild.')
    return document['files']


def verify_reused_map_images(stage, output, references):
    """Recheck unchanged final images before publishing any report changes."""
    digests = reused_map_image_digests(stage)
    if not digests:
        return set()
    images = Path(output) / 'map-images'
    if images.is_symlink() or getattr(images.lstat(), 'st_file_attributes', 0) & 0x400:
        raise ValueError('Kartenbildordner darf keine Verknüpfung sein: ' + str(images))
    verified = set()
    for name, expected in digests.items():
        if os.path.normcase(name) not in references:
            continue
        path = images / name
        if ((Path(stage) / 'map-images' / name).exists() or not path.is_file()
                or path.is_symlink() or getattr(path.lstat(), 'st_file_attributes', 0) & 0x400
                or fingerprint(path) != expected):
            raise ValueError('Wiederverwendetes Kartenbild wurde verändert oder fehlt: ' + str(path))
        verified.add(os.path.normcase(name))
    return verified


def files_in(root):
    """Reject output-tree links instead of following them into unrelated data."""
    files = {}
    if not root.exists():
        return files
    pending = [root]
    while pending:
        folder = pending.pop()
        for path in folder.iterdir():
            stat = path.lstat()
            if path.is_symlink() or getattr(stat, 'st_file_attributes', 0) & 0x400:
                raise ValueError('Verknüpfungen innerhalb der Ausgabe werden nicht unterstützt: ' + str(path))
            if path.is_dir():
                pending.append(path)
            elif path.is_file():
                files[path.relative_to(root).as_posix()] = fingerprint(path)
            else:
                raise ValueError('Unbekannter Dateityp in der Ausgabe: ' + str(path))
    return files


def stamp_metadata(settings, name):
    """Locate stamp-specific metadata in the isolated internal cache."""
    if name not in ('inventory.json', 'footprints.json'):
        raise ValueError('Unknown stamp metadata file: ' + str(name))
    return settings.stamp_cache / name


def remove_empty_directory(path):
    """Remove an empty legacy folder, including a Windows read-only folder."""
    path = Path(path)
    if (not path.is_dir() or path.is_symlink()
            or getattr(path, 'is_junction', lambda: False)() or any(path.iterdir())):
        return
    mode = path.stat().st_mode
    try:
        path.chmod(mode | stat.S_IWRITE)
        path.rmdir()
    except OSError:
        if path.exists():
            path.chmod(mode)


class StagedTree:
    def __init__(self, target, subfolder):
        self.target = Path(target).resolve()
        self.before = files_in(self.target)
        self.target.parent.mkdir(parents=True, exist_ok=True)
        self.root = staging_directory()
        self._owned_root = self.root
        self.stage = self.root / subfolder
        self.stage.mkdir(parents=True)
        self.keep = False
        try:
            if self.target.exists():
                shutil.copytree(self.target, self.stage, dirs_exist_ok=True)
                # OneDrive and Windows directory metadata may copy read-only flags.
                # Change attributes only inside our owned working copy.
                for folder, directories, filenames in os.walk(self.stage):
                    for path in [Path(folder), *(Path(folder) / name for name in filenames)]:
                        self.make_writable(path)
        except BaseException:
            self.cleanup()
            raise

    def make_writable(self, path):
        path = Path(path)
        if path.is_symlink() or not path.resolve().is_relative_to(self.root):
            raise ValueError('Arbeitskopie ist nicht mehr sicher erreichbar: ' + str(path))
        path.chmod(path.stat().st_mode | stat.S_IWRITE)

    def cleanup(self):
        if not self.keep:
            if self.root != self._owned_root or self.root.is_symlink() or getattr(self.root.lstat(), 'st_file_attributes', 0) & 0x400:
                raise ValueError('Temporärer Ausgabeordner ist nicht mehr sicher erreichbar.')
            cleanup_directory(self.root)


def publish(trees, checkpoint):
    changes, removals = [], []
    for tree in trees:
        if files_in(tree.target) != tree.before:
            raise ValueError('Die Ausgabe wurde während der Verarbeitung extern geändert: ' + str(tree.target))
        after = files_in(tree.stage)
        changes.extend((tree, name) for name, digest in after.items() if tree.before.get(name) != digest)
        removals.extend((tree, name) for name in tree.before.keys() - after.keys())
    checkpoint()
    journal = []
    try:
        # Publish resources first, HTML entry points last, obsolete resources after HTML.
        for tree, name in sorted(changes, key=lambda item: (item[1].lower().endswith('.html'), item[1])):
            target = tree.target / name
            target.parent.mkdir(parents=True, exist_ok=True)
            backup = tree.root / 'rollback' / name if name in tree.before else None
            if backup is not None:
                backup.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(target, backup)
            journal.append((tree, target, backup))
            replace_file(tree.stage / name, target)
        for tree, name in removals:
            target, backup = tree.target / name, tree.root / 'rollback' / name
            backup.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(target, backup)
            journal.append((tree, target, backup))
            target.unlink()
    except BaseException as original:
        failures = []
        recovery = []
        for tree, target, backup in reversed(journal):
            try:
                if backup is None:
                    target.unlink(missing_ok=True)
                else:
                    if not target.is_file() or fingerprint(target) != fingerprint(backup):
                        replace_file(backup, target)
            except OSError as exc:
                tree.keep = True
                failures.append(str(exc))
                recovery.append((tree, dict(target=str(target), backup=str(backup) if backup else None)))
        if failures:
            # Never delete the only remaining copy if a viewer/editor blocks rollback.
            roots = ', '.join(str(tree.root) for tree in trees if tree.keep)
            for tree in trees:
                if tree.keep:
                    try:
                        (tree.root / 'RECOVERY.json').write_text(json.dumps(
                            [record for owner, record in recovery if owner is tree], indent=2), encoding='utf-8')
                    except OSError:
                        pass
            raise OSError('Wiederherstellung unvollständig. Sicherungsdaten bleiben erhalten: ' + roots) from original
        raise


@contextmanager
def stamp_transaction(settings, checkpoint):
    """Preserve references/caches and publish only after complete generation."""
    checkpoint()
    stamp_target = settings.stamp_output.resolve()
    cache_target = settings.stamp_cache.resolve()
    if stamp_target.is_relative_to(cache_target) or cache_target.is_relative_to(stamp_target):
        raise ValueError('Stempelausgabe und Ressourcen-Cache dürfen sich nicht überschneiden.')
    legacy_target = settings.report_output / 'stamp-gallery'
    if legacy_target.exists() and (legacy_target.resolve().is_relative_to(stamp_target)
                                  or stamp_target.is_relative_to(legacy_target.resolve())):
        raise ValueError('Stempelausgabe und bisheriger Ressourcen-Cache dürfen sich nicht überschneiden.')
    trees = []
    try:
        stamps = StagedTree(settings.stamp_output, 'stamps')
        trees.append(stamps)
        cache = StagedTree(cache_target, 'stamp-cache')
        trees.append(cache)
        if legacy_target.exists():
            legacy = StagedTree(legacy_target, 'legacy-cache')
            trees.append(legacy)
            for name in STAMP_CACHE_FILES:
                source, target = legacy.stage / name, cache.stage / name
                if source.is_file():
                    if not target.exists():
                        shutil.copy2(source, target)
                    source.unlink()
        data = dict(settings.data, stamp_output=str(stamps.stage))
        staged = type(settings).from_data(settings.game, settings.filename, data)
        staged._stamp_cache = cache.stage
        yield staged
        publish(trees, checkpoint)
        # Only remove the legacy folder if it contains no remaining user files.
        remove_empty_directory(legacy_target)
    finally:
        for tree in reversed(trees):
            tree.cleanup()
