"""Load the desktop application translation catalog."""
import json
from pathlib import Path


def resources(language):
    path = Path(__file__).resolve().parent / 'locales' / (language + '.json')
    return json.loads(path.read_text(encoding='utf-8'))
