'Update Excel reports, HTML galleries and maps from local Anno 1800 saves.'
import argparse
import hashlib
import json
import os
import subprocess
import sys
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path, PureWindowsPath
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from shared.anno_file_formats import members, fields, val, rda_index, read_asset
from shared.anno_settings import settings_for, protect_output, output_cache_directory
from shared.anno_execution import checkpoint, report_progress
from shared.anno_output_lock import reserve_paths
from shared.anno_output_transaction import temporary_directory, cached_report_file, publish_map_report, MapImageNames
import shared.anno_game_settings as game_labels
from shared.anno_map_catalog import render_card, render_catalog_page
from shared.anno_map_markers import special_island_data, draw_markers, draw_owned_flag, landscape_sheet, draw_map_title
from shared.anno_map_variants import campaign_variants, latest_known_values, map_variant_identity, setup_values
from shared.anno_save_summary import collect_statistics, variant_totals
from shared.anno_save_statistics import FileDBStatistics
from shared.anno_save_sources import account_and_archive_saves
from shared.anno_report_cache import read_report_cache
from functools import lru_cache
CONFIG = None

from shared.anno_profile_playtime import profile_name, profile_playtime, ranking_html
from zoneinfo import ZoneInfo
import struct as st

ACCOUNT = None
HERE = Path(__file__).resolve().parent
ARCHIVE = None


def save_path(row):
    root = ACCOUNT if row['source'] == 'Spielkonto' else ARCHIVE
    return root / row['path']


def cached_save_identity(row):
    if (not isinstance(row, dict) or row.get('source') not in ('Spielkonto', 'Archiv')
            or not isinstance(row.get('path'), str) or not isinstance(row.get('signature'), list)
            or len(row['signature']) != 4 or not all(type(value) is int for value in row['signature'])):
        return False
    path = PureWindowsPath(row['path'])
    return bool(path.parts) and not path.anchor and '..' not in path.parts


def valid_scan_row(row):
    if (not cached_save_identity(row) or not isinstance(row.get('setup'), list)
            or not all(type(row.get(key)) is int for key in ('stamp', 'play_ms', 'campaign_id'))
            or not isinstance(row.get('time'), (int, float))):
        return False
    builds = row.get('history_builds', [])
    if not isinstance(builds, list) or not all(type(build) is int for build in builds):
        return False
    setup = row['setup']
    if not all(isinstance(pair, list) and len(pair) == 2 and isinstance(pair[0], list)
               and all(isinstance(part, str) for part in pair[0]) for pair in setup):
        return False
    return any(key == ['GameSeed'] and type(value) is int for key, value in setup)


def cached_scan_for_render(path, archive):
    rows = read_report_cache(path, list)
    if archive is None:
        rows = [row for row in rows if not isinstance(row, dict) or row.get('source') != 'Archiv']
    if not rows or not all(valid_scan_row(row) for row in rows):
        raise ValueError('Zwischendaten fehlen oder sind veraltet. Ohne --render-only starten.')
    return rows


def valid_cached_preview(record):
    return (cached_save_identity(record) and isinstance(record.get('maps'), list)
            and all(isinstance(region, dict) and isinstance(region.get('size'), list)
                    and all(type(size) is int for size in region['size'])
                    and isinstance(region.get('islands'), list)
                    and all(isinstance(island, dict) for island in region['islands'])
                    and isinstance(region.get('island_inventory', {}), dict)
                    for region in record['maps']))


def valid_map_cache_record(record):
    if (not isinstance(record, dict) or record.get('format') not in (3, 4, 5)
            or not isinstance(record.get('variant_geometry', {}), dict)):
        return False
    geometry = record.get('geometry_files', [])
    if not isinstance(geometry, list) or not all(
            cached_save_identity(item) and isinstance(item.get('geometry'), dict) for item in geometry):
        return False
    for key in ('sources', 'campaign_sources'):
        previews = record.get(key, [])
        if not isinstance(previews, list) or not all(valid_cached_preview(item) for item in previews):
            return False
    return record['format'] == 4 or valid_cached_preview(record)


def read_map_cache(path, *, refresh=False):
    if refresh:
        return []
    records = []
    invalid = 0
    try:
        with path.open(encoding='utf-8') as stream:
            for line in stream:
                try:
                    record = json.loads(line)
                except ValueError:
                    invalid += 1
                    continue
                if valid_map_cache_record(record):
                    records.append(record)
                else:
                    invalid += 1
    except FileNotFoundError:
        return []
    except (OSError, ValueError) as error:
        print(f'Zwischendaten {path.name} werden neu erstellt: {error}', file=sys.stderr)
        return []
    if invalid:
        print(f'{invalid} ungültige Karten-Zwischendaten in {path.name} werden neu erstellt.', file=sys.stderr)
    return records


def saved_builds(header):
    """Keep historical build evidence without claiming it is the original build."""
    return sorted({value for key, raw in fields(header, prefix=('CorporationProfile', 'SavegameHistory'))
                   if key[-1] == 'Changelist' and type(value := val(raw)) is int and value > 0})


def scan(cache_path, refresh=False):
    previous = {}
    entries = read_report_cache(cache_path, list, refresh=refresh)
    for row in entries:
        if valid_scan_row(row):
            previous[row['source'], row['path']] = row
    if len(previous) != len(entries):
        print(f'Ungültige Scan-Zwischendaten in {cache_path.name} werden neu gelesen.', file=sys.stderr)
    candidates = sorted(account_and_archive_saves(ACCOUNT, ARCHIVE, '.a7s'))

    def one(item):
        root, source, path = item
        relative = str(path.relative_to(root))
        try:
            stat = path.stat()
            signature = [stat.st_size, stat.st_mtime_ns, stat.st_ino, stat.st_ctime_ns]
            cached = previous.get((source, relative))
            if cached and cached['signature'] == signature:
                if 'history_builds' in cached:
                    return cached
                header = dict(members(path, {'header.a7s'}))['header.a7s']
                after = path.stat()
                if [after.st_size, after.st_mtime_ns, after.st_ino, after.st_ctime_ns] != signature:
                    raise ValueError('Datei wurde während der Auswertung geändert')
                return dict(cached, history_builds=saved_builds(header))
            parts = dict(members(path, {'gamesetup.a7s', 'header.a7s', 'meta.a7s'}))
            pairs = [(key[1:],val(value)) for key,value in fields(parts['gamesetup.a7s'])
                     if key[0]=='GameSetupManager' and len(key)>1 and key[1] not in
                     ('Peers','SavegameFolderW','SessionName','ActiveHappyDayEvents','SavegameFolder')]
            if not any(k == ('GameSeed',) and isinstance(value, int) for k, value in pairs):
                raise ValueError('Kein Kartenseed gespeichert')
            stamp = next(val(v) for k,v in fields(parts['meta.a7s']) if k == ('LastModTime',))
            profile = {k[-1]:val(v) for k,v in fields(parts['header.a7s'])
                       if k in (('CorporationProfile','ID'), ('CorporationProfile','CorporationTime'))}
            play_ms = profile['CorporationTime']
            campaign_id = profile['ID']
            if not isinstance(campaign_id, int) or campaign_id <= 0:
                raise ValueError('Partie-ID fehlt oder ist ungültig')
            if not isinstance(stamp, int) or not isinstance(play_ms, int) or stamp <= 0 or play_ms < 0:
                raise ValueError('Ungültige Save-Zeitangaben')
            after = path.stat()
            if [after.st_size, after.st_mtime_ns, after.st_ino, after.st_ctime_ns] != signature:
                raise ValueError('Datei wurde während der Auswertung geändert')
            return {'source':source, 'path':relative, 'time':stat.st_mtime,
                    'signature':signature, 'setup':pairs, 'stamp':stamp, 'play_ms':play_ms,
                    'campaign_id':campaign_id, 'history_builds':saved_builds(parts['header.a7s'])}
        except Exception as e:
            return {'source':source, 'path':relative, 'error':str(e) or type(e).__name__}

    print(f'Spielstände prüfen: {len(candidates):,}', flush=True)
    report_progress('scan', 0, len(candidates))
    with ThreadPoolExecutor(max_workers=6) as pool:
        rows = []
        for index, row in enumerate(pool.map(one, candidates), 1):
            checkpoint()
            rows.append(row)
            report_progress('scan', index, len(candidates))
    failures = [row for row in rows if 'error' in row]
    if failures:
        for row in failures[:10]:
            print(f"{row['source']}: {row['path']}  ({row['error']})", file=sys.stderr)
        raise ValueError(f'{len(failures)} Spielstände konnten nicht vollständig gelesen werden.')
    if not rows:
        raise ValueError('Keine Spielstände gefunden.')
    return rows


