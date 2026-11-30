"""Small HTML building blocks shared by map and stamp catalogues."""
from html import escape
import json
from pathlib import Path
import re

from shared.anno_save_summary import message

TEMPLATES = Path(__file__).resolve().parents[1] / 'templates'


def text(key, **params):
    attributes = escape(json.dumps(params, ensure_ascii=False), quote=True)
    return (f'<span data-i18n="{key}" data-i18n-params="{attributes}">'
            + escape(message(key).format(**params)) + '</span>')


def template(name, values):
    """Substitute once so user data containing markers remains literal."""
    source = (TEMPLATES / name).read_text(encoding='utf-8')
    return re.sub(r'@@([A-Z_]+)@@', lambda match: values[match[1]], source)


def select(identifier, label, options, extra=''):
    heading = text(label) if '.' in label else escape(label)
    items = ''.join('<option value="' + escape(value, quote=True) + '" data-i18n="' + key + '">' + escape(message(key)) + '</option>'
                    for value, key in options)
    return f'<label>{heading}<select id="{identifier}">' + items + extra + '</select></label>'
