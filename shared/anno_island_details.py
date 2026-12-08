"""Resolve current island identities without exposing save internals in galleries."""
from functools import lru_cache
from pathlib import Path
from io import BytesIO
import xml.etree.ElementTree as ET
import json
import struct

from shared.anno_file_formats import fields, val, rda_index, read_asset


def anno117_island_name_key(area):
    """Reproduce the native UInt16 area hash and island-text context-0 combine."""
    if not isinstance(area, int) or not 0 <= area <= 0xffff:
        raise ValueError('Island name keys require a UInt16 runtime area ID')
    mask = (1 << 64)-1
    hashed = 0xcbf29ce484222325
    for byte in area.to_bytes(2, 'little'):
        hashed = ((hashed ^ byte)*0x100000001b3) & mask
    seed = (hashed+0x9e3779b9) & mask
    # FNV-1a of the UInt64 zero context, plus the hash-combine constant.
    return ((0xa8c7f832c651b37e+(seed << 6)+(seed >> 2)) & mask) ^ seed


def user_generated_texts(data):
    """Read the game's displayed texts; raw input is not a display fallback."""
    base = ('MetaGameManager', 'MetaUserGeneratedTextManager', 'UserGeneratedTexts', '[]')
    current = None
    texts = {}
    for path, raw in fields(data, prefix=base[:-1]):
        if path == base:
            current = val(raw) if len(raw) == 8 else None
        elif current is not None and path == base+('DisplayText',):
            try:
                text = bytes(raw).decode('utf-16le').rstrip('\0')
            except UnicodeDecodeError:
                continue
            texts[current] = text
    return texts


def contains(polygon, point):
    """Ray casting in world coordinates; outlines are only used for identity joins."""
    x,y = point
    inside = False
    previous = polygon[-1]
    for current in polygon:
        ax,ay = previous
        bx,by = current
        if (ay > y) != (by > y) and x < (bx-ax)*(y-ay)/(by-ay)+ax:
            inside = not inside
        previous = current
    return inside


def attach_modern_identities(game, data, rows, identities, *, field_reader=None):
    """Join saved area-object positions to model land outlines, never list order."""
    from shared.anno_island_geometry import modern_points
    positions = {}
    for path, raw in (field_reader or fields)(data, prefix=('GameSessionManager', 'AreaManagers')):
        if (len(path) == 8 and path[:2] == ('GameSessionManager','AreaManagers')
                and path[3:] == ('AreaObjectManager','GameObject','objects','[]','Position')
                and len(raw) == 12):
            identifier = path[2].removeprefix('AreaManager_')
            if not identifier.isdigit():
                continue
            area = int(identifier)
            if area in identities and len(positions.get(area, [])) < 64:
                x, _, y = struct.unpack('<3f', raw)
                positions.setdefault(area, []).append((x,y))
    polygons = [modern_points(game, row, row.get('rotation',0)) for row in rows]
    assignments = {}
    for area, points in positions.items():
        scores = sorted(((sum(contains(polygon, p) for p in points), index)
                         for index, polygon in enumerate(polygons) if len(polygon) >= 3), reverse=True)
        if not scores or not scores[0][0]:
            continue
        score,index = scores[0]
        if len(scores) > 1 and score <= scores[1][0]*2:
            continue
        if index in assignments:
            assignments[index] = None
        else:
            assignments[index] = area
    for index, area in assignments.items():
        if area is not None:
            rows[index]['runtime_area'] = area
            identity = identities[area]
            rows[index]['occupied'] = identity.get('occupied')
            rows[index]['settlements'] = [identity] if identity.get('name') or identity.get('owner') else []
    # Empty islands may have no objects to join. They are free only once every
    # claimed area in the complete saved ledger has been located elsewhere.
    if all('occupied' in identity for identity in identities.values()):
        claimed = {area for area, identity in identities.items() if identity['occupied']}
        located = {area for area in assignments.values() if area is not None}
        if claimed <= located:
            for row in rows:
                if row.get('occupied') is None:
                    row['occupied'] = False