GAME = None


@lru_cache(maxsize=1)
def index_game():
    entries={}
    for path in sorted(GAME.glob('data*.rda'),key=lambda p:int(p.stem[4:])):
        for n,record in rda_index(path):
            if any(x in n for x in ('moderate_l_12','assets.xml','mapgenerator')) or n.endswith(('.a7minfo','.a7tinfo','/texts_german.xml','/datasets.xml')) or ('/islands/' in n and n.endswith('.png')):
                entries[n]=record
    return entries


@lru_cache(maxsize=1)
def map_marker_data():
    """Reuse installed profile roles, palette IDs and service-building metadata."""
    from shared.anno_asset_tables import cached_asset_table
    archives = sorted(GAME.glob('data*.rda')) if GAME is not None else []
    if archives:
        return cached_asset_table('anno1800', 'map-markers-de', archives, read_map_marker_data)
    return read_map_marker_data()


def read_map_marker_data():
    """Derive marker tables from the installed archives when fingerprints change."""
    idx = index_game()
    asset = idx.get('data/config/export/main/asset/assets.xml')
    texts = idx.get('data/config/gui/texts_german.xml')
    datasets = idx.get('data/config/export/main/asset/datasets.xml')
    return special_island_data(read_asset(asset), read_asset(texts) if texts else None,
                              read_asset(datasets) if datasets else None) if asset else {}


WORLD_KEYS = {'GameSeed','SetupMapType','SetupStartSession','SetupStartSessionIslandSize',
              'SetupStartSessionIslandDifficulty','SetupFertility','SetupRawMaterial',
              'EnableCampaign','EnableScenario','CreativeMode','Maps','ThirdParties',
              'SecondParties','ActiveDLCs','ActiveMods','ActiveLocalMods','SetupStartWithKontor'}

def save_folder(row):
    """Keep source roots and full current relative folders distinct on Windows."""
    return row['source'], str(PureWindowsPath(row['path']).parent).casefold()


def campaign_key(seed, row):
    """Statistics and histories use the same folder boundary as map variants."""
    return json.dumps([seed, *save_folder(row), row['campaign_id'], row.get('geometry_group', '')], ensure_ascii=False)


def bucket(rows, geometries=None):
    entries = []
    for row in rows:
        if 'setup' not in row:
            continue
        seed = next(value for path, value in row['setup'] if path == ['GameSeed'] or path == ('GameSeed',))
        entries.append(dict(seed=seed, campaign=row['campaign_id'], scope=save_folder(row), order=save_order(row),
                            setup=row['setup'], item=row))
        if geometries is not None:
            entries[-1]['geometry'] = geometries[row['source'], row['path']]['geometry']
    groups = []
    for _, saves in campaign_variants('anno1800', entries):
        known = latest_known_values(row['setup'] for row in sorted(saves, key=save_order, reverse=True))
        setup = tuple(((key,), value) for key, values in known.items() if key in WORLD_KEYS for value in values)
        groups.append((setup, saves))
    return groups


def geometry_signature(regions):
    """Hash saved terrain only; ownership, buildings and source names are not geometry."""
    result = {}
    for region in regions:
        if not valid_region(region):
            continue
        islands = sorted((str(PureWindowsPath(e['file'])).replace('\\', '/').casefold(),
                          tuple(e['pos']), e.get('rotation', 0) % 4)
                         for e in region['islands'] if e.get('file') and 'pos' in e)
        payload = json.dumps([region['size'], islands], separators=(',', ':'), ensure_ascii=False)
        result[str(region['guid'])] = hashlib.sha256(payload.encode('utf-8')).hexdigest()
    return result


def merge_campaign_partials(groups, files):
    """Resolve compatible partial histories; metadata never overrides a conflict.

    Existing geometry groups remain atomic, so a DLC toggle without a saved new
    layout cannot split them. Only one campaign inside one folder may supply
    historical build evidence to its partial saves.
    """
    builds = defaultdict(set)
    for _, saves in groups:
        for row in saves:
            builds[save_folder(row), row['campaign_id']].update(row.get('history_builds', []))
    candidates = defaultdict(list)
    for index, (_, saves) in enumerate(groups):
        campaigns = {row['campaign_id'] for row in saves}
        dlc_states = {24963 in setup_values(row['setup']).get('ActiveDLCs', ()) for row in saves}
        if len(campaigns) != 1 or len(dlc_states) != 1:
            continue
        evidence = builds[save_folder(saves[0]), saves[0]['campaign_id']]
        if not evidence or any(not files[row['source'], row['path']]['geometry'] for row in saves):
            continue
        known = latest_known_values(row['setup'] for row in sorted(saves, key=save_order, reverse=True))
        identity = map_variant_identity('anno1800', known['GameSeed'][0], known, saves[0]['campaign_id'])
        key = identity, save_folder(saves[0]), saves[0]['campaign_id'], min(evidence), next(iter(dlc_states))
        candidates[key].append(index)
    replacements, removed = {}, set()
    for indices in candidates.values():
        if len(indices) < 2:
            continue
        layouts, combined, conflict = [], {}, False
        for index in indices:
            layout = {}
            for row in groups[index][1]:
                for region, fingerprint in files[row['source'], row['path']]['geometry'].items():
                    if region in combined and combined[region] != fingerprint:
                        conflict = True
                    combined[region] = layout[region] = fingerprint
            layouts.append(layout)
        if conflict:
            continue
        # Every component must overlap the connected set; disjoint maps prove nothing.
        connected, pending = set(layouts[0]), list(layouts[1:])
        while pending:
            matches = [layout for layout in pending if connected.intersection(layout)]
            if not matches:
                break
            for layout in matches:
                connected.update(layout)
                pending.remove(layout)
        if pending:
            continue
        saves = [row for index in indices for row in groups[index][1]]
        known = latest_known_values(row['setup'] for row in sorted(saves, key=save_order, reverse=True))
        setup = tuple(((key,), value) for key, values in known.items() if key in WORLD_KEYS for value in values)
        replacements[indices[0]] = setup, saves
        removed.update(indices[1:])
    return [replacements.get(index, group) for index, group in enumerate(groups) if index not in removed]


PARTITION_VERSION = 1  # Bump when grouping rules or parsed grouping inputs change.


def partition_context():
    """Bind verified partitions to the rules and resolved source directories."""
    return [PARTITION_VERSION, *[os.path.normcase(str(root.resolve())) if root is not None else None
                                 for root in (ACCOUNT, ARCHIVE)]]


def partition_seal(rows):
    """Bind membership and history evidence to fingerprint-validated scan metadata."""
    payload = sorted((row['source'], row['path'], row['signature'], row['campaign_id'],
                      row.get('history_builds'), row['stamp'], row['time']) for row in rows)
    return hashlib.sha256(json.dumps(payload, ensure_ascii=False,
                                     separators=(',', ':')).encode('utf-8')).hexdigest()


def verified_partitions(rows, previous):
    """Restore complete unchanged folders; invalidate a whole folder on any change."""
    folders, cached = defaultdict(list), defaultdict(list)
    for row in rows:
        folders[save_folder(row)].append(row)
    for index, record in enumerate(previous):
        if record.get('geometry_files'):
            cached[save_folder(record['geometry_files'][0])].append((index, record))
    seals = {folder: partition_seal(saves) for folder, saves in folders.items()}
    context = partition_context()
    restored, fallback = [], []
    for folder, saves in folders.items():
        lookup = {(row['source'], row['path']): row for row in saves}
        seen, candidates = set(), []
        try:
            for index, record in cached[folder]:
                proof = record['partition']
                if (proof['context'] != context or proof['seal'] != seals[folder]
                        or record.get('format') != 5 or not record.get('variant_geometry')):
                    raise ValueError('Stale partition')
                members = []
                for file in record['geometry_files']:
                    key = file['source'], file['path']
                    row = lookup[key]
                    if (key in seen or file.get('error') or file.get('geometry_version') != 1
                            or file['signature'] != row['signature']):
                        raise ValueError('Incomplete partition')
                    seen.add(key)
                    members.append(row)
                setup = tuple((tuple(path), value) for path, value in proof['setup'])
                candidates.append((index, (setup, members), record))
            if seen != set(lookup):
                raise ValueError('Changed folder membership')
        except (KeyError, TypeError, ValueError):
            fallback.extend(saves)
        else:
            restored.extend(candidates)
    return restored, fallback, seals, context


