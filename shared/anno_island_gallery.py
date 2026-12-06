"""Render the player-facing, linked island and resource inventory."""
import base64
from functools import lru_cache
from html import escape
import json
from pathlib import Path

from shared.anno_save_summary import label, message
from shared.anno_gallery_widgets import text

ROOT = Path(__file__).resolve().parents[1]/'templates'


@lru_cache(maxsize=1)
def icon_catalog():
    return json.loads((ROOT/'resource_icons.json').read_text(encoding='utf-8'))


def icon_css(game):
    rules = []
    selectors = {}
    for key, definition in icon_catalog().get(game, {}).items():
        safe = key.replace('.', '-')
        selectors.setdefault(definition['icon'], []).append(f'.ri-{game}-{safe}')
    for filename, classes in selectors.items():
        encoded = base64.b64encode((ROOT/'resource_icons'/filename).read_bytes()).decode('ascii')
        rules.append(','.join(classes)+'{background-image:url(data:image/png;base64,'+encoded+')}')
    seed = base64.b64encode((ROOT/'resource_icons/anno1404-seeds.png').read_bytes()).decode('ascii')
    rules.append('.island-resource-icon.is-seeded::after{background-image:url(data:image/png;base64,'+seed+')}')
    return '\n'.join(rules)


def resource_markup(resource, game):
    key = resource.get('guid') or resource.get('key', '')
    definition = icon_catalog().get(game, {}).get(key)
    if not definition:
        return ''
    binding = key if key.startswith('islands.') else 'islands.item.'+game+'.'+key
    name = label(binding)
    if resource.get('seeded'):
        name += ' <span class="seed-label">(' + label('islands.seeded') + ')</span>'
    return ('<span class="named-resource" data-i18n-title="'+binding+'" title="'+escape(message(binding), quote=True)
            +'" data-resource="'+escape(key)+'" data-kind="'+definition['kind']+'">'
            '<span aria-hidden="true" class="island-resource-icon ri-'+game+'-'+key.replace('.', '-')
            + (' is-seeded' if resource.get('seeded') else '')+'"></span><span class="resource-name">'+name+'</span></span>')


def render_counts(inventory):
    if not inventory:
        return ''
    total = inventory.get('counts', {}).get('buildable',
            sum(row['state'] == 'buildable' for row in inventory['islands']))
    return (text('islands.count.buildable', count=total)
            + (' · '+text('islands.count.free', count=inventory['free']) if inventory.get('free') is not None else ''))


def render_inventory(inventory, game):
    if not inventory:
        return ''
    rows = [r for r in inventory['islands'] if r['state'] == 'buildable']
    if not rows:
        return ''
    entries = []
    summary = {}
    for number, row in enumerate(rows, 1):
        groups = {'fertility': [], 'resource': []}
        seen = set()
        resources = row['resources']
        if game == 'anno1404':
            # Keep native fertility order; free and planted seed slots follow it.
            resources = sorted(resources, key=lambda resource: bool(
                resource.get('seeded') or resource.get('key') == 'islands.fertility.Wildcard'))
        for resource in resources:
            markup = resource_markup(resource, game)
            if markup:
                key = resource.get('guid') or resource.get('key')
                definition = icon_catalog()[game][key]
                kind = definition['kind']
                identity = (definition.get('name', key), bool(resource.get('seeded')))
                if identity in seen:
                    continue
                seen.add(identity)
                groups[kind].append(markup)
                summary[identity] = (kind, markup)
        names = []
        settlements = row.get('settlements', [])
        if game == 'anno1404':
            settlements = sorted(settlements, key=lambda settlement: not settlement.get('is_display_name', False))
        for settlement in settlements:
            fields = ('name', 'owner') if game != 'anno1404' or settlement.get('is_display_name') else ('owner',)
            identity = ' · '.join(escape(settlement[k]) for k in fields if settlement.get(k))
            if identity:
                inline = game == 'anno1404' and not names
                names.append('<span class="island-settlement'+(' island-title-identity' if inline else '')
                             +'" data-i18n-ignore>'+(' · ' if inline else '')+identity+'</span>')
        title = text('islands.number', number=number)
        details = ''.join('<div class="island-resource-group"><span class="island-category">'
                          + label('islands.'+kind+'Heading')+'</span><div class="island-resource-items">'
                          + ''.join(groups[kind])+'</div></div>' for kind in groups if groups[kind])
        if not details and not row.get('resources_open'):
            details = '<span class="island-empty-resources">'+label('islands.noResources')+'</span>'
        divider = '<span class="resource-divider"></span>' if all(groups.values()) else ''
        polygon = escape(json.dumps(row.get('map_polygon', []), separators=(',', ':')), quote=True)
        own = any(settlement.get('is_own') for settlement in settlements)
        entries.append('<div class="island-box" data-island-entry="'+str(number)+'" data-own="'
                       + str(own).lower()+'" data-polygon="'+polygon+'">'
                       '<div class="island-box-top"><button type="button" class="island-select" aria-pressed="false">'
                       '<span class="island-number">'+str(number)+'</span><span class="island-heading">'+title
                       + ''.join(names)+'</span><span class="island-compact">'+''.join(groups['fertility'])
                       + divider+''.join(groups['resource'])+'</span></button>'
                       '<button type="button" class="island-collapse" aria-expanded="true" data-i18n-aria-label="islands.collapse" '
                       'aria-label="Insel einklappen">⌃</button></div><div class="island-resource-body">'+details+'</div></div>')
    overview = ''.join('<div class="island-resource-group"><span class="island-category">'
                       + label('islands.'+kind+'Heading')+'</span><div class="island-resource-items">'
                       + ''.join(markup for category, markup in summary.values() if category == kind)+'</div></div>'
                       for kind in ('fertility', 'resource') if any(v[0] == kind for v in summary.values()))
    region_summary = ('<div class="island-region-summary"><h4>'+label('islands.regionSummary')
                      +'</h4>'+overview+'</div>') if game != 'anno1404' else ''
    return ('<section class="island-inventory" data-island-inventory data-image-size="'
            + escape(json.dumps(inventory.get('image_size', [])), quote=True)+'"><div class="island-inventory-heading">'
            '<h3>'+label('islands.details')+'</h3><span>'+render_counts(inventory)
            + '</span></div><div class="island-boxes">'+''.join(entries)+'</div>'+region_summary+'</section>')