@lru_cache(maxsize=4)
def game_names(game, folder):
    """Read installed localisation once; custom names always come from the save."""
    folder = Path(folder)
    archives = [folder / 'config.rda'] if game == 'anno117' else sorted(folder.glob('data*.rda'))
    if archives and all(path.is_file() for path in archives):
        from shared.anno_asset_tables import cached_asset_table
        profile_texts = Path(__file__).resolve().parents[1]/'templates/island_profile_texts.json'
        return cached_asset_table(game, 'island-names-de', [*archives, profile_texts],
                                  lambda: read_game_names(game, folder))
    return read_game_names(game, folder)


def read_game_names(game, folder):
    """Build the same localisation table on a cache miss or without a cache."""
    folder = Path(folder)
    archives = [folder/'config.rda'] if game == 'anno117' else sorted(folder.glob('data*.rda'))
    texts = {}
    records = {}
    for archive in archives:
        if archive.is_file():
            records.update((n, r) for n, r in rda_index(archive) if n.endswith('/texts_german.xml'))
    for record in records.values():
        for _, node in ET.iterparse(BytesIO(read_asset(record)), events=['end']):
            if node.tag == 'Text':
                guid = node.findtext('GUID') or node.findtext('LineId')
                value = node.findtext('Text')
                if guid and value is not None:
                    texts[str(int(guid) & ((1 << 64)-1))] = value
                if guid:
                    node.clear()
    profile_texts = json.loads((Path(__file__).resolve().parents[1]/'templates/island_profile_texts.json').read_text(encoding='utf-8'))
    for guid, reference in profile_texts.get(game, {}).items():
        if reference in texts:
            texts[guid] = texts[reference]
    return texts


def modern_players(data, names, game, *, field_reader=None):
    players = {}
    current = None
    base = ('MetaGameManager', 'MetaGameObjectManager', 'MetaObjectMap', '[]')
    for path, raw in (field_reader or fields)(data, prefix=base[:-1]):
        if path == base+('guid',):
            guid = val(raw)
            current = dict(profile=guid, participant=0 if guid == 41 else None,
                           name=names.get(str(guid), ''))
            players[guid] = current
        elif current is not None and path[:len(base)] == base:
            if path[len(base):] == ('ParticipantID', 'id'):
                current['participant'] = val(raw)
            elif 'CustomCompanyName' in path and len(raw) > 4:
                name = bytes(raw).decode('utf-16le', 'replace').rstrip('\0')
                if name and '\ufffd' not in name:
                    current['name'] = name
    return {str(p['profile'] if game == 'anno117' else p['participant']): p['name']
            for p in players.values() if p['name'] and (game == 'anno117' or p['participant'] is not None)}


def modern_area_names(data, names, players, *, custom_texts=None, own_id=None, field_reader=None):
    areas = {}
    current = None
    base = ('GameSessionManager', 'AreaInfo', '[]')
    for path, raw in (field_reader or fields)(data, prefix=base[:-1], containers=True):
        if path == base and len(raw):
            current = {}
            areas[val(raw)] = current
        elif current is not None and path[:len(base)] == base:
            tail = path[len(base):]
            if tail == ('CityName',):
                current['custom'] = bytes(raw).decode('utf-16le', 'replace').rstrip('\0')
            elif tail == ('CityNameGuid',):
                current['default'] = names.get(str(val(raw)), '')
            elif tail in (('OwnerProfile',), ('Owner', 'id')):
                owner = val(raw)
                current['occupied'] = (owner != 0 if tail == ('OwnerProfile',)
                                       else owner != (1 << (8*len(raw)))-1)
                current['owner'] = players.get(str(val(raw)), '')
                current['is_own'] = own_id is not None and owner == own_id and current['occupied']
    return {key: dict(name=value.get('custom')
                      or (custom_texts.get(anno117_island_name_key(key)) if custom_texts is not None else '')
                      or value.get('default', ''),
                      owner=value.get('owner', ''), occupied=value.get('occupied', False),
                      is_own=value.get('is_own', False)) for key, value in areas.items()}


