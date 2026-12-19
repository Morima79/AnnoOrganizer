"""Copy approved demo reports and package their referenced map images for offline use."""
import argparse
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import sys
from urllib.parse import unquote
import xml.etree.ElementTree as ET
from zipfile import BadZipFile, ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from shared.anno_output_lock import canonical, reserve_paths
from shared.anno_output_transaction import RecoveryError, outside_onedrive, publish_files, temporary_directory
from shared.anno_settings import GAMES, user_cache_directory

DOWNLOAD_NAMES = tuple(f'{game}-map-demo{suffix}' for game in GAMES for suffix in ('.xlsx', '.zip'))
PENDING = 'pending.json'


def workbook_images(workbook):
    """Accept only relative map-image links, never arbitrary files or machine paths."""
    images = set()
    with ZipFile(workbook) as package:
        if package.testzip() is not None:
            raise ValueError('Invalid workbook ZIP: ' + str(workbook))
        for name in package.namelist():
            if not name.endswith(('.xml', '.rels')):
                continue
            text = package.read(name).decode('utf-8')
            if re.search(r'(?:(?<![A-Za-z])[A-Za-z]:[\\/]|file:/{2,}|OneDrive)', text):
                raise ValueError('Local machine path in demo workbook: ' + str(workbook))
            if not name.endswith('.rels'):
                continue
            for link in ET.fromstring(text):
                if link.get('TargetMode') != 'External':
                    continue
                target = unquote(link.get('Target', '')).replace('\\', '/')
                path = PurePosixPath(target)
                if (len(path.parts) != 2 or path.parts[0] != 'map-images'
                        or path.suffix.lower() != '.png' or '..' in path.parts):
                    raise ValueError('Unexpected workbook link: ' + target)
                images.add(path.as_posix())
    if not images:
        raise ValueError('Demo workbook has no map-image links: ' + str(workbook))
    return sorted(images)


def validate_download(workbook, archive, published_maps=None):
    try:
        with ZipFile(archive) as package:
            if package.testzip() is not None:
                raise ValueError('Invalid offline ZIP: ' + str(archive))
            images = workbook_images(workbook)
            if workbook.name not in package.namelist() or package.read(workbook.name) != workbook.read_bytes():
                raise ValueError('Offline ZIP workbook differs from the separate download: ' + str(archive))
            if sorted(package.namelist()) != sorted([workbook.name, *images]):
                raise ValueError('Offline ZIP does not match the workbook image links: ' + str(archive))
            if published_maps is not None:
                for image in images:
                    published = published_maps / image
                    if not published.is_file():
                        raise ValueError(f'Offline ZIP image is missing from the public gallery: {archive.name} / {image}')
                    if package.read(image) != published.read_bytes():
                        raise ValueError(f'Offline ZIP image differs from the public gallery: {archive.name} / {image}')
    except BadZipFile as error:
        raise ValueError('Invalid demo download ZIP: ' + str(archive)) from error


@contextmanager
def reserve_downloads(output, recovery):
    if os.name == 'nt':
        with reserve_paths([output]):
            yield
    else:
        import fcntl

        recovery.parent.mkdir(parents=True, exist_ok=True)
        with recovery.with_suffix('.lock').open('a+b') as stream:
            fcntl.flock(stream, fcntl.LOCK_EX)
            yield


def stage_downloads(reports_root, stage):
    for game in GAMES:
        report = Path(reports_root) / game / 'reports' / f'{game}-map-seeds.xlsx'
        workbook = stage / f'{game}-map-demo.xlsx'
        archive = workbook.with_suffix('.zip')
        shutil.copyfile(report, workbook)
        images = workbook_images(workbook)
        with ZipFile(archive, 'w') as package:
            members = [(workbook.name, workbook), *((image, report.parent / image) for image in images)]
            for name, source in members:
                if not source.is_file():
                    raise ValueError('Missing map image: ' + name)
                # Use the ZIP epoch and fixed Unix file metadata on all hosts.
                entry = ZipInfo(name)
                entry.create_system = 3
                entry.external_attr = 0o100644 << 16
                package.writestr(entry, source.read_bytes(), compress_type=ZIP_DEFLATED, compresslevel=6)
        validate_download(workbook, archive)


def clear_download_backup(recovery):
    # Disarm recovery before deleting the snapshot. A later run can remove leftovers.
    (recovery / PENDING).unlink(missing_ok=True)
    for name in (*DOWNLOAD_NAMES, 'pending.tmp'):
        (recovery / name).unlink(missing_ok=True)
    if recovery.exists():
        recovery.rmdir()


def check_download_destinations(output):
    for name in DOWNLOAD_NAMES:
        target = output / name
        if target.is_symlink() or (target.exists() and not target.is_file()):
            raise ValueError('Invalid demo download destination: ' + str(target))


def backup_downloads(output, recovery):
    recovery.mkdir(parents=True, exist_ok=True)
    existing = []
    for name in DOWNLOAD_NAMES:
        if (output / name).is_file():
            shutil.copyfile(output / name, recovery / name)
            existing.append(name)
    marker = recovery / 'pending.tmp'
    with marker.open('w', encoding='utf-8') as stream:
        json.dump(existing, stream)
        stream.flush()
        os.fsync(stream.fileno())
    marker.replace(recovery / PENDING)


def recover_downloads(output, recovery, stage):
    marker = recovery / PENDING
    if not marker.is_file():
        return
    existing = json.loads(marker.read_text(encoding='utf-8'))
    if not isinstance(existing, list) or any(name not in DOWNLOAD_NAMES for name in existing) or len(set(existing)) != len(existing):
        raise ValueError('Invalid demo download recovery record: ' + str(marker))
    if existing:
        output.mkdir(parents=True, exist_ok=True)
    restore = stage / 'restore'
    restore.mkdir()
    pairs = []
    for name in existing:
        source = restore / name
        shutil.copyfile(recovery / name, source)
        pairs.append((source, output / name))
    removals = [output / name for name in DOWNLOAD_NAMES if name not in existing and (output / name).is_file()]
    publish_files(pairs, stage / 'restore-previous', removals)


def download_recovery_directory(output):
    identity = hashlib.sha256(str(canonical(output)).encode('utf-8')).hexdigest()
    recovery = user_cache_directory('anno117').parent / 'demo-downloads' / identity
    if not outside_onedrive(recovery):
        raise ValueError('Demo download recovery directory must be outside OneDrive: ' + str(recovery))
    return recovery


def publish(reports_root, output):
    output = Path(output).resolve()
    recovery = download_recovery_directory(output)
    with reserve_downloads(output, recovery), temporary_directory('anno-demo-downloads-') as directory:
        stage = Path(directory)
        check_download_destinations(output)
        recover_downloads(output, recovery, stage)
        clear_download_backup(recovery)
        stage_downloads(reports_root, stage)
        check_download_destinations(output)
        output.mkdir(parents=True, exist_ok=True)
        backup_downloads(output, recovery)
        try:
            publish_files([(stage / name, output / name) for name in DOWNLOAD_NAMES], stage / 'previous')
        except RecoveryError:
            raise
        except BaseException:
            clear_download_backup(recovery)
            raise
        clear_download_backup(recovery)
    print(f'Updated {len(DOWNLOAD_NAMES)} demo downloads in {output}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reports-root', type=Path, default=ROOT / 'local-data/statistics-demo')
    parser.add_argument('--output', type=Path, default=ROOT / 'site/downloads')
    args = parser.parse_args()
    publish(args.reports_root, args.output)