def geometry_variants(rows, previous):
    """Reuse verified folders, compare changed folders, then select current previews."""
    for row in rows:
        row.pop('geometry_group', None)
    restored, fallback, seals, context = verified_partitions(rows, previous)
    files = collect_geometries(fallback, previous) if fallback else {}
    recomputed = merge_campaign_partials(bucket(fallback, files), files) if fallback else []
    # Keep existing catalogue IDs stable when possible; new groups follow old ones.
    old_order = {(file['source'], file['path']): index for index, record in enumerate(previous)
                 for file in record.get('geometry_files', [])}
    combined = [*restored, *[(min((old_order.get((r['source'], r['path']), len(previous)) for r in saves)),
                             (setup, saves), None) for setup, saves in recomputed]]
    combined.sort(key=lambda item: item[0])
    groups = [group for _, group, _ in combined]
    print(f"Varianten wiederverwendet: {len(restored)}; Saves erneut gruppieren: {len(fallback)}", flush=True)
    maps = collect_maps(groups, previous)
    failed_folders = {save_folder(row) for row in fallback if files[row['source'], row['path']].get('error')}
    for (_, (setup, saves), cached), record in zip(combined, maps):
        if cached is not None:
            record['variant_geometry'] = cached['variant_geometry']
            record['geometry_files'] = cached['geometry_files']
        else:
            geometry = {}
            for row in saves:
                for region, fingerprint in files[row['source'], row['path']]['geometry'].items():
                    if region in geometry and geometry[region] != fingerprint:
                        raise ValueError('Widersprüchliche Kartengeometrie in einer Variante')
                    geometry[region] = fingerprint
            record['variant_geometry'] = geometry or {'unknown': str(saves[0]['campaign_id'])}
            record['geometry_files'] = [files[row['source'], row['path']] for row in saves]
        identity = hashlib.sha256(json.dumps(record['variant_geometry'], sort_keys=True).encode()).hexdigest()
        for row in saves:
            row['geometry_group'] = identity
        folder = save_folder(saves[0])
        if folder not in failed_folders:
            record['partition'] = dict(context=context, seal=seals[folder],
                                       setup=[[list(path), value] for path, value in setup])
    return groups, maps


def collect_geometries(rows, previous):
    """Read immutable map-template data in parallel and cache it by file fingerprint."""
    cached = {(r['source'], r['path'], tuple(r['signature'])): r
              for record in previous for r in record.get('geometry_files', [])
              if not r.get('error') and r.get('geometry_version') == 1}
    def read(row):
        checkpoint()
        identity = row['source'], row['path'], tuple(row['signature'])
        if identity in cached:
            return cached[identity]
        record = dict(source=row['source'], path=row['path'], signature=row['signature'], geometry={}, geometry_version=1)
        path = save_path(row)
        try:
            before = path.stat()
            expected = [before.st_size, before.st_mtime_ns, before.st_ino, before.st_ctime_ns]
            if expected != row['signature']:
                raise ValueError('Spielstand wurde seit dem Scan geändert')
            record['geometry'] = geometry_signature(maps_for(path, geometry_only=True))
            after = path.stat()
            if expected != [after.st_size, after.st_mtime_ns, after.st_ino, after.st_ctime_ns]:
                raise ValueError('Spielstand wurde während der Geometrieprüfung geändert')
        except Exception as exc:
            record.update(geometry={}, error=str(exc) or type(exc).__name__)
        return record
    result = {}
    report_progress('geometry', 0, len(rows))
    with ThreadPoolExecutor(max_workers=4) as pool:
        for index, record in enumerate(pool.map(read, rows), 1):
            checkpoint()
            result[record['source'], record['path']] = record
            if index % 250 == 0 or index == len(rows):
                print(f'Kartengeometrie geprüft: {index}/{len(rows)}', flush=True)
            report_progress('geometry', index, len(rows))
    failures = [r for r in result.values() if r.get('error')]
    if failures:
        for failure in failures[:10]:
            print(f"Kartengeometrie nicht verfügbar: {failure['path']}: {failure['error']}", file=sys.stderr)
    return result


def saved_participants(header, data):
    """Join saved runtime participant IDs to profiles and optional current colours."""
    own = [val(v) for p, v in (fields(header) if header else []) if p == ('CorporationProfile', 'ParticipantID', 'id')]
    own_id = own[0] if len(own) == 1 and own[0] < 65535 else None
    participants, current = {}, None
    base = ('MetaGameManager', 'MetaGameObjectManager', 'MetaObjectMap', '[]')
    for path, value in fields(data, prefix=base[:-1]):
        if path == base+('guid',):
            guid = val(value)
            current = dict(profile=str(guid), id=0 if guid == 41 else None, colors=set(), custom_color=False)
            participants[guid] = current
        elif current is not None and path == base+('ParticipantID', 'id'):
            current['id'] = val(value)
        elif current is not None and path == base+('MetaProfile', 'CustomCompanyColor', '[]'):
            current['custom_color'] = val(value) == 1
        elif current is not None and current['custom_color'] and path == base+('MetaProfile', 'CustomCompanyColor', '[]', 'value', 'id'):
            current['colors'].add(val(value))
        if current is not None and path[:5] == base+('MetaProfile',):
            current['is_profile'] = True
    return dict(own_id=own_id, participants={str(p['id']): dict(profile=p['profile'],
                color_id=next(iter(p['colors'])) if len(p['colors']) == 1 else None)
                for p in participants.values() if p['id'] is not None and p.get('is_profile')})


def session_sites(data, crafting_buildings=(), *, field_reader=None):
    """Read owned building anchors and saved trader harbours or workshops."""
    from math import isfinite
    owners, objects = {}, []
    area, current = None, None
    for path, value in (field_reader or fields)(data):
        if path == ('GameSessionManager', 'AreaInfo', '[]'):
            area = val(value)
        elif path == ('GameSessionManager', 'AreaInfo', '[]', 'Owner', 'id'):
            owners[area] = val(value)
        if len(path) == 8 and path[3:] == ('AreaObjectManager', 'GameObject', 'objects', '[]', 'guid'):
            current = dict(guid=val(value), area=int(path[2].split('_')[-1]), owner=0, building=False, warehouse=False)
            objects.append(current)
        elif current is not None and path[3:7] == ('AreaObjectManager', 'GameObject', 'objects', '[]'):
            tail = path[7:]
            if tail == ('ParticipantID', 'id'):
                current['owner'] = val(value)
            elif tail == ('Position',) and len(value) == 12:
                x, _, y = st.unpack('<3f', value)
                if isfinite(x) and isfinite(y):
                    current['position'] = [x, y]
            if tail and tail[0] in ('Warehouse', 'Residence7', 'Factory7', 'BuildingModule'):
                current['building'] = True
            if tail and tail[0] == 'Warehouse':
                current['warehouse'] = True
    result = []
    buildings = defaultdict(list)
    for obj in objects:
        if obj['building'] and 'position' in obj and owners.get(obj['area']) == obj['owner']:
            buildings[obj['area']].append(obj['position'])
    for area, owner in sorted(owners.items()):
        points = buildings[area]
        if points:
            center = [sum(p[axis] for p in points)/len(points) for axis in (0, 1)]
            anchor = min(points, key=lambda p: sum((p[axis]-center[axis])**2 for axis in (0, 1)))
            result.append(dict(area=area, owner=owner, position=anchor))
    services = [dict(owner=obj['owner'], guid=obj['guid'], position=obj['position'],
                     kind='harbor' if obj['warehouse'] else 'crafter')
                for obj in objects if 'position' in obj and (obj['warehouse'] or obj['guid'] in crafting_buildings)]
    return result, services


def settled_areas(data):
    """Anchor each currently owned area at an owned stationary building."""
    return session_sites(data)[0]


