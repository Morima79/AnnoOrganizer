"""Reuse complete PNG sets only when their visual inputs and bytes still match."""
import hashlib
import json
from pathlib import Path

from shared.anno_output_transaction import cached_report_file, fingerprint, REUSED_MAP_IMAGES


def map_images_match(output, entries):
    """Check the bytes of a complete set of regular files in the map image directory."""
    if not isinstance(entries, dict) or not entries:
        return False
    directory = Path(output) / 'map-images'
    try:
        if directory.is_symlink() or getattr(directory.lstat(), 'st_file_attributes', 0) & 0x400:
            return False
        for name, digest in entries.items():
            if Path(name).name != name or '\\' in name or not name.endswith('.png'):
                return False
            path = directory / name
            if path.is_symlink() or getattr(path.lstat(), 'st_file_attributes', 0) & 0x400:
                return False
            if fingerprint(path) != digest:
                return False
    except OSError:
        return False
    return True


def write_reused_map_images(stage, entries):
    manifest = Path(stage) / REUSED_MAP_IMAGES
    if entries:
        manifest.write_text(json.dumps(dict(version=1, files=entries)), encoding='utf-8')
    else:
        manifest.unlink(missing_ok=True)


class MapRenderCache:
    filename = 'map-render-cache.json'

    def __init__(self, game, output, stage):
        self.output, self.stage = Path(output), Path(stage)
        self.reused = {}
        try:
            previous = json.loads(cached_report_file(game, output, self.filename).read_text(encoding='utf-8'))
            self.previous = previous.get('entries', {}) if previous.get('version') == 1 else {}
            if not isinstance(self.previous, dict):
                self.previous = {}
        except (OSError, ValueError, AttributeError):
            self.previous = {}
        self.current = {}

    @staticmethod
    def signature(inputs):
        return hashlib.sha256(json.dumps(inputs, sort_keys=True).encode()).hexdigest()

    @staticmethod
    def signer(suffix):
        """Reuse encoded common dependencies without changing existing signatures."""
        encoded = json.dumps(suffix, sort_keys=True)

        def signature(inputs):
            prefix = json.dumps(inputs, sort_keys=True)
            combined = prefix[:-1] + (', ' if inputs else '') + encoded + ']'
            return hashlib.sha256(combined.encode()).hexdigest()

        return signature

    def restore(self, signature):
        entry = self.previous.get(signature)
        if not isinstance(entry, dict) or not isinstance(entry.get('files'), dict) or not entry['files']:
            return None
        if self.signature(entry.get('metadata')) != entry.get('metadata_digest'):
            return None
        if not map_images_match(self.output, entry['files']):
            return None
        self.reused.update(entry['files'])
        self.current[signature] = entry
        return entry.get('metadata')

    def remember(self, signature, names, metadata):
        names = tuple(names)
        for name in names:
            self.reused.pop(name, None)
        self.current[signature] = dict(metadata=metadata, metadata_digest=self.signature(metadata), files={
            name: hashlib.sha256((self.stage/'map-images'/name).read_bytes()).hexdigest() for name in names})

    def write(self):
        (self.stage/self.filename).write_text(json.dumps(
            dict(version=1, entries=self.current), ensure_ascii=False), encoding='utf-8')
        write_reused_map_images(self.stage, self.reused)
