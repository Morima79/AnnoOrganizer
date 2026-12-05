"""Render the map catalogues, cards and rankings for all three games."""
from collections import Counter
from html import escape
import json
from pathlib import PureWindowsPath
import re

from shared.anno_gallery import render_gallery
from shared.anno_gallery_widgets import template, text
import shared.anno_game_settings as game_labels
from shared.anno_profile_playtime import render_ranking
from shared.anno_save_summary import label, message, render_statistics, totals_html


def render_island_inventory(inventory):
    """Keep map-wide buildability separate from currently settled statistics."""
    if not inventory:
        return '<p class="island-counts">' + label('islands.unavailable') + '</p>'
    counts = inventory['counts']
    summary = ' · '.join(text('islands.count.' + state, count=counts[state])
                         for state in ('buildable', 'nonbuildable', 'open'))
    rows = []
    for number, island in enumerate(inventory['islands'], 1):
        name = ('<span data-i18n-ignore>' + escape(island['name']) + '</span>' if island.get('name')
                else text('islands.number', number=number))
        if island.get('area') is not None:
            name += ' · ' + text('islands.area', area=island['area'])
        name += '<small data-i18n-ignore>' + escape(', '.join(map(str,island.get('position',[])))) + '</small>'
        state = label('islands.state.' + island['state'])
        if island.get('condition'):
            state += '<small>' + label('islands.' + island['condition']) + '</small>'
        resources = []
        for resource in island['resources']:
            resources.append(label(resource['key']) if resource.get('key') else
                             '<span data-i18n-ignore>' + escape(resource['name']) + '</span>')
        if island.get('rivers'):
            resources.append(text('islands.rivers',count=island['rivers']))
        if island.get('resources_open'):
            resources.append(label('islands.resourcesOpen'))
        rows.append('<li class="island-' + island['state'] + '"><div class="island-entry-heading"><strong>'
                    + name + '</strong><span class="island-status">' + state + '</span></div><p>'
                    + (', '.join(resources) or label('islands.none')) + '</p></li>')
    return ('<section class="island-inventory"><p class="island-counts">' + summary
            + '</p><details><summary>' + label('islands.details') + '</summary><p>'
            + label('islands.scope') + '</p><ul class="island-list">' + ''.join(rows)
            + '</ul></details></section>')


def describe_options(options):
    """Keep labels and known menu values separately localisable by the binder."""
    return ' · '.join('<span>' + escape(name) + '</span>: <span>' + escape(value) + '</span>'
                      for name, value in options)


def save_title(source):
    """Show the preview's source filename without translating personal names."""
    name = PureWindowsPath(source).name if source else ''
    return ' · <span class="map-save-name" data-i18n-ignore>' + escape(name) + '</span>' if name else ''


def render_card(seed, variant, mode, profiles, profile_text, sort, statistics,
                save_count, save_details, maps, settings, description='', source=''):
    """Exporters supply domain-specific detail markup; card layout is shared."""
    data = dict(seed=seed, variant=variant, mode=mode, profiles=json.dumps(profiles, ensure_ascii=False))
    for key, value in sort.items():
        data[re.sub(r'[A-Z]', lambda match: '-' + match[0].lower(), key)] = value
    attrs = ' '.join(f'data-{key}="{escape(str(value), quote=True)}"' for key, value in data.items())
    fallback = '' if statistics else '<p class="profiles" data-i18n-ignore>' + escape(profile_text).replace('\n', '<br>') + '</p>'
    return (f'<article {attrs}><h2>' + text('map.seedVariant', seed=seed, variant=f'{variant:03d}')
            + save_title(source) + '</h2><p>' + escape(mode) + '</p>'
            + ('<p class="variant-description">' + description + '</p>' if description else '')
            + totals_html(statistics, save_count) + fallback + render_statistics(statistics)
            + '<details class="map-source"><summary>' + label('history.mapSource') + '</summary>'
            + save_details + '</details><div class="maps">' + maps + '</div><details><summary>'
            + label('stats.settings') + '</summary>' + settings + '</details>'
            + '</article>')