def legacy_settlements(data, binary_fields):
    """Only extant main kontors establish a settlement; depots never do."""
    players, names, occupied = {}, {}, set()
    residents, buildings, list_indices = {}, {}, {}
    player = None
    own_id = None
    player_records = []
    obj = None
    objects = []
    opath = ['WorldConfig', 'Objects', 'Handle', 'Objects', 'Object']
    for parents, name, raw, is_text in binary_fields(data):
        if not (parents == ['WorldConfig','m_GameEngine','m_Players'] and name == 'i'
                or parents == ['WorldConfig','m_GameEngine'] and name == 'm_CurPlayerID'
                or parents == ['WorldConfig','m_GameEngine','m_Players','i']
                or len(parents) == 4 and parents[:3] == ['WorldConfig','m_GameEngine','m_WorldManager']
                and parents[3].startswith('Island_') and (name.startswith('m_CityName') or name == 'm_ResidentCount')
                or len(parents) == 5 and parents[:3] == ['WorldConfig','m_GameEngine','m_WorldManager']
                and parents[3].startswith('Island_') and parents[4].startswith('m_BuildingLists') and name == 'i'
                or parents == opath[:-1] and name == 'Object'
                or parents == opath and name in ('m_GUID','islandID','m_PlayerID')):
            continue
        if len(parents) >= 4 and parents[:3] == ['WorldConfig','m_GameEngine','m_WorldManager']:
            island = parents[3][7:]
            if len(parents) == 4 and name == 'm_ResidentCount':
                if not is_text and len(raw) == 32:
                    residents[island] = struct.unpack('<8i', raw)
                continue
            if len(parents) == 5 and parents[4].startswith('m_BuildingLists'):
                key = (island, parents[4])
                owner = list_indices.get(key, 0)
                list_indices[key] = owner + 1
                if not is_text and len(raw) % 4 == 0 and owner < 30:
                    pair = (island, str(owner))
                    buildings[pair] = buildings.get(pair, 0) + len(raw) // 4
                continue
        text = bytes(raw).decode('utf-8' if is_text else 'utf-16le', 'replace').rstrip('\0')
        if parents == ['WorldConfig','m_GameEngine'] and name == 'm_CurPlayerID':
            own_id = text
        if parents == ['WorldConfig','m_GameEngine','m_Players'] and name == 'i':
            player = {}
            player_records.append(player)
        elif player is not None and parents == ['WorldConfig','m_GameEngine','m_Players','i']:
            player[name] = text
            if player.get('m_PlayerID') and player.get('m_Name'):
                players[player['m_PlayerID']] = player['m_Name']
        if len(parents) == 4 and parents[:3] == ['WorldConfig','m_GameEngine','m_WorldManager'] and parents[3].startswith('Island_') and name.startswith('m_CityName'):
            names[(parents[3][7:], name[10:])] = text
        if parents == opath[:-1] and name == 'Object':
            # Player 0 is the native omitted default, also on human kontors.
            obj = {'m_PlayerID': '0'}
            objects.append(obj)
        elif obj is not None and parents == opath and name in ('m_GUID','islandID','m_PlayerID'):
            obj[name] = text
    for obj in objects:
        if obj.get('m_GUID') in ('35000','35010','35020','35344','204391') and obj.get('islandID') and obj.get('m_PlayerID') is not None:
            occupied.add((obj['islandID'], obj['m_PlayerID']))
    result = {}
    if not any(p.get('m_PlayerID') == own_id and p.get('m_Type') == '1'
               and p.get('m_IsPlayerActive') == '1' for p in player_records):
        own_id = None
    visible = {}
    for island, owner in sorted(names, key=lambda pair: (int(pair[0]), int(pair[1]))):
        if not names[(island, owner)]:
            continue
        current = visible.get(island)
        counts = residents.get(island, (0,) * 8)
        population = lambda player: counts[int(player)] if int(player) < 8 else 0
        # Native island title: own name, then maximum residents, then buildings.
        # Both native loops use strict greater-than, so numeric ID breaks ties.
        if owner == own_id:
            visible[island] = owner
        elif current is None or current != own_id:
            if population(owner) > 0:
                if current is None or population(owner) > population(current):
                    visible[island] = owner
            elif (current is None or population(current) == 0) and buildings.get((island, owner), 0) > 0:
                if current is None or buildings[(island, owner)] > buildings.get((island, current), 0):
                    visible[island] = owner
    for island, owner in sorted(occupied, key=lambda pair: (int(pair[0]), int(pair[1]))):
        result.setdefault(island, []).append(dict(name=names.get((island, owner), ''),
                                                 owner=players.get(owner, ''), is_own=owner == own_id,
                                                 is_display_name=visible.get(island) == owner))
    return result
