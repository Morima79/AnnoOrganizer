"""Reuse complete PNG sets only when their visual inputs and bytes still match."""
import hashlib
import json
from pathlib import Path

from shared.anno_output_transaction import cached_report_file, fingerprint, REUSED_MAP_IMAGES


class MapRenderCache:
    filename = 'map-render-cache.json'

    def __init__(self, game, output, stage, *, materialize=True):
        self.output, self.stage = Path(output), Path(stage)
        self.materialize = materialize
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
        try:
            images = {}
            for name, digest in entry['files'].items():
                if Path(name).name != name or '\\' in name or not name.endswith('.png'):
                    return None
                path = self.output / 'map-images' / name
                if path.is_symlink() or getattr(path.lstat(), 'st_file_attributes', 0) & 0x400:
                    return None
                if self.materialize:
                    images[name] = path.read_bytes()
                    actual = hashlib.sha256(images[name]).hexdigest()
                else:
                    actual = fingerprint(path)
                if actual != digest:
                    return None
            if self.materialize:
                for name, raw in images.items():
                    (self.stage/'map-images'/name).write_bytes(raw)
            else:
                self.reused.update(entry['files'])
        except OSError:
            return None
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
        if self.reused:
            (self.stage / REUSED_MAP_IMAGES).write_text(json.dumps(
                dict(version=1, files=self.reused)), encoding='utf-8')
        else:
            (self.stage / REUSED_MAP_IMAGES).unlink(missing_ok=True)