def render_catalog_page(game, cards, seeds, save_count, updated_at, total_playtime, ranking, extra=''):
    counts = Counter(seeds)
    chips = ''.join(f'<button type="button" data-filter="{escape(str(seed), quote=True)}" '
                    f'title="{escape(message("map.seedTooltip").format(count=count), quote=True)}" '
                    f'data-i18n-title="map.seedTooltip" data-i18n-title-params="{{&quot;count&quot;:{count}}}">'
                    + escape(str(seed)) + '</button>' for seed, count in sorted(counts.items()))
    number = game.removeprefix('anno')
    scope = 'Pax Romana' if game == 'anno117' else label('map.scope1800')
    values = dict(TITLE=text('map.title', game=number), SCOPE=scope,
                  UPDATED=escape(updated_at.strftime('%d.%m.%Y %H:%M')),
                  UPDATED_ISO=escape(updated_at.isoformat(timespec='minutes'), quote=True),
                  TOTAL=text('map.total', time=total_playtime),
                  SUMMARY=text('map.summary', seeds=len(counts), variants=len(cards), saves=save_count),
                  GEOMETRY=label('map.geometry' + number), TIME_NOTE=label('map.time' + number),
                  RANKING=ranking, SEED_SUMMARY=text('map.showSeeds', count=len(counts)), SEEDS=chips,
                  CARDS=''.join(cards), EXTRA=extra)
    page = template('map_catalog.html', values)
    # A title is plain text; the heading keeps its explicit localisation binding.
    page = page.replace('<title>' + values['TITLE'] + '</title>',
                        '<title>' + escape(message('map.title').format(game=number)) + '</title>')
    return render_gallery(page, game, 'map')


def render_grid_page(payload, duration_label):
    def esc(value):
        return escape(str(value), quote=True)

    ranking = render_ranking(payload['ranking'], duration_label, grid=True)
    editions = ''.join(f'<option>{esc(name)}</option>' for name in sorted(payload['editions']))
    cards = []
    for row in payload['rows']:
        v = row['values']
        anchor = f'Seed {v[0]}' if v[0] is not None else v[2]
        mode_label = esc(v[2])
        if row.get('scenario_name'):
            title = (game_labels.value('anno1404', 'ScenarioName', [row['scenario_key']], html=True)
                     if row.get('scenario_key') else '<span data-i18n-ignore>' + esc(row['scenario_name']) + '</span>')
            mode_label = game_labels.binding('mode.scenario') + ' · ' + title
        heading = esc(anchor) if v[0] is not None else mode_label
        heading += save_title(row.get('source', ''))
        settings = game_labels.applicable_1404_settings(
            row.get('display_settings', row['raw_settings']), row.get('mode'))
        settings_rows = [(k, game_labels.row('anno1404', k, [value] if value else []))
                         for k, value in settings.items()]
        settings_rows += [('Participants', '<div class="setup-wide"><dt>' + label('setting.aiParticipants')
                          + '</dt><dd data-i18n-ignore>' + esc(v[7]) + '</dd></div>'),
                         ('MapDimensions', '<div><dt>' + label('setting.mapDimensions')
                          + '</dt><dd>' + esc(v[17]) + '</dd></div>')]
        if v[18] is not None and not row.get('island_inventory'):
            settings_rows.append(('IslandCount', '<div><dt>' + label('setting.islandCount')
                                  + '</dt><dd>' + esc(v[18]) + '</dd></div>'))
        details = game_labels.grouped_rows('anno1404', settings_rows)
        variants = ''.join(f' data-{key}="{esc(name)}"' for key,name in row.get('map_variants', {}).items())
        cards.append(f'''<article data-editions="{esc(json.dumps(row['editions']))}"
          data-profiles="{esc(json.dumps(row['profiles']))}" data-seed="{v[0] if v[0] is not None else 99999999}"
          data-timestamp="{row['timestamp']}" data-oldest="{row['oldest']}" data-time="{row['totals']['play_ms'] or 0}">
          <a href="{row['image']}"{variants}><img loading="lazy" src="{row['image']}" alt="Inselkarte – {esc(anchor)}"></a>
          <div class="body"><h2>{heading}</h2><p>{mode_label} · {esc(v[3])}</p>
          {totals_html(row.get('statistics', []), v[5])}
          {render_island_inventory(row.get('island_inventory'))}
          {'' if row.get('statistics') else '<p class="profiles">'+esc(v[6])+'</p>'}{render_statistics(row.get('statistics', []))}
          <details class="map-settings"><summary>{label('stats.settings')}</summary>
          {details}</details>
          </div>
          </article>''')
    data = {'UPDATED': esc(payload['updated']), 'TOTAL': esc(payload['total']), 'NOTE': esc(payload['note']),
            'RANKING': ranking, 'CARDS': ''.join(cards), 'EDITIONS': editions,
            'SOURCES': ''.join(f'<li>{esc(path)}</li>' for path in payload['sources'])}
    page = template('map_grid.html', data)
    return render_gallery(page, 'anno1404', 'map')
