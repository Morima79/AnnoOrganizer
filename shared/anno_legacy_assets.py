"""Read original 1404 island previews without modifying installed archives."""
from functools import lru_cache
from io import BytesIO
from pathlib import Path
import hashlib
import json
import re
import struct
import zlib

from PIL import Image

from shared.anno_file_formats import rda_index, read_asset


def decode_block(data, flags):
    if flags & 2:
        data = bytearray(data)
        state = 0xA2C2A
        for offset in range(0, len(data) - 1, 2):
            state = (state * 214013 + 2531011) & 0xffffffff
            key = (state >> 16) & 0x7fff
            data[offset] ^= key & 255
            data[offset + 1] ^= key >> 8
    return zlib.decompress(data) if flags & 1 else bytes(data)


def legacy_index(path):
    """RDA 2.0 uses 32-bit offsets, encrypted directories and optional resident blocks."""
    with path.open('rb') as file:
        size = path.stat().st_size
        def read(offset, length):
            if offset < 0 or length < 0 or offset + length > size:
                raise ValueError('Invalid RDA asset bounds')
            file.seek(offset)
            value = file.read(length)
            if len(value) != length:
                raise ValueError('Incomplete RDA asset')
            return value
        if read(0, 36) != 'Resource File V2.0'.encode('utf-16le'):
            raise ValueError('Unsupported legacy RDA version')
        offset, = struct.unpack('<I', read(1044, 4))
        visited = set()
        while offset not in (0, size, 0xffffffff) and offset not in visited:
            visited.add(offset)
            flags, count, packed, plain, following = struct.unpack('<5I', read(offset, 20))
            if count and not flags & 8:
                start = offset - packed - (8 if flags & 4 else 0)
                directory = decode_block(read(start, packed), flags)
                if len(directory) != plain or plain != count * 540:
                    raise ValueError('Invalid legacy RDA directory')
                resident = None
                if flags & 4:
                    block_size, block_plain = struct.unpack('<2I', read(offset - 8, 8))
                    resident = (start - block_size, block_size, block_plain)
                for index in range(count):
                    entry = index * 540
                    name = directory[entry:entry+520].decode('utf-16le').split('\0', 1)[0].replace('\\', '/').lower()
                    position, length, raw = struct.unpack_from('<3I', directory, entry+520)
                    yield name, dict(path=str(path), flags=flags, resident=resident,
                                     position=position, length=length, raw=raw)
            offset = following


def legacy_asset(record):
    with open(record['path'], 'rb') as file:
        if record['resident']:
            start, packed, plain = record['resident']
            file.seek(start)
            block = decode_block(file.read(packed), record['flags'])
            if len(block) != plain:
                raise ValueError('Invalid resident asset length')
            value = block[record['position']:record['position']+record['raw']]
        else:
            file.seek(record['position'])
            value = decode_block(file.read(record['length']), record['flags'])
    if len(value) != record['raw']:
        raise ValueError('Invalid island preview length')
    return value


class IslandPreviews:
    """Index only previews; archive fingerprints invalidate indexes and map renders."""
    def __init__(self, folder, cache):
        folder = Path(folder)
        root = folder.parent if folder.name.lower() == 'maindata' else folder
        def order(path):
            return (path.stem.lower().startswith('patch'),
                    int(re.search(r'\d+', path.stem)[0]) if re.search(r'\d+', path.stem) else -1,
                    path.name.lower())
        archives = [path for sub in ('maindata', 'addon', 'ahe')
                    for path in sorted((root/sub).glob('*.rda'), key=order)
                    if path.stem.lower().startswith(('data', 'patch', 'a4he'))]
        fingerprint = [(str(p.resolve()), p.stat().st_size, p.stat().st_mtime_ns) for p in archives]
        self.signature = hashlib.sha256(json.dumps(fingerprint).encode()).hexdigest()
        cache = Path(cache) / ('island-previews-' + self.signature + '.json')
        try:
            self.records = json.loads(cache.read_text(encoding='utf-8'))
            if not isinstance(self.records, dict):
                raise ValueError('Invalid island preview cache')
        except (OSError, ValueError):
            self.records = {}
            for archive in archives:
                with archive.open('rb') as file:
                    modern = file.read(18) == b'Resource File V2.2'
                for name, record in (rda_index(archive) if modern else legacy_index(archive)):
                    if '/levels/islands/' in name and name.endswith('.png') and not name.endswith('_minimap.png'):
                        self.records[name] = record
            cache.parent.mkdir(parents=True, exist_ok=True)
            cache.write_text(json.dumps(self.records), encoding='utf-8')

    @lru_cache(maxsize=64)
    def image(self, filename):
        key = str(filename).replace('\\', '/').lower().removesuffix('.isd') + '.png'
        record = self.records.get(key)
        if record is None:
            return None
        raw = legacy_asset(record) if isinstance(record, dict) else read_asset(record)
        with Image.open(BytesIO(raw)) as image:
            return image.convert('RGB')
