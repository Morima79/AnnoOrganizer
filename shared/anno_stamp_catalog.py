"""Render both stamp catalogues with shared cards, filters and page structure."""
import datetime
import html
import json
import os
import re
from urllib.parse import quote

from shared.anno_gallery import preserve_gallery_home, render_gallery, StampInventory
from shared.anno_gallery_widgets import TEMPLATES, select, template, text
from shared.anno_save_summary import message


def render_stamp_card(entry, flags, search, badges, details):
    data = dict(region=entry['region'], folder=entry['folder'], search=search, **flags)
    attributes = ' '.join(f'data-{key}="{html.escape(str(value), quote=True)}"' for key, value in data.items())
    dimensions = dict(width=entry['width'], height=entry['height'], count=entry['buildings'])
    if 'streets' in entry:
        dimensions['streets'] = entry['streets']
    reserve = entry.get('reserve', 0)
    return template('stamp_card.html', dict(
        ATTRIBUTES=attributes, PNG=quote(entry['png'], safe='/'), THUMB=quote(entry['thumb'], safe='/'),
        NAME=html.escape(entry['name'], quote=True), REGION=html.escape(entry['region']),
        FOLDER=html.escape(entry['folder']) if entry['folder'] else text('filters.rootFolder'),
        OPEN=html.escape(message('stamp.open').format(name=entry['name']), quote=True),
        ALT=html.escape(message('stamp.alt').format(name=entry['name']), quote=True),
        BADGES=badges, DETAILS=details, DIMENSIONS=text('stamp.dimensions1800' if 'streets' in entry else 'stamp.dimensions', **dimensions),
        RESERVE='<p class="reserve">' + text('stamp.reserve', count=reserve) + '</p>' if reserve else '',
        DOWNLOAD=text('stamp.download')))


def cards_117(entries):
    cards=[]
    for e in entries:
        esc=html.escape
        req=e['requirements'];packs=' '.join(p['id'] for p in req['cdlc_packs'])
        cereslabel={'yes':'Ceres-Feldgrössen','no':'Normale Feldgrössen','unknown':'Ceres: prüfen'}[req['ceres']]
        cdlclabel={'yes':'CDLC: '+', '.join(p['name'] for p in req['cdlc_packs']),'no':'Keine CDLC','unknown':'CDLC: prüfen'}[req['cdlc']]
        badges=f'<div class="badges"><span class="badge {req["ceres"]}">{esc(cereslabel)}</span><span class="badge {req["cdlc"]}">{esc(cdlclabel)}</span></div>'
        details=req['ceres_details']+req['cdlc_details']
        info=('<details><summary>Voraussetzungen im Detail</summary><ul>'+''.join('<li>'+esc(d)+'</li>' for d in dict.fromkeys(details))+'</ul></details>') if details else ''
        search=esc((e['name']+' '+e['region']+' '+e['folder']+' '+cereslabel+' '+cdlclabel).casefold(),quote=True)
        cards.append(render_stamp_card(e, dict(ceres=req['ceres'], cdlc=req['cdlc'], packs=packs),
                                       html.unescape(search), badges, info))
    return cards


def cards_1800(entries):
    esc=html.escape;cards=[]
    for e in entries:
        r=e['requirements'];packs=' '.join(p['id'] for p in r['packs'])
        badge='Keine DLC-Objekte erkannt' if r['state']=='no' else 'DLC-Zuordnung prüfen' if r['state']=='unknown' else ', '.join(p['name'] for p in r['packs'])
        details=[]
        if r['skin_unknown']:details.append('Nicht alle gespeicherten Skins sind eindeutig einem Paket zuordenbar.')
        if r['geometry_unknown']:details.append('Grundfläche unbekannt; im Plan als 1×1-Symbol: '+', '.join(map(str,r['geometry_unknown'])))
        tech=r['technology']
        for title,key in [('Rathäuser','townhalls'),('Handelskammern','tradeunions'),('Traktormodule','tractors'),('Silos','silos'),('Strom erforderlich','required'),('Strombonus möglich','optional'),('Kraftwerke','powerplants')]:
            if tech[key]:details.append(title+': '+', '.join(f'{x["name"]} ({x["count"]}×)' for x in tech[key]))
        if tech['unknown_guids']:details.append('Technik unbekannter Objekte prüfen: '+', '.join(map(str,tech['unknown_guids'])))
        tractor_label=f'Traktormodule: {tech["tractor_count"]}' if tech['tractor']=='yes' else 'Traktoren: prüfen' if tech['tractor']=='unknown' else 'Ohne Traktormodule'
        silo_label=f'Silos: {tech["silo_count"]}' if tech['silo']=='yes' else 'Silos: prüfen' if tech['silo']=='unknown' else 'Ohne Silos'
        power_label={'required':'Strom erforderlich','optional':'Strombonus möglich','none':'Keine Stromgebäude erkannt','unknown':'Strom: prüfen'}[tech['electricity']]
        tech_badges='<div class="badges tech-badges">'+''.join('<span class="badge">'+esc(x)+'</span>' for x in [tractor_label,silo_label,power_label])+('<span class="badge">Kraftwerk vorhanden</span>' if tech['powerplant_count'] else '')+'</div>'
        civic_labels=[]
        for key,title in [('townhall','Rathaus'),('tradeunion','Handelskammer')]:
            if tech[key]=='yes':civic_labels.append(f'{title}: {tech[key+"_count"]}')
            elif tech[key]=='unknown':civic_labels.append(title+': prüfen')
        if civic_labels:tech_badges+='<div class="badges civic-badges">'+''.join('<span class="badge">'+esc(x)+'</span>' for x in civic_labels)+'</div>'
        detail=('<details><summary>Hinweise zum Plan</summary><ul>'+''.join('<li>'+esc(d)+'</li>' for d in details)+'</ul></details>') if details else ''
        search=esc((e['name']+' '+e['region']+' '+e['folder']+' '+badge).casefold(),quote=True)
        badges = '<div class="badges"><span class="badge ' + r['state'] + '">' + esc(badge) + '</span>'
        if r['geometry_unknown']:
            badges += '<span class="badge">Grundflächen prüfen</span>'
        badges += '</div>' + tech_badges
        flags = dict(dlc=r['state'], packs=packs, geometry=int(bool(r['geometry_unknown'])),
                     townhall=tech['townhall'], tradeunion=tech['tradeunion'], tractor=tech['tractor'],
                     silo=tech['silo'], electricity=tech['electricity'], powerplant=int(bool(tech['powerplant_count'])))
        cards.append(render_stamp_card(e, flags, html.unescape(search), badges, detail))
    return cards