def maps_for(path, crafting_buildings=(), *, geometry_only=False):
    parts = dict(members(path, {'data.a7s'} if geometry_only else {'data.a7s', 'header.a7s'}))
    data = parts['data.a7s']
    ownership = None if geometry_only else saved_participants(parts.get('header.a7s', b''), data)
    if not geometry_only:
        from shared.anno_island_details import game_names, modern_players
        names = game_names('anno1800', str(GAME))
        players = modern_players(data, names, 'anno1800')
    guid=None
    sessions_seen = False
    for key,b in fields(data, prefix=('MetaGameManager', 'GameSessions')):
        if key[:2]!=('MetaGameManager','GameSessions'):
            if geometry_only and sessions_seen:
                break
            continue
        sessions_seen = True
        if key[-2:]==('SessionDesc','SessionGUID'):
            guid=val(b)
        if key[-2:]==('SessionData','BinaryData'):
            details={'guid':guid,'islands':[]}
            item={}
            item_type=None
            template_seen = False
            session = bytes(b)
            for k,v in fields(session, prefix=('GameSessionManager', 'MapTemplate')):
                if k[:2]!=('GameSessionManager','MapTemplate'):
                    if geometry_only and template_seen:
                        break
                    continue
                template_seen = True
                if k[2:]==('Size',) and len(v)==8: details['size']=st.unpack('<ii',v)
                elif k[2:]==('Filename',): details['template']=v.tobytes().decode('utf-16le','replace').rstrip('\0')
                elif k[2:]==('TemplateElement','ElementType'):
                    item_type=val(v)
                    item={}
                elif k[2:4]==('TemplateElement','Element'):
                    if k[-1]=='Position' and len(v)==8:
                        item={'type':item_type,'pos':st.unpack('<ii',v)}
                        details['islands'].append(item)
                    if k[-1]=='Rotation90': item['rotation']=val(v)
                    if k[-1]=='MapFilePath':
                        item['file']=v.tobytes().decode('utf-16le','replace').rstrip('\0')
                    if k[-1] in ('ProfileGUID','Asset','ThirdPartyGUID'): item[k[-1]]=val(v)
            if details['islands']:
                if not geometry_only:
                    from shared.anno_island_inventory import modern_inventory
                    from shared.anno_session_fields import SessionFields
                    projected = SessionFields(session)
                    details['island_inventory'] = modern_inventory('anno1800', session, names, players,
                                                                   own_id=ownership.get('own_id'),
                                                                   field_reader=projected.reader)
                    areas, services = session_sites(session, crafting_buildings, field_reader=projected.reader)
                    details['ownership'] = dict(ownership, areas=areas)
                    details['service_objects'] = services
                    del projected
                yield details

def valid_region(region):
    return (region.get('size') and all(0 < size <= 15000 for size in region['size'])
            and any(e.get('file') and 'pos' in e for e in region['islands']))


NO_GENERATED_MAP = 'Keine generierte Karte gespeichert'


def collect_maps(groups, previous):
    """Use exactly one newest readable save per folder variant, including empty maps."""
    cached = {}
    for record in previous:
        sources = record.get('sources', []) if record.get('format') == 4 else [record] if record.get('format') in (3, 5) else []
        sources = [*sources, *record.get('campaign_sources', [])]
        for source in sources:
            readable = source.get('readable', source.get('error') in (None, '', NO_GENERATED_MAP))
            if readable and 'maps' in source and 'signature' in source:
                cached[source['source'], source['path'], tuple(source['signature'])] = source['maps']
    result = []
    report_progress('assets')
    crafting_buildings = set(map_marker_data().get('crafting_buildings', []))
    report_progress('geometry', 0, len(groups))
    for i, (_, rows) in enumerate(groups, 1):
        errors, regions = [], []
        readable = False
        for row in sorted(rows, key=save_order, reverse=True):
            checkpoint()
            source = dict(source=row['source'], path=row['path'], signature=row['signature'])
            identity = row['source'], row['path'], tuple(row['signature'])
            try:
                available = cached.get(identity)
                from shared.anno_island_inventory import INVENTORY_VERSIONS
                if available is None or any(region.get('island_inventory', {}).get('version') != INVENTORY_VERSIONS['anno1800'] for region in available):
                    available = list(maps_for(save_path(row), crafting_buildings))
                regions = [dict(region, save_source=source) for region in available if valid_region(region)]
                cached[identity] = available
                readable = True
                # A readable save without a region must never borrow it from an older save.
                break
            except Exception as exc:
                errors.append(f"{row['path']}: {exc}")
        result.append(dict(id=i, **source, maps=regions, format=5, readable=readable,
                           error=('; '.join(errors) or NO_GENERATED_MAP) if not regions else ''))
        if i % 20 == 0 or i == len(groups):
            print(f'Karten geprüft: {i}/{len(groups)}', flush=True)
        report_progress('geometry', i, len(groups))
    return result


REGIONS = {655:'Szenario · Eden Burning',24734:'Szenario · Seasons of Silver',100811:'Szenario · Pride and Peddlers',180023:'Alte Welt',180025:'Neue Welt',110934:'Kap Trelawney',
           180045:'Arktis',112132:'Enbesa',180014:'Kampagnenprolog'}
PARTIES={73:'Anne Harlow',76:'Jean La Fortune',29:'Isabel Sarmento',46:'Eli Bleakworth',78:'Madame Kahina',102916:'Jean La Fortune'}
PARTICIPANTS = {23: 'Bente Jorgensen', 24: 'Prinzessin Qing', 25: 'Willie Wibblesock',
                26: 'George Smith', 27: "Beryl O'Mara", 28: 'Carl Leonard von Malching',
                29: 'Artur Gasparov', 30: 'Alonso Graves', 31: 'Admiral Vicente Silva',
                32: 'Lady Margaret Hunt', 72: 'Dr. Hugo Mercier'}
DLC={410040:'Versunkene Schätze',410041:'Botanika',410042:'Die Passage',
     410083:'Speicherstadt',24963:'Aufstieg der Neuen Welt',24961:'Keim der Hoffnung',
     410059:'Paläste der Macht',410070:'Reiche Ernte',410071:'Land der Löwen',
     410084:'Reisezeit',410085:'Dächer der Stadt',24962:'Reich der Lüfte',4100010:'Die Anarchisten'}

ZONE_NAME = 'Europe/Zurich'
STANDARD_REGIONS = (180023, 180025, 110934, 180045, 112132)
MAP_SETTING_KEYS = ['SetupMapType', 'SetupStartSession', 'SetupStartSessionIslandSize',
                    'SetupStartSessionIslandDifficulty', 'SetupFertility', 'SetupRawMaterial']
GAME_SETTINGS = [*(game_labels.name('anno1800', key) for key in MAP_SETTING_KEYS),
                 'KI-Mitspieler', 'Händler und Piraten', 'Aktive DLCs']


TIME_COLUMNS = [
    'Ältester Save des Seeds', 'Neuester Save des Seeds',
    'Ältester Save der Variante', 'Neuester Save der Variante', 'Spielzeit im neuesten Save',
    'Längste gespeicherte Spielzeit', 'Datum des Saves mit längster Spielzeit',
    'Save mit längster Spielzeit',
]


def save_order(row):
    return row['stamp'], row['source'] == 'Spielkonto', row['time'], row['path']


