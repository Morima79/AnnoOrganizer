"""Cache derived game tables without retaining original archive contents."""
import hashlib
import json
import os
from pathlib import Path
import tempfile

from shared.anno_settings import user_cache_directory


def source_signatures(paths):
    """Follow the same file identity and change evidence as saved-data caches."""
    result = []
    for path in paths:
        path = Path(path).resolve()
        stat = path.stat()
        result.append([os.path.normcase(str(path)), stat.st_size, stat.st_mtime_ns,
                       stat.st_ino, stat.st_ctime_ns])
    return result


def table_digest(table):
    return hashlib.sha256(json.dumps(table, sort_keys=True, ensure_ascii=False).encode('utf-8')).hexdigest()


def cached_asset_table(game, name, sources, build, *, version=1):
    """Validate source fingerprints and cached JSON; unavailable caches are optional."""
    sources = tuple(sources)
    temporary = None
    try:
        signatures = source_signatures(sources)
        root = (user_cache_directory(game) / 'game-assets').resolve()
        cloud_roots = [Path(os.environ[key]).resolve() for key in
                       ('OneDrive', 'OneDriveConsumer', 'OneDriveCommercial') if os.environ.get(key)]
        if (any(root.is_relative_to(folder) for folder in cloud_roots)
                or any(part.casefold().startswith('onedrive') for part in root.parts)):
            return build()
        identity = table_digest([name, [signature[0] for signature in signatures]])
        target = root / (identity + '.json')
    except (OSError, ValueError):
        return build()
    try:
        cached = json.loads(target.read_text(encoding='utf-8'))
        if (cached['version'] == version and cached['sources'] == signatures
                and isinstance(cached['table'], dict) and cached['digest'] == table_digest(cached['table'])):
            return cached['table']
    except (OSError, ValueError, KeyError, TypeError):
        pass
    table = build()
    try:
        # Do not persist a table built while the game archives were changing.
        if source_signatures(sources) != signatures:
            return table
        root.mkdir(parents=True, exist_ok=True)
        payload = dict(version=version, sources=signatures, table=table, digest=table_digest(table))
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=root,
                                         prefix='.asset-table-', suffix='.tmp', delete=False) as stream:
            temporary = Path(stream.name)
            json.dump(payload, stream, ensure_ascii=False)
        os.replace(temporary, target)
    except (OSError, TypeError, ValueError):
        pass
    finally:
        if temporary is not None:
            try:
                temporary.unlink(missing_ok=True)
            except OSError:
                pass
    return table