def render_stamp_page(game, cards, updated_at, pack_options=''):
    """Render current controls around cards, including saved public snapshots."""
    config = json.loads((TEMPLATES / 'stamp_filters.json').read_text(encoding='utf-8'))[game]
    regions = StampInventory(cards).regions
    region_options = ''.join('<option>' + html.escape(name) + '</option>' for name in config['regions']
                             if game == 'anno117' or name in regions)
    primary = ('<label>' + text('filters.searchStamp') + '<input id="search" type="search" placeholder="'
               + html.escape(message('filters.stampPlaceholder' + game[4:]), quote=True)
               + '" data-i18n-placeholder="filters.stampPlaceholder' + game[4:] + '"></label>'
               + select('region', 'filters.region', [('', 'filters.allRegions')], region_options)
               + select('folder', 'filters.folder', [('', 'filters.allFolders')]))
    groups = []
    for index, group in enumerate(config['groups']):
        controls = ''.join(select(item['id'], item['label'], item['options'],
                                 pack_options if item.get('packs') else '') for item in group)
        groups.append('<div class="' + ('controls' if index == 0 else 'tech-controls') + '">'
                      + (primary if index == 0 else '') + controls + '</div>')
    if game == 'anno1800':
        groups.append('<label class="geometry-filter"><input id="geometry" type="checkbox">'
                      + text('filters.geometry') + '</label>')
    note = (text('stamp.lavenderIntro') + ' <strong data-i18n-ignore>Lavendel ohne Ceres</strong> '
            + text('stamp.lavenderNote')) if game == 'anno117' else text('stamp.techNote')
    values = dict(TITLE=html.escape(message('stamp.title').format(game=game[4:])),
                  EYEBROW=text('stamp.eyebrow', game=game[4:]), HEADING=text('stamp.heading'),
                  DESCRIPTION=text('stamp.description' + game[4:]), FILTERS=''.join(groups), NOTE=note,
                  EMPTY=text('stamp.noMatches'), CARDS=cards, UPDATED=text('stamp.updated', date=updated_at))
    return render_gallery(template('stamp_catalog.html', values), game, 'stamp')


def write_gallery(entries, output, game):
    cards = cards_117(entries) if game == 'anno117' else cards_1800(entries)
    pack_key = 'cdlc_packs' if game == 'anno117' else 'packs'
    packs = {p['id']: p for entry in entries for p in entry['requirements'][pack_key]}
    order = sorted(packs, key=lambda key: packs[key]['name']) if game == 'anno117' else sorted(packs)
    options = ''.join('<option value="' + html.escape(key, quote=True) + '">'
                      + html.escape(packs[key]['name']) + '</option>' for key in order)
    page = render_stamp_page(game, ''.join(cards), datetime.datetime.now().strftime('%d.%m.%Y %H:%M'), options)
    target = output / 'stamp-gallery.html'
    temporary = target.with_suffix('.tmp')
    temporary.write_text(preserve_gallery_home(target, page), encoding='utf-8')
    os.replace(temporary, target)


def refresh_stamp_page(page, game):
    """Refresh a public snapshot's controls without changing its exported card data."""
    cards = ''.join(re.findall(r'<article\b[^>]*class="card[^\"]*"[^>]*>.*?</article>', page, re.DOTALL))
    identifier = 'cdlc' if game == 'anno117' else 'dlc'
    menu = re.search(r'<select id="' + identifier + r'"[^>]*>(.*?)</select>', page, re.DOTALL)
    options = ''
    if menu:
        for option in re.findall(r'<option\b[^>]*>.*?</option>', menu[1], re.DOTALL):
            value = re.search(r'value="([^\"]*)"', option)
            if value and html.unescape(value[1]) not in ('', 'no', 'yes', 'unknown', 'cosmetic'):
                options += option
    date = re.search(r'Stand:\s*([^<·]+)', page)
    if date is None:
        raise ValueError('Stamp gallery update timestamp missing')
    refreshed = render_stamp_page(game, cards, date[1].strip(), options)
    navigation = re.search(r'<!-- gallery-navigation:start -->(.*?)<!-- gallery-navigation:end -->', page, re.DOTALL)
    if navigation:
        refreshed = refreshed.replace('<!-- gallery-navigation:start --><!-- gallery-navigation:end -->', navigation[0])
    return refreshed