def duration(seconds):
    hours, remainder = divmod(seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    return f'{hours}:{minutes:02d}:{seconds:02d}'


def time_values(saves, seed_times, zone):
    latest = max(saves, key=save_order)
    record = max(saves, key=lambda row: (row['play_ms'], save_order(row)))
    first = min(row['stamp'] for row in saves)
    latest_time = latest['play_ms'] // 1000
    record_time = record['play_ms'] // 1000
    delta = record_time - latest_time if record['stamp'] < latest['stamp'] else 0
    dates = [datetime.fromtimestamp(stamp, zone) for stamp in
             (*seed_times, first, latest['stamp'], record['stamp'])]
    epoch = datetime(1899, 12, 30)
    source = f"{record['source']}: {record['path']}"
    local = [d.strftime('%d.%m.%Y %H:%M:%S') for d in dates]
    serials = [(d.replace(tzinfo=None) - epoch).total_seconds() / 86400 for d in dates]
    return {
        'display': [*local[:4], duration(latest_time), duration(record_time), local[4], source],
        'excel': [*serials[:4], latest_time / 86400, record_time / 86400, serials[4], source],
        'sort': {'first':first, 'latest':latest['stamp'], 'record-date':record['stamp'],
                 'record-time':record_time, 'latest-time':latest_time},
        'delta': delta,
    }


MAP_RENDER_VERSION = '16'


def service_markers(region, metadata):
    """Resolve actual NPC service sites without claiming their host island."""
    selected = {}
    for obj in region.get('service_objects', []):
        participant = region.get('ownership', {}).get('participants', {}).get(str(obj['owner']), {})
        profile = participant.get('profile')
        identity = metadata.get('npcs', {}).get(profile)
        if identity is None:
            continue
        order = (obj['kind'] != 'harbor', obj['guid'], tuple(obj['position']))
        if profile not in selected or order < selected[profile][0]:
            selected[profile] = order, identity, obj['position']
    return [(item[1], item[2]) for _, item in sorted(selected.items())]


def participant_color(participant, metadata):
    """Join sparse saved palette IDs through the installed ParticipantColors dataset."""
    player = metadata.get('players', {}).get(participant.get('profile'), {})
    color_name = (metadata.get('color_ids', {}).get(str(participant['color_id']))
                  if participant.get('color_id') is not None else player.get('color_guid'))
    return metadata.get('colors', {}).get(color_name)


def reduce_island_shadow(image):
    """Reduce translucent black map shadows while preserving terrain pixels."""
    from PIL import ImageChops
    red, green, blue, alpha = image.split()
    maximum = ImageChops.lighter(ImageChops.lighter(red, green), blue)
    black = maximum.point(lambda value: 255 if value == 0 else 0)
    translucent = alpha.point(lambda value: 255 if value < 255 else 0)
    shadow = ImageChops.multiply(alpha, ImageChops.multiply(black, translucent))
    result = image.copy()
    result.putalpha(ImageChops.subtract(alpha, shadow.point(lambda value: round(value * 0.75))))
    return result


def island_image_bounds(position, rotation, map_size, active_rect, image_size):
    """Place a padded, two-pixels-per-tile graphic relative to the map origin."""
    x, y = position
    map_width, map_height = map_size
    left, bottom, right, top = active_rect
    center_x, center_y = (left + right) / 2, (bottom + top) / 2
    width, height = (value / 2 for value in image_size)
    for _ in range(rotation % 4):
        center_x, center_y = map_height - center_y, center_x
        map_width, map_height = map_height, map_width
        width, height = height, width
    return x + center_x - width / 2, y + center_y - height / 2, width, height


def island_map_view(guid, size, terrain_bounds):
    """Trim open sea with a 64-tile margin, preserving all known terrain."""
    width, height = size
    full = (0, 0, width, height)
    if guid not in (112132, 180045) or not terrain_bounds:
        return full
    left = max(0, min(box[0] for box in terrain_bounds) - 64)
    bottom = max(0, min(box[1] for box in terrain_bounds) - 64)
    # The Arctic mainland retains its original top and right map edges.
    right, top = width, height
    if guid == 112132:
        right = min(width, max(box[2] for box in terrain_bounds) + 64)
        top = min(height, max(box[3] for box in terrain_bounds) + 64)
    if right <= left or top <= bottom:
        return full
    return left, bottom, right, top


def third_party_entries(setup):
    """Keep each profile paired with its own saved state, including missing states."""
    entries = []
    for path, raw in setup:
        if tuple(path) == ('ThirdParties', 'Profile'):
            entries.append([raw, None])
        elif tuple(path) == ('ThirdParties', 'Difficulty', 'value', 'id'):
            if entries and entries[-1][1] is None:
                entries[-1][1] = raw
            else:
                entries.append([None, raw])
    return entries


def third_party_labels(setup, html=False):
    """Only pirates have difficulty levels; known traders use activation states."""
    from html import escape
    labels = []
    menu_order = {73: 0, 76: 1, 102916: 1, 29: 2, 46: 3, 78: 4}
    for profile, raw in sorted(third_party_entries(setup), key=lambda entry: menu_order.get(entry[0], 5)):
        name = PARTIES.get(profile, f'ID {profile}')
        key = ('ThirdPartyActivation' if profile in (29, 46, 78) else
               'ThirdPartyDifficulty' if profile in (73, 76, 102916) else 'UnknownThirdPartyState')
        state = game_labels.value('anno1800', key, [] if raw is None else [raw], html=html)
        shown = f'<span data-i18n-ignore>{escape(name)}</span>' if html else name
        labels.append(f'{shown} ({state})')
    return labels


def identity_labels(values, names, unknown_key, html=False):
    """Keep game identities unchanged and warn only about unknown references."""
    from html import escape
    return [(f'<span data-i18n-ignore>{escape(names[raw])}</span>' if html else names[raw])
            if raw in names else game_labels.value('anno1800', unknown_key, [raw], html=html)
            for raw in values]


def dlc_labels(values, html=False):
    """Reuse known DLC identities in both the summary and saved setup details."""
    return identity_labels(values, DLC, 'UnknownDLC', html=html)


def setting_list(labels):
    """Keep identity names together in a compact comma-separated list."""
    return ', '.join(labels)


def render_setup_settings(setup):
    """Label saved setup leaves without changing raw metadata or variant grouping."""
    values = defaultdict(list)
    for path, raw in setup:
        if path[0] != 'SetupDistributionWorkforce':
            values['/'.join(path)].append(raw)
    rows = []
    for path, raw in values.items():
        if path == 'ActiveDLCs/DLC':
            row = '<div class="setup-wide"><dt>' + game_labels.binding('setting.dlcs') + '</dt><dd>' + setting_list(dlc_labels(raw, html=True)) + '</dd></div>'
        elif path == 'ThirdParties/Profile':
            row = '<div class="setup-wide"><dt>' + game_labels.binding('setting.anno1800Traders') + '</dt><dd>' + setting_list(third_party_labels(setup, html=True)) + '</dd></div>'
        elif path in ('Maps/Asset', 'SecondParties/Participant/value/id'):
            names = REGIONS if path == 'Maps/Asset' else PARTICIPANTS
            key = path.split('/')[0]
            row = '<div class="setup-wide"><dt>' + game_labels.name('anno1800', key, html=True) + '</dt><dd>' + setting_list(identity_labels(raw, names, key, html=True)) + '</dd></div>'
        elif path == 'ThirdParties/Difficulty/value/id' and 'ThirdParties/Profile' in values:
            continue
        else:
            # Unpaired difficulty leaves cannot be classified as trader or pirate states.
            row = game_labels.row('anno1800', path.split('/')[0], raw, path)
        rows.append((path.split('/')[0], row))
    return game_labels.grouped_rows('anno1800', rows)


def render_catalog(rows, groups, maps, stage, updated_at, total_playtime, profile_totals, statistics=None, output=None):
    from functools import lru_cache
    from PIL import Image, ImageDraw, ImageFont
    from html import escape as esc
    from io import BytesIO
    from urllib.parse import quote
    maps={r['id']:r for r in maps}
    base=stage/'map-images'
    base.mkdir(exist_ok=True)
    report_progress('assets')
    marker_data = map_marker_data()
    roles = marker_data.get('islands', {})
    @lru_cache(maxsize=1)
    def graphics_index():
        entries = index_game()
        by_image = defaultdict(list)
        for name in entries:
            if name.endswith('/gamemapimage.png'):
                by_image[name.split('/')[-2]].append(name)
        return entries, by_image

    @lru_cache(maxsize=360)
    def tile(file):
        idx, by_image = graphics_index()
        path=file.lower().replace('\\','/')
        folder,_,stem=path.rpartition('/')
        stem=Path(stem).stem
        n=f'{folder}/_gamedata/{stem}/gamemapimage.png'
        if n not in idx:
            if len(by_image[stem])!=1: return None
            n=by_image[stem][0]
        folder, generated = n.split('/_gamedata/')
        info = f"{folder}/{generated.split('/')[0]}.a7minfo"
        if info not in idx: return None
        raw = read_asset(idx[info])
        if not raw: return None
        metadata = dict(fields(raw))
        if ('MapSize',) not in metadata or ('ActiveMapRect',) not in metadata: return None
        map_size = st.unpack('<ii', metadata[('MapSize',)])
        active_rect = st.unpack('<4i', metadata[('ActiveMapRect',)])
        img=Image.open(BytesIO(read_asset(idx[n]))).convert('RGBA')
        img=reduce_island_shadow(img)
        image_size = img.size
        # Retain enough detail for the tighter regional views.
        img = img.resize((max(1,round(img.width*.3)),max(1,round(img.height*.3))),Image.Resampling.LANCZOS)
        return img, map_size, active_rect, image_size

    @lru_cache(maxsize=None)
    def font(name,size):
        return ImageFont.truetype(f'C:/Windows/Fonts/{name}.ttf',size)

    pictures={}
    image_names = MapImageNames('anno1800', output or stage)
    from shared.anno_map_render_cache import MapRenderCache
    from PIL import __version__ as pillow_version
    render_cache = MapRenderCache('anno1800', output or stage, stage)
    dependencies = [pillow_version, marker_data]
    for path in [*(sorted(GAME.glob('data*.rda')) if GAME else []),
                 Path(__file__).resolve().parents[2]/'templates/island_shapes.json',
                 *(Path(f'C:/Windows/Fonts/{name}.ttf') for name in ('segoeui', 'segoeuib'))]:
        stat = path.stat() if path.is_file() else None
        dependencies.append((str(path.resolve()), stat.st_size if stat else None, stat.st_mtime_ns if stat else None))
    render_signature = render_cache.signer(dependencies)
    def image(s, seed, i, save_name, variant_identity):
        if 'size' not in s or not all(0<x<=15000 for x in s['size']): return None
        ils=[e for e in s['islands'] if e.get('file') and 'pos' in e]
        if not ils: return None
        geometry=(seed, save_name, s['guid'],tuple(s['size']),tuple(sorted((e['file'],tuple(e['pos']),e.get('rotation',0)) for e in ils)),
                  json.dumps(s.get('ownership', {}), sort_keys=True), json.dumps(s.get('service_objects', []), sort_keys=True))
        cache_key = (repr(variant_identity), geometry)
        if cache_key in pictures: return pictures[cache_key]
        digest = hashlib.sha256(repr((MAP_RENDER_VERSION, geometry)).encode()).hexdigest()[:8]
        fn = image_names.name((variant_identity, s['guid']), f'Seed-{seed}_{i:03d}_{s["guid"]}_{digest}.png')
        inventory = json.loads(json.dumps(s.get('island_inventory')))
        if inventory:
            inventory.pop('image_size', None)
            for row in inventory['islands']:
                row.pop('map_polygon', None)
        signature = render_signature([MAP_RENDER_VERSION, fn, geometry, ils, inventory])
        restored = render_cache.restore(signature)
        if (isinstance(restored, dict) and isinstance(restored.get('result'), list)
                and len(restored['result']) == 5 and restored['result'][0] == fn
                and isinstance(restored['result'][4], dict) and 'inventory' in restored):
            s['island_inventory'] = restored['inventory']
            pictures[cache_key] = tuple(restored['result'])
            return pictures[cache_key]
        graphics = [(element, tile(element['file'])) for element in ils]
        terrain_bounds = []
        if all(graphic is not None for _, graphic in graphics):
            for element, (_, map_size, rect, _) in graphics:
                terrain_size = (2*(rect[2]-rect[0]), 2*(rect[3]-rect[1]))
                x, y, width, height = island_image_bounds(
                    element['pos'], element.get('rotation', 0), map_size, rect, terrain_size)
                terrain_bounds.append((x, y, x+width, y+height))
        view_left, view_bottom, view_right, view_top = island_map_view(s['guid'], s['size'], terrain_bounds)
        view_size = (view_right-view_left, view_top-view_bottom)
        scale=830/max(view_size)
        w,h=(round(x*scale) for x in view_size)
        canvas=Image.new('RGBA',(w+60,h+116),'#0b202c')
        draw=ImageDraw.Draw(canvas)
        draw.rectangle((30,62,w+29,h+61),fill='#123a4c',outline='#426579')
        for j in range(1,8):
            x=30+round(w*j/8); y=62+round(h*j/8)
            draw.line((x,63,x,h+60),fill='#204759')
            draw.line((31,y,w+28,y),fill='#204759')
        missing=[]
        markers=[]
        layer = Image.new('RGBA', (w, h))
        layer_draw = ImageDraw.Draw(layer)
        for e, graphic in graphics:
            x,y=e['pos']
            cx,cy=round((x-view_left)*scale),round(h-(y-view_bottom)*scale)
            if graphic is None:
                missing.append(Path(e['file']).stem)
                layer_draw.ellipse((cx-5,cy-5,cx+5,cy+5),outline='#ffcb84',width=2)
                continue
            im, map_size, active_rect, image_size = graphic
            angle=e.get('rotation',0)%4
            if angle: im=im.rotate(90*angle,expand=True)
            left, bottom, world_width, world_height = island_image_bounds(
                e['pos'], angle, map_size, active_rect, image_size)
            width,height=(max(1,round(a*scale)) for a in (world_width,world_height))
            im=im.resize((width,height),Image.Resampling.LANCZOS)
            layer.alpha_composite(im,(round((left-view_left)*scale),round(h-(bottom+world_height-view_bottom)*scale)))
            role=roles.get(e['file'].lower().replace('\\','/'))
            if role:
                markers.append((role, (left+world_width/2-view_left)*scale,
                                h-(bottom+world_height/2-view_bottom)*scale))
        canvas.alpha_composite(layer, (30, 62))
        seen = {(identity['role'], identity['name']) for identity, _, _ in markers}
        for identity, position in service_markers(s, marker_data):
            key = identity['role'], identity['name']
            if key in seen:
                continue
            x, y = position
            if view_left <= x <= view_right and view_bottom <= y <= view_top:
                markers.append((identity, (x-view_left)*scale, h-(y-view_bottom)*scale))
                seen.add(key)
        draw_markers(draw, [(role,x+30,y+62) for role,x,y in markers], font('segoeuib',15))
        region=REGIONS.get(s['guid'],f"Szenario / Region {s['guid']}")
        draw_map_title(draw, region, seed, save_name, font('segoeuib',28), (30,15), w, '#ecf5f8')
        from shared.anno_island_inventory import count_caption
        subtitle = count_caption(s.get('island_inventory'))
        draw.text((30,h+77),subtitle,
                  font=font('segoeui',15),fill='#aac5d3')
        sheet = landscape_sheet(canvas, (30,62,30+w,62+h), markers,
                                font('segoeui',23), '#0b202c', '#123a4c')
        from shared.anno_island_geometry import set_projection
        side = max(w, h)
        set_projection(s.get('island_inventory'), sheet.size,
                       lambda p: (30+(side-w)//2+(p[0]-view_left)*scale,
                                  62+(side-h)//2+h-(p[1]-view_bottom)*scale), 'anno1800')
        sheet.save(base/fn)
        ownership = s.get('ownership', {})
        own_color, own_areas, other_areas, other_players = None, [], [], {}
        for area in ownership.get('areas', []):
            participant = ownership.get('participants', {}).get(str(area['owner']), {})
            player = marker_data.get('players', {}).get(participant.get('profile'), {})
            color = participant_color(participant, marker_data)
            if not color:
                continue
            if area['owner'] == ownership.get('own_id'):
                own_color = color
                own_areas.append(dict(position=area['position'], color=color))
            elif player:
                other_areas.append(dict(position=area['position'], color=color))
                other_players[participant['profile']] = dict(name=player['name'], color=color)
        variants = {}
        for own, others, attr, suffix in ((bool(own_areas), False, 'owned-src', '-owned'),
                (False, bool(other_areas), 'others-src', '-others'),
                (bool(own_areas), bool(other_areas), 'players-src', '-players')):
            if not (own or others) or (attr == 'players-src' and not (own and others)):
                continue
            variant = canvas.copy()
            variant_draw = ImageDraw.Draw(variant)
            for area in (own_areas if own else []) + (other_areas if others else []):
                x, y = area['position']
                if view_left <= x <= view_right and view_bottom <= y <= view_top:
                    draw_owned_flag(variant_draw, (30+(x-view_left)*scale, 62+h-(y-view_bottom)*scale), area['color'])
            variant_sheet = landscape_sheet(variant, (30,62,30+w,62+h), markers,
                font('segoeui',23), '#0b202c', '#123a4c', own_color if own else None,
                other_players=[other_players[p] for p in sorted(other_players)] if others else ())
            name = Path(fn).stem+suffix+'.png'
            variant_sheet.save(base/name)
            variants[attr] = name
        pictures[cache_key]=(fn,region,len(ils),missing,variants)
        render_cache.remember(signature, [fn, *variants.values()],
                              dict(result=pictures[cache_key], inventory=s.get('island_inventory')))
        return pictures[cache_key]
    def get(setup,k):
        return [v for p,v in setup if p[0]==k and p[-1]!='count']
    def one(setup,k,default=None):
        return next(iter(get(setup,k)),default)
    def mode(setup):
        return next((label for k,label in [('EnableScenario','Szenario'),('EnableCampaign','Kampagne'),
             ('CreativeMode','Kreativmodus')] if one(setup,k,0)), 'Sandkasten')
    def groupset(r):
        return tuple((tuple(k),v) for k,v in r['setup'] if k[-1]!='count')
    def folder(r):
        return str(Path(r['path']).parent)
    def show_values(data):
        return ', '.join(map(str,data)) or '—'
    def preset_details():
        chunks=[]
        played={one(k,'GameSeed') for k,_ in groups}
        for p in sorted(((ACCOUNT.parent if ACCOUNT.name.lower()=='accounts' else ACCOUNT.parent.parent)/'GameSettings').glob('*.xml'),key=lambda p:p.stem.lower()):
            try:
                setup=[(k[1:],val(v)) for k,v in fields(p.read_bytes())
                       if k[0]=='GameSetupManager' and len(k)>1 and k[1] not in ('Peers','SavegameFolderW','SavegameFolder','ActiveHappyDayEvents')]
                seed=one(setup,'GameSeed')
                if seed is None: raise ValueError()
                label='Seed in Spielständen gefunden' if seed in played else 'Seed nur in Vorlage gefunden'
                chunks.append(f'<details><summary>{esc(p.stem)} · {seed} · {label}</summary>{render_setup_settings(setup)}</details>')
            except Exception:
                chunks.append(f'<p>{esc(p.stem)}: nicht auslesbar</p>')
        return ''.join(chunks)
    seed_bounds = {}
    for key, saves in groups:
        seed = one(key, 'GameSeed')
        first = min(r['stamp'] for r in saves)
        last = max(r['stamp'] for r in saves)
        previous = seed_bounds.get(seed, (first, last))
        seed_bounds[seed] = min(first, previous[0]), max(last, previous[1])
    parts=[]
    excel_rows = []
    ordered_groups = sorted(enumerate(groups, 1),
                            key=lambda entry: max(row['stamp'] for row in entry[1][1]), reverse=True)
    report_progress('maps', 0, len(ordered_groups))
    for completed, (i, (k, rs)) in enumerate(ordered_groups, 1):
        seed=one(k,'GameSeed')
        prof=Counter((r['source'],folder(r)) for r in rs)
        card=maps.get(i,{})
        known = latest_known_values(row['setup'] for row in sorted(rs, key=save_order, reverse=True))
        variant_identity = (map_variant_identity('anno1800', seed, known, rs[0]['campaign_id'])
                            + (save_folder(rs[0]), tuple(sorted(card.get('variant_geometry', {}).items()))))
        rendered_regions = {}
        def regional_view(regions):
            from shared.anno_map_catalog import render_island_inventory
            pictures_html, links, sources = [], [], []
            for s in sorted(regions, key=lambda s: STANDARD_REGIONS.index(s['guid']) if s['guid'] in STANDARD_REGIONS else 10):
                origin = s.get('save_source', card)
                region_key = s['guid'], origin.get('source'), origin.get('path'), tuple(origin.get('signature', []))
                if region_key not in rendered_regions:
                    rendered_regions[region_key] = image(s, seed, i, Path(origin.get('path', '')).name, variant_identity)
                im = rendered_regions[region_key]
                if im is None:
                    continue
                fn, region, num, miss, variants = im
                url = 'map-images/' + quote(fn)
                from shared.anno_island_gallery import render_counts
                tip = render_counts(s.get('island_inventory'))
                attrs = ''.join(f' data-{key}="map-images/{quote(name)}"' for key, name in variants.items())
                pictures_html.append(f'<figure><a href="{url}"{attrs}><img src="{url}" loading="lazy" alt="{esc(region)}"></a><figcaption>{esc(region)} · {tip}</figcaption>{render_island_inventory(s.get("island_inventory"), "anno1800")}</figure>')
                links.append(dict(path=f'map-images/{fn}', label=region))
                sources.append(f"{origin.get('source', '')}: {origin.get('path', '')}")
            source = '\n'.join(dict.fromkeys(sources)) or card.get('error') or 'Noch keine Karte exportiert'
            source_html = '<p class="source" data-i18n-ignore>' + esc(source).replace('\n', '<br>') + '</p>'
            return ''.join(pictures_html), links, source, source_html
        pics, links, source, source_html = regional_view(card.get('maps', []))
        profiles = [f'{p} ({n})'+(' [Archiv]' if s=='Archiv' else '') for (s,p),n in sorted(prof.items())]
        variants=Counter(groupset(r) for r in rs)
        party_setup = next((row['setup'] for row in sorted(rs, key=save_order, reverse=True)
                            if third_party_entries(row['setup'])), ())
        traders = third_party_labels(party_setup)
        values = [*(game_labels.value('anno1800', key, get(k, key)) for key in MAP_SETTING_KEYS),
                  show_values(identity_labels(get(k, 'SecondParties'), PARTICIPANTS, 'SecondParties')), show_values(traders),
                  show_values(dlc_labels(get(k, 'ActiveDLCs')))]
        times = time_values(rs, seed_bounds[seed], updated_at.tzinfo)
        table_rows = [(key, game_labels.row('anno1800', key, get(k, key))) for key in MAP_SETTING_KEYS]
        for key, header, shown in (
                ('SecondParties', game_labels.name('anno1800', 'SecondParties', html=True),
                 identity_labels(get(k, 'SecondParties'), PARTICIPANTS, 'SecondParties', html=True)),
                ('ThirdParties', game_labels.binding('setting.anno1800Traders'), third_party_labels(party_setup, html=True)),
                ('ActiveDLCs', game_labels.binding('setting.dlcs'), dlc_labels(get(k, 'ActiveDLCs'), html=True))):
            table_rows.append((key, f'<div class="setup-wide"><dt>{header}</dt><dd>{setting_list(shown) if shown else "—"}</dd></div>'))
        table = game_labels.grouped_rows('anno1800', table_rows)
        campaign_statistics = [statistics[key] for key in sorted({campaign_key(seed, r) for r in rs})
                               if statistics and key in statistics]
        raw=''.join(f'<details><summary>Einstellungen · {n} Datei(en)</summary>{render_setup_settings(v)}</details>' for v,n in variants.most_common())
        profile_names = sorted({profile_name(r['source'], r['path']) for r in rs})
        totals = variant_totals(campaign_statistics, len(rs))
        sort_values = dict(first=times['sort']['first'], latest=times['sort']['latest'],
                           totalTime=totals['play_ms']//1000 if totals['play_ms'] is not None else 0)
        parts.append(render_card(seed, i, mode(k), profile_names, '\n'.join(profiles),
                                 sort_values, campaign_statistics, len(rs),
                                 source_html,
                                 pics, f'<div class="settings">{table}</div>{raw}',
                                 game_labels.description('anno1800', ((key, get(k, key)) for key in MAP_SETTING_KEYS)),
                                 source=card.get('path') or max(rs, key=save_order)['path']))
        excel_rows.append({'identity':[seed, i, mode(k)], 'links':links,
                           'settings':[len(rs), '\n'.join(profiles), *values, source, totals['campaigns'],
                                       totals['play_ms']/86400000 if totals['play_ms'] is not None else None],
                           'delta':0, 'statistics':campaign_statistics, 'totals':totals})
        report_progress('maps', completed, len(ordered_groups))
    report_progress('reports')
    extra = ('<section><h2>Gespeicherte Spielvorlagen</h2>'
             '<p>Diese Dateien sind keine Spielstände und zählen nicht zur Seed-Aufstellung. '
             'Die Kennzeichnung vergleicht nur die Seed-Zahl.</p>' + preset_details() + '</section>'
             '<p class="source"><span data-i18n="map.references">Formatreferenzen:</span> '
             '<a href="https://github.com/EMRECAN-1907/anno1800-save-tools">A7S / FileDB</a> · '
             '<a href="https://github.com/anno-mods/FileDBReader">FileDB V1</a> · '
             '<a href="https://github.com/pan324/anno1800_seedfinder" data-i18n="map.graphicsReference">'
             'Inselgrafiken und Darstellung</a>.</p>')
    seeds = [one(key, 'GameSeed') for key, _ in groups]
    page = render_catalog_page('anno1800', parts, seeds, len(rows), updated_at, total_playtime,
                               ranking_html(profile_totals, duration), extra)
    (stage/'map-gallery.html').write_text(page, encoding='utf-8')
    image_names.write(stage)
    render_cache.write()
    print(f'{len(set(seeds))} Seeds, {len(groups)} Varianten, {len(pictures)} Kartenbilder', flush=True)
    return excel_rows

def excel_target(output, explicit):
    return explicit.resolve() if explicit else output/'anno1800-map-seeds.xlsx'


def write_excel(rows, stage, workbook, output, updated_at, total_playtime, profiles):
    from shared.anno_excel_export import write_workbook
    return write_workbook('anno1800', rows, GAME_SETTINGS, ['Partien insgesamt', 'Gespeicherte Gesamtspielzeit'],
                          stage, workbook, output, updated_at, total_playtime, profiles)


def publish(stage, output, workbook, *, workbook_references=()):
    checkpoint()
    publish_map_report('anno1800', stage, output, workbook, workbook_source='report.xlsx',
                       workbook_references=workbook_references)


def configure(settings):
    """Bind one explicit configuration within this game worker process."""
    global CONFIG, ACCOUNT, ARCHIVE, GAME, ZONE_NAME
    if settings.game != 'anno1800':
        raise ValueError('Die Einstellungsdatei gehört nicht zu anno1800.')
    checkpoint()
    settings.validate('analyze')
    CONFIG = settings
    ACCOUNT = settings.path('account')
    ARCHIVE = settings.path('archive')
    GAME = settings.path('game_data')
    ZONE_NAME = settings.zone
    index_game.cache_clear()
    map_marker_data.cache_clear()


def run(settings, *, rescan=False):
    """Generate outputs from explicit settings without parsing process arguments."""
    main(['--rescan'] if rescan else [], settings=settings)
    return settings.report_output / 'map-gallery.html'


def main(argv=None, *, settings=None):
    global ACCOUNT, ARCHIVE, GAME
    configure(settings if settings is not None else settings_for('anno1800'))
    import msvcrt
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--account', type=Path, default=ACCOUNT, help='Ordner des Spielkontos')
    parser.add_argument('--archive', type=Path, default=ARCHIVE, help='Ordner der Save-Kopien')
    parser.add_argument('--game-data', type=Path, default=GAME, help='maindata der Anno-Installation')
    parser.add_argument('--output', type=Path, default=CONFIG.report_output, help='Ordner für Galerie, Bilder und Excel')
    parser.add_argument('--excel', type=Path, help='Excel-Ziel innerhalb des Ausgabeordners')
    parser.add_argument('--rescan', action='store_true', help='Zwischendaten ignorieren')
    parser.add_argument('--render-only', action='store_true', help='Beide Berichte aus vorhandenen Zwischendaten schreiben')
    opts = parser.parse_args(argv)
    if opts.render_only and opts.rescan:
        parser.error('--render-only und --rescan sind Alternativen.')
    ACCOUNT, GAME = opts.account.resolve(), opts.game_data.resolve()
    ARCHIVE = opts.archive.resolve() if opts.archive is not None else None
    report_cache = output_cache_directory('anno1800', 'reports', opts.output)
    with reserve_paths([CONFIG.output, opts.output, CONFIG.log_output, report_cache]):
        CONFIG.validate('analyze')
        protect_output(opts.output, CONFIG.all_sources()+[opts.account,opts.archive,opts.game_data])
        protect_output(report_cache, CONFIG.all_sources()+[opts.account,opts.archive,opts.game_data])
        output = opts.output.resolve()
        target = excel_target(output, opts.excel)
        if not target.is_relative_to(output) or target.suffix.lower() != '.xlsx':
            parser.error('Das Excel-Ziel muss eine .xlsx-Datei innerhalb des Ausgabeordners sein.')
        if not ACCOUNT.is_dir() or not (GAME/'data0.rda').is_file():
            parser.error('Spielkonto oder maindata fehlt. Pfade mit --account und --game-data prüfen.')
        zone = ZoneInfo(ZONE_NAME)
        try:
            import PIL.Image  # Check Pillow before scanning.
        except ImportError as exc:
            raise ValueError('Pillow fehlt. Installation: python -m pip install Pillow') from exc
        output.mkdir(parents=True, exist_ok=True)
        excel_locks = (target.parent/('~$'+target.name), target.parent/('~$'+target.name[2:]))
        if any(lock.exists() for lock in excel_locks):
            raise ValueError('Bitte die Arbeitsmappe in Excel schliessen.')
        scan_path = cached_report_file('anno1800', output, 'anno-scan.json')
        maps_path = cached_report_file('anno1800', output, 'anno-maps.jsonl')
        report_cache.mkdir(parents=True, exist_ok=True)
        with (report_cache/'analysis.lock').open('a+b') as lock:
            lock.seek(0)
            try:
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            except OSError as exc:
                raise ValueError('Eine Auswertung für diesen Ausgabeordner läuft bereits.') from exc
            old_maps = read_map_cache(maps_path, refresh=opts.rescan)
            if opts.render_only:
                rows = cached_scan_for_render(scan_path, ARCHIVE)
            else:
                rows = scan(scan_path, opts.rescan)
            groups, maps = geometry_variants(rows, old_maps)
            with temporary_directory(prefix='.anno-export-') as temp:
                stage = Path(temp)
                updated_at = datetime.now(zone)
                profiles = profile_playtime(
                    (dict(settings)[('GameSeed',)], row, row['source'], row['path'], row['play_ms'], False)
                    for settings, saves in groups for row in saves
                )
                total_playtime = duration(sum(ms for _, _, ms in profiles) // 1000)
                candidates = [dict(campaign=campaign_key(dict(settings)[('GameSeed',)], row), path=save_path(row),
                          campaign_label=str(row['campaign_id']),
                          source=f"{row['source']}: {row['path']}", profile=profile_name(row['source'], row['path']),
                          seed=dict(settings)[('GameSeed',)], stamp=row['stamp'], play_ms=row['play_ms'], live=row['source']=='Spielkonto')
                     for settings, saves in groups for row in saves]
                statistics, statistics_cache = collect_statistics(
                    candidates,
                    FileDBStatistics('anno1800', GAME, index_game), cached_report_file('anno1800', output, 'anno1800-statistics.json'), zone, opts.rescan,
                    cache_only=opts.render_only)
                (stage/'anno1800-statistics.json').write_text(json.dumps(statistics_cache,ensure_ascii=False),encoding='utf-8')
                excel_rows = render_catalog(rows, groups, maps, stage, updated_at, total_playtime, profiles, statistics,
                                            output=output)
                workbook_references = write_excel(excel_rows, stage, target, output, updated_at, total_playtime, profiles)
                (stage/'anno-scan.json').write_text(json.dumps(rows, ensure_ascii=False), encoding='utf-8')
                (stage/'anno-maps.jsonl').write_text(
                    ''.join(json.dumps(row, ensure_ascii=False)+'\n' for row in maps), encoding='utf-8')
                publish(stage, output, target, workbook_references=workbook_references)
        print(f'Excel: {target}')
        print(f"HTML: {output / 'map-gallery.html'}")
        missing = [row for row in maps if row['error']]
        if missing:
            print(f'{len(missing)} Varianten ohne Karte. Gründe stehen in der Galerie.', file=sys.stderr)


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, ImportError, subprocess.CalledProcessError) as exc:
        sys.exit(f'Aktualisierung abgebrochen: {exc}')
