"""Read optional report caches that can be rebuilt from their source data."""
import json
import sys


def read_report_cache(path, expected_type, *, refresh=False):
    if not refresh:
        try:
            data = json.loads(path.read_text(encoding='utf-8'))
            if not isinstance(data, expected_type):
                raise ValueError('Unerwartete JSON-Struktur.')
            return data
        except FileNotFoundError:
            pass
        except (OSError, ValueError) as error:
            print(f'Zwischendaten {path.name} werden neu erstellt: {error}', file=sys.stderr)
    return expected_type()


def report_cache_entries(cache, path):
    entries = cache.get('files', {})
    if isinstance(entries, dict):
        return entries
    print(f'Ungültige Dateieinträge in {path.name} werden neu erstellt.', file=sys.stderr)
    return {}
