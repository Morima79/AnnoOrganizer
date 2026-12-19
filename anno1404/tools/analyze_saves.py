
'Build local map reports for Anno 1404, Venice and the History Edition.'
import argparse
from collections import Counter, defaultdict
from datetime import datetime
import hashlib
from html import escape
import json
import logging
import os
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from shared.anno_settings import settings_for, protect_output, output_cache_directory
from shared.anno_execution import checkpoint, report_progress
from shared.anno_output_lock import reserve_paths
from shared.anno_output_transaction import temporary_directory, cached_report_file, publish_map_report, MapImageNames
from shared.anno_output_transaction import fingerprint as image_digest
from shared.anno_map_render_cache import map_images_match, write_reused_map_images
import shared.anno_game_settings as game_labels
from shared.anno_victory1404 import VICTORY_KEYS, read_victory_conditions
from shared.anno_island_inventory import INVENTORY_VERSIONS
from shared.anno_map_catalog import render_grid_page
from shared.anno_map_markers import draw_markers, draw_owned_flag, landscape_sheet, draw_map_title
from shared.anno_save_summary import collect_statistics, variant_totals
from shared.anno_save_statistics import Statistics1404
from shared.anno_report_cache import read_report_cache, report_cache_entries
from zoneinfo import ZoneInfo
CONFIG = None
PREVIEWS = None
PREVIEW_SIGNATURE = None

import re
import struct
import subprocess
from xml.etree import ElementTree as ET
from zipfile import ZipFile
import zlib

from PIL import Image

HERE = Path(__file__).resolve().parent
HTML = 'map-gallery.html'
XLSX = 'anno1404-map-seeds.xlsx'
CACHE = '.anno-1404-cache.json'
CACHE_VERSION = 18
MAP_RENDER_VERSION = 18
WATER_COLOR = (54, 109, 124)
# The save stores little-endian signed 16-bit heights. Pillow's unsigned lookup
# maps the negative half to water without visiting every pixel in Python.
HEIGHT_LEVELS = bytes(0 if value == 0 or value >= 32768 else
                      1 if value < 340 else 2 if value < 1100 else 3 if value < 2500 else
                      4 if value < 4000 else 5 for value in range(65536))
# Verified against the installed base/Venice assets and German guids.txt.
NEUTRAL_BUILDINGS = {
    35320: 'Karawanserei', 35322: 'Raubritterburg', 35323: 'Grabungsstätte',
    35328: 'Bergkloster', 35329: 'Akademie der Weisen', 35330: 'Alter Baum',
    35331: 'Alchemistenturm', 35335: 'Wallfahrtsort', 35339: 'Assassinenfestung',
}
NEEDED = {'game2.xml', 'stats.xml', 'save.sww'}
SETTINGS = {
    'RandomMap': 'Zufallskarte beim Start', 'WorldSize': 'Weltgrösse', 'IslandSize': 'Inselgrösse', 'IslandDifficulty': 'Inselschwierigkeit',
    'Fertilities': 'Fruchtbarkeiten', 'Resources': 'Rohstoffe', 'NeutralBuildingAmount': 'Neutrale Gebäude',
    'CorsairStrength': 'Korsaren', 'Difficulty': 'Schwierigkeit', 'MissionDifficulty': 'Missionsschwierigkeit',
    'StartWithWarehouse': 'Kontor zu Beginn', 'StartShips': 'Startschiffe', 'StartCredit': 'Startkapital',
    'StartHonour': 'Startruhm', 'StartItems': 'Startitems', 'DiscoveredMap': 'Aufgedeckte Karte',
    'QuestFrequency': 'Auftragshäufigkeit', 'DemolitionReturn': 'Rückerstattung beim Abriss',
    'Disasters': 'Katastrophen', 'Espionage': 'Spionage', 'TownAcquisition': 'Ratsitze',
    'EnableTraderQuests': 'Händleraufträge', 'InitialPeaceTreaty': 'Friedensvertrag zu Beginn',
}
SETTINGS = {key: game_labels.name('anno1404', key, name) for key, name in SETTINGS.items()}
DISPLAY_SETTINGS = {
    ('StartSituation' if key == 'StartWithWarehouse' else
     'InitialTreaty' if key == 'InitialPeaceTreaty' else key):
    game_labels.name('anno1404', 'StartSituation' if key == 'StartWithWarehouse' else
                     'InitialTreaty' if key == 'InitialPeaceTreaty' else key)
    for key in SETTINGS if key not in {'StartShips', 'RandomMap', 'EnableTraderQuests'}
}
DISPLAY_SETTINGS.update({key: game_labels.name('anno1404', key) for key in VICTORY_KEYS})
MODES = {0: 'Endlosspiel', 1: 'Szenario', 4: 'Kampagne', 5: 'Szenario'}
DATE_COLUMNS = (8, 10, 14)
TIME_COLUMNS = (12, 13, 16)
HEADERS = [
    'Seed', 'Variante', 'Spielmodus', 'Editionen im Archiv', 'Kartenbild', 'Saves', 'Profile', 'KI-Gegner',
    'Ältester Save am', 'Ältester Save', 'Neuester Save am', 'Neuester Save', 'Spielzeit im neuesten Save',
    'Längste Spielzeit', 'Längste Spielzeit am', 'Save mit längster Spielzeit', 'Mehr Spielzeit im älteren Save',
    'Weltgrösse (Felder)', 'Bebaubare Inseln', *DISPLAY_SETTINGS.values(),
]
WIDTHS = [80, 120, 145, 215, 115, 70, 155, 265, 155, 190, 155, 190, 140, 120, 155, 190, 145, 135, 80]


def source_folders():
    return CONFIG.saves()


def read_archive(path):
    """Read RDA V2.0 entries. Active save archives use unencrypted blocks."""
    with path.open('rb') as file:
        size = os.fstat(file.fileno()).st_size

        def read(position, length):
            if not (0 <= position <= position + length <= size):
                raise ValueError('RDA-Bereich ausserhalb der Datei')
            file.seek(position)
            data = file.read(length)
            if len(data) != length:
                raise ValueError('RDA-Datei wurde während der Auswertung geändert')
            return data

        if read(0, 36).decode('utf-16le').rstrip('\0') != 'Resource File V2.0':
            raise ValueError('Unbekanntes Save-Archivformat')
        offset, = struct.unpack('<I', read(1044, 4))
        seen = set()
        entries = {}
        while offset not in (0xffffffff, size):
            if offset in seen or offset < 1048:
                raise ValueError('Ungültige RDA-Blockkette')
            seen.add(offset)
            flags, count, packed, plain, next_offset = struct.unpack('<5I', read(offset, 20))
            if flags & 2:
                raise ValueError('Verschlüsselter RDA-Block')
            if not flags & 8:
                resident = flags & 4
                start = offset - packed - (8 if resident else 0)
                directory = read(start, packed)
                if flags & 1:
                    directory = zlib.decompress(directory)
                if len(directory) != plain or plain != count * 540:
                    raise ValueError('Ungültiges RDA-Verzeichnis')
                payload = None
                for index in range(0, plain, 540):
                    name = directory[index:index+520].decode('utf-16le').partition('\0')[0].lower()
                    if name not in NEEDED:
                        continue
                    position, length, raw_length = struct.unpack_from('<III', directory, index+520)
                    if resident:
                        if payload is None:
                            stored, _ = struct.unpack('<II', read(offset-8, 8))
                            payload = read(start-stored, stored)
                            if flags & 1:
                                payload = zlib.decompress(payload)
                        data = payload[position:position+raw_length]
                    else:
                        data = read(position, length)
                        if flags & 1:
                            data = zlib.decompress(data)
                    entries[name] = data
            if NEEDED == entries.keys():
                return entries
            offset = next_offset
    raise ValueError('Save-Metadaten oder Kartendaten fehlen')


def unpack(data):
    if not data.startswith(b'ZZZZ'):
        return data
    expected, = struct.unpack_from('<I', data, 4)
    # The game can omit the zlib trailer. The wrapper declares the exact output size.
    decoder = zlib.decompressobj()
    expanded = decoder.decompress(data[8:], expected+1)
    if len(expanded) != expected:
        raise ValueError('Ungültige Länge der komprimierten Spielstanddaten')
    return expanded


def binary_fields(data):
    """Yield node paths and values from the BIN tree used by older Anno games."""
    end, = struct.unpack_from('<I', data, len(data)-4)
    if data[:4] != b'BIN ' or data[end:end+4] != b'MAP ' or data[-8:-4] != b'END ':
        raise ValueError('Unbekanntes BIN-Format')
    count, = struct.unpack_from('<I', data, end+4)
    pos = end+8
    names = {}
    for _ in range(count):
        length = data[pos]
        name = data[pos+1:pos+length].decode('utf-8', 'replace')
        pos += length+1
        code, = struct.unpack_from('<I', data, pos)
        names[code] = name
        pos += 4
    if pos != len(data)-8:
        raise ValueError('Ungültiges BIN-Wörterbuch')
    pos = 4
    stack = []
    view = memoryview(data)
    while pos < end:
        code, = struct.unpack_from('<i', data, pos)
        pos += 4
        if code == -1:
            stack.pop()
            continue
        length, = struct.unpack_from('<i', data, pos)
        pos += 4
        stop = data.index(0, pos, end) if length == -1 else pos + length
        if stop < pos or stop > end:
            raise ValueError('Ungültiges BIN-Feld')
        yield stack, names[code], view[pos:stop], length == -1
        stack.append(names[code])
        pos = stop + (length == -1)


def metadata_tree(raw):
    data = unpack(raw)
    if data.startswith(b'BIN '):
        root = ET.Element('Root')
        nodes = [root]
        for parents, name, value, is_text in binary_fields(data):
            del nodes[len(parents)+1:]
            node = ET.SubElement(nodes[-1], name)
            if value:
                node.text = bytes(value).decode('utf-8' if is_text else 'utf-16le', 'replace').strip('\0')
            nodes.append(node)
        return root

    out = bytearray(b'<Root>')
    pos = 0
    while (start := data.find(b'CDATA[', pos)) != -1:
        begin = start+10
        length, = struct.unpack_from('<I', data, start+6)
        end = begin+length
        if data[end:end+1] != b']':
            raise ValueError('Ungültiger CDATA-Abschnitt')
        out.extend(data[pos:start])
        tag = data[data.rfind(b'<', pos, start)+1:start-1]
        if tag in (b'Name', b'LevelName', b'Version', b'LevelFilename'):
            value = data[begin:end].decode('utf-16le', 'replace').strip('\0')
            out.extend(escape(value).encode('utf-8'))
        pos = end+1
    out.extend(data[pos:])
    out.extend(b'</Root>')
    # Game files use XML fragments with custom binary CDATA and occasional control characters.
    return ET.fromstring(re.sub(rb'[\x00-\x08\x0b\x0c\x0e-\x1f]', b'', out))


class SaveFields:
    """Retain only consumer-specific BIN nodes for one save, never a global cache."""

    def __init__(self, data, *, inventory=True, annotations=False):
        self.groups = {key: [] for key in ('land', 'players', 'quests', 'inventory', 'settlements', 'annotations')}
        island = ['WorldConfig', 'Islands', 'v']
        objects = ['WorldConfig', 'Objects', 'Handle', 'Objects', 'Object']
        players = ['WorldConfig', 'm_GameEngine', 'm_Players']
        world = ['WorldConfig', 'm_GameEngine', 'm_WorldManager']
        quests = ['WorldConfig', 'm_QuestManager', 'm_QuestPoolList', 'm_QuestPools', 'v', 'Quests']
        for index, (parents, name, raw, text) in enumerate(binary_fields(data)):
            if index % 50000 == 0:
                checkpoint()
            destinations = []
            is_island = parents[:len(island)] == island
            is_object = (parents == objects[:-1] and name == 'Object'
                         or parents == objects and name in ('m_ID', 'm_GUID', 'islandID', 'm_PlayerID'))
            is_player = parents[:len(players)] == players
            if (is_island or parents == ['WorldConfig'] and name in ('m_Width', 'm_Height')
                    or parents == ['WorldConfig', 'm_GOPManager', 'm_GRIDManager'] and name == 'm_HeightMap'):
                destinations.append('land')
            if is_player:
                destinations.append('players')
            if (parents == quests and name == 'Quest' or parents == quests+['Quest']
                    and name in ('QuestGUID', 'm_QuestID', 'm_StartTime', 'm_SubQuests', 'm_QuestState')):
                destinations.append('quests')
            if inventory:
                if is_island or is_object or parents[:2] == ['WorldConfig', 'ObjectConfigs']:
                    destinations.append('inventory')
                if (is_object or is_player or parents == ['WorldConfig', 'm_GameEngine'] and name == 'm_CurPlayerID'
                        or len(parents) == 4 and parents[:3] == world
                        and parents[3].startswith('Island_') and (name.startswith('m_CityName') or name == 'm_ResidentCount')
                        or len(parents) == 5 and parents[:3] == world and parents[3].startswith('Island_')
                        and parents[4].startswith('m_BuildingLists') and name == 'i'):
                    destinations.append('settlements')
            if annotations:
                if (is_player or is_object
                        or parents == objects and name in ('m_Position', 'Building', 'ThirdPartyObject')
                        or parents == ['WorldConfig', 'm_GameEngine'] and name == 'm_CurPlayerID'
                        or len(parents) == 5 and parents[:3] == world
                        and parents[3].startswith('Island_') and parents[4].startswith('Warehouse')
                        and name == 'm_KontorModuleStarted'):
                    destinations.append('annotations')
            if destinations:
                # binary_fields reuses its mutable parent stack.
                row = (list(parents), name, raw, text)
                for destination in destinations:
                    self.groups[destination].append(row)

    def reader(self, group):
        return lambda data: iter(self.groups[group])


def read_land(data, *, fields_reader=None):
    dimensions = {}
    islands = []
    island_path = ['WorldConfig', 'Islands', 'v', 'IslandConfig']
    keys = ('Filename', 'PositionX', 'PositionZ', 'Width', 'Height', 'Direction', 'Type', 'Clime')
    for parents, name, value, _ in (fields_reader or binary_fields)(data):
        if parents == ['WorldConfig'] and name in ('m_Width', 'm_Height'):
            dimensions[name] = int(bytes(value))
        if parents == island_path and name in keys:
            island[name] = bytes(value).decode('utf-8', 'replace').lower().replace('\\', '/')
        if name == 'IslandConfig' and parents == island_path[:-1]:
            island = {}
            islands.append(island)
        if name == 'm_HeightMap' and parents == ['WorldConfig', 'm_GOPManager', 'm_GRIDManager']:
            width, height = dimensions['m_Width'], dimensions['m_Height']
            if width <= 0 or height <= 0 or len(value) != 2*width*height:
                raise ValueError('Ungültige Grösse des Höhenrasters')
            layout = sorted(tuple(i.get(k, '') for k in keys) for i in islands if i.get('Filename'))
            if not layout:
                layout = [hashlib.sha256(value).hexdigest()]
            return width, height, layout, value
    raise ValueError('Höhenraster fehlt')


def oriental_mask(width, height, islands):
    """Use saved climate bounds; ambiguous overlapping land retains its original palette."""
    from PIL import ImageDraw
    mask = Image.new('L', (width, height))
    draw = ImageDraw.Draw(mask)
    bounds = []
    for island in islands:
        if not isinstance(island, (tuple, list)) or len(island) != 8:
            continue
        try:
            x, y, w, h = map(int, island[1:5])
        except (ValueError, TypeError):
            continue
        if w > 0 and h > 0:
            bounds.append((island[7] == '1', (x, y, x+w-1, y+h-1)))
    for oriental, box in sorted(bounds, reverse=True):
        draw.rectangle(box, fill=255 if oriental else 0)
    return mask


def terrain_image(width, height, value, islands=(), *, previews=None):
    """Colour the saved height raster before applying the map projection."""
    return _terrain_layers(width, height, value, islands, previews)[1]


def _terrain_layers(width, height, value, islands, previews):
    """Prepare height colours once, retaining the unchanged projection reference."""
    levels = Image.frombytes('I', (width, height), value.tobytes(), 'raw', 'I;16').point(HEIGHT_LEVELS, 'L')
    image = levels.convert('P')
    image.putpalette([*WATER_COLOR, 203, 183, 129, 116, 151, 85,
                      85, 119, 66, 115, 113, 82, 161, 148, 113])
    oriental = image.copy()
    oriental.putpalette([*WATER_COLOR, 203, 183, 129, 192, 163, 104,
                         177, 146, 90, 151, 133, 97, 176, 160, 126])
    image = Image.composite(oriental.convert('RGB'), image.convert('RGB'),
                            oriental_mask(width, height, islands))
    registration = image
    if previews is not None:
        image = image.copy()
        land = levels.point([0] + [255] * 255)
        for island in islands:
            if not isinstance(island, (tuple, list)) or len(island) != 8:
                continue
            filename, x, y, w, h, direction, _, _ = island
            x, y, w, h, direction = map(int, (x, y, w, h, direction or 0))
            if w <= 0 or h <= 0 or direction not in range(4):
                continue
            try:
                asset = previews.image(filename)
            except (OSError, ValueError, struct.error, zlib.error) as error:
                logging.getLogger(__name__).warning('Inselgrafik nicht verfügbar: %s: %s', filename, error)
                continue
            if asset is not None:
                # Original previews have downward Y; saved directions rotate clockwise.
                asset = asset.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
                asset = asset.rotate(-90 * direction, expand=True).resize((w, h), Image.Resampling.LANCZOS)
                # The saved coast is authoritative; preview water never covers neighbours.
                from PIL import ImageChops
                red, green, blue = asset.split()
                valid = ImageChops.lighter(ImageChops.lighter(red, green), blue).point(lambda v: 255 if v > 32 else 0)
                mask = ImageChops.multiply(land.crop((x, y, x+w, y+h)), valid)
                image.paste(asset, (x, y), mask)
    return registration, image


def _project_terrain(image):
    image = image.transpose(Image.Transpose.ROTATE_180)
    image = image.rotate(45, resample=Image.Resampling.BICUBIC, expand=True, fillcolor=WATER_COLOR)
    return image.transpose(Image.Transpose.FLIP_LEFT_RIGHT)


def projected_position(position, width, height, rotated_size, view_box, rendered_size):
    """Match the rotated, horizontally mirrored terrain and its cropped viewport."""
    from math import sqrt
    dx, dy = (width-1)/2-position[0], (height-1)/2-position[1]
    x = (rotated_size[0]-1)/2-(dx+dy)/sqrt(2)
    y = (dy-dx)/sqrt(2)+(rotated_size[1]-1)/2
    return tuple((coordinate-origin+0.5)*rendered/extent-0.5+(1000-rendered)//2
                 for coordinate, origin, extent, rendered
                 in zip((x, y), view_box[:2], view_box[2:], rendered_size))


def draw_map(target, width, height, value, annotations=None, *, islands=(), seed=None, save_name='', inventory=None, previews=None):
    registration, image = _terrain_layers(width, height, value, islands, previews)
    same_layer = registration is image
    image = _project_terrain(image)
    rotated_size = image.size
    from PIL import ImageChops
    registration = image if same_layer else _project_terrain(registration)
    bounds = ImageChops.difference(registration, Image.new('RGB', registration.size, WATER_COLOR)).getbbox()
    view_box = (0, 0, *rotated_size)
    if bounds:
        left, top, right, bottom = bounds
        side = max(right-left, bottom-top)
        side += 2*max(12, round(side*0.04))
        view_box = ((left+right-side)//2, (top+bottom-side)//2, side, side)
        cropped = Image.new('RGB', (side, side), WATER_COLOR)
        cropped.paste(image, (-view_box[0], -view_box[1]))
        image = cropped
    image.thumbnail((1000, 1000), Image.Resampling.LANCZOS)
    square = Image.new('RGB', (1000, 1000), WATER_COLOR)
    square.paste(image, ((1000-image.width)//2, (1000-image.height)//2))
    if annotations is None:
        square.save(target, optimize=True)
        return
    from PIL import ImageDraw, ImageFont
    try:
        font = ImageFont.truetype('segoeui.ttf', 23)
        number_font = ImageFont.truetype('segoeuib.ttf', 15)
    except OSError:
        font, number_font = ImageFont.load_default(size=23), ImageFont.load_default(size=15)
    canvas = Image.new('RGB', (1048, 1100), '#483a2b')
    canvas.paste(square, (24, 56))
    draw = ImageDraw.Draw(canvas)
    draw_map_title(draw, 'Anno 1404', seed, save_name, font, (24, 14), 1000, 'white')
    from shared.anno_island_inventory import count_caption
    draw.text((24, 1067), count_caption(inventory), font=number_font, fill='#e0d1b6')
    def point(position):
        x, y = projected_position(position, width, height, rotated_size, view_box, image.size)
        return 24+x, 56+y
    markers = [(entry, *point(entry['position'])) for entry in annotations['markers']]
    draw_markers(draw, markers, number_font)
    variants = ownership_variants(target.name, annotations)
    own_color = next((a['color'] for a in annotations['areas'] if a['owner'] == annotations['own_id']), None)
    players = {a['owner']: dict(name=a['name'], color=a['color']) for a in annotations['areas']
               if a['owner'] != annotations['own_id']}
    legend_reserve = (['Eigene Inseln'] if own_color else []) + [players[p]['name'] for p in sorted(players)]
    for kind, name in {'base': target.name, **variants}.items():
        own, others = kind in ('owned-src', 'players-src'), kind in ('others-src', 'players-src')
        variant = canvas.copy()
        variant_draw = ImageDraw.Draw(variant)
        for area in annotations['areas']:
            is_own = area['owner'] == annotations['own_id']
            if (own and is_own) or (others and not is_own):
                draw_owned_flag(variant_draw, point(area['position']), area['color'])
        sheet = landscape_sheet(variant, (24, 56, 1024, 1056), markers, font, '#483a2b', WATER_COLOR,
                                own_color if own else None,
                                other_players=[players[p] for p in sorted(players)] if others else (),
                                legend_reserve=legend_reserve)
        from shared.anno_island_geometry import set_projection
        set_projection(inventory, sheet.size, point)
        sheet.save(target.parent/name, optimize=True)


def ownership_variants(filename, annotations):
    """Prepare only views with actually resolved ownership markers."""
    own = any(a['owner'] == annotations['own_id'] for a in annotations['areas'])
    others = any(a['owner'] != annotations['own_id'] for a in annotations['areas'])
    stem = Path(filename).stem
    return {key: stem+suffix+'.png' for key, suffix, enabled in (
        ('owned-src', '-owned', own), ('others-src', '-others', others), ('players-src', '-players', own and others))
            if enabled}


def map_annotations(data, configured_players, width, height, *, fields_reader=None):
    """Join live players and started island kontors to stationary owned buildings."""
    own_id, current, obj = None, None, None
    players, objects, ports = [], [], set()
    player_path = ['WorldConfig', 'm_GameEngine', 'm_Players']
    object_path = ['WorldConfig', 'Objects', 'Handle', 'Objects']
    for parents, name, value, is_text in (fields_reader or binary_fields)(data):
        text = bytes(value).decode('utf-8', 'replace') if is_text else None
        if parents == ['WorldConfig', 'm_GameEngine'] and name == 'm_CurPlayerID':
            own_id = int(text)
        if parents == player_path and name == 'i':
            current = {}
            players.append(current)
        elif current is not None and parents == player_path+['i']:
            if name in ('m_PlayerID', 'm_Type', 'm_NationID', 'm_Color', 'm_IsPlayerActive'):
                current[name] = int(text)
            elif name == 'm_Name':
                current['name'] = bytes(value).decode('utf-8' if is_text else 'utf-16le', 'replace').strip('\0')
        if (len(parents) == 5 and parents[:3] == ['WorldConfig', 'm_GameEngine', 'm_WorldManager']
                and parents[3].startswith('Island_') and parents[4].startswith('Warehouse')
                and name == 'm_KontorModuleStarted' and text == '1'):
            ports.add((int(parents[3][7:]), int(parents[4][9:])))
        if parents == object_path and name == 'Object':
            obj = dict(owner=0, building=False, third_party=False)
            objects.append(obj)
        elif obj is not None and parents == object_path+['Object']:
            if name == 'm_PlayerID':
                obj['owner'] = int(text)
            elif name == 'm_GUID':
                obj['guid'] = int(text)
            elif name == 'islandID':
                obj['island'] = int(text)
            elif name == 'm_Position' and len(value) == 24:
                x, y, _ = struct.unpack('<3q', value)
                if 0 <= x/4096 < width and 0 <= y/4096 < height:
                    obj['position'] = [x/4096, y/4096]
            elif name == 'Building':
                obj['building'] = True
            elif name == 'ThirdPartyObject':
                obj['third_party'] = True
    by_id = {p['m_PlayerID']: p for p in players if p.get('m_IsPlayerActive') and 'm_PlayerID' in p}
    if by_id.get(own_id, {}).get('m_Type') != 1:
        own_id = None
    areas, markers = [], []
    buildings = defaultdict(list)
    for obj in objects:
        if obj['building'] and 'position' in obj:
            buildings[obj.get('island'), obj['owner']].append(obj['position'])
    for island, owner in sorted(ports):
        player = by_id.get(owner, {})
        kind, nation = player.get('m_Type'), player.get('m_NationID')
        role = ('pirate' if nation == 4 else 'trader' if nation in (1, 2, 18) else None) if kind == 3 else None
        is_player = owner == own_id or (owner in configured_players and kind in (1, 2))
        if not (role or is_player):
            continue
        points = buildings[island, owner]
        if not points:
            continue
        center = [sum(p[axis] for p in points)/len(points) for axis in (0, 1)]
        anchor = min(points, key=lambda p: sum((p[axis]-center[axis])**2 for axis in (0, 1)))
        if role and player.get('name'):
            markers.append(dict(role=role, name=player['name'], position=anchor))
        elif is_player and 'm_Color' in player and (owner == own_id or player.get('name')):
            areas.append(dict(island=island, owner=owner, position=anchor,
                              color=f'#{player["m_Color"] & 0xffffff:06x}', name=player.get('name', '')))
    neutral_sites = {}
    for obj in objects:
        player = by_id.get(obj['owner'], {})
        building = NEUTRAL_BUILDINGS.get(obj.get('guid'))
        if (building and obj['building'] and obj['third_party'] and 'position' in obj
                and player.get('m_Type') == 4 and player.get('name')):
            key = (obj.get('island', -1), obj['guid'], obj['owner'], tuple(obj['position']))
            neutral_sites[key] = dict(role='barter', name=f"{building} · {player['name']}",
                                      position=obj['position'])
    markers.extend(neutral_sites[key] for key in sorted(neutral_sites))
    return dict(own_id=own_id, areas=areas, markers=markers)


def digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def read_settings(game):
    """Read setup values, preserving the literal nested disaster bitset."""
    settings = {key: game.findtext(f'.//{key}', '').strip() for key in SETTINGS}
    bitset = game.find('.//Disasters/bitsetString')
    if bitset is not None:
        settings['Disasters'] = (bitset.text or '').strip()
    return settings


def display_settings(game, settings):
    """Resolve menu groups while retaining original fields for variant identity."""
    result = {key: settings.get(key, '') for key in DISPLAY_SETTINGS}
    result.update({key: value for key, value in settings.items()
                   if key in {'VictoryEmperorQuests', 'VictorySultanQuests'}})
    warehouse, ships = settings.get('StartWithWarehouse', ''), settings.get('StartShips', '')
    result['StartSituation'] = f'{warehouse}:{ships}' if warehouse or ships else ''
    # The legacy peace-duration field does not encode the selected treaty.
    result['InitialTreaty'] = game.findtext('.//m_InitialTreaty', '').strip()
    disasters = game.find('.//Disasters')
    if disasters is not None and not len(disasters) and not (disasters.text or '').strip():
        result['Disasters'] = '0'
    return game_labels.applicable_1404_settings(result, game.findtext('.//GameType', ''))


def computer_profile_names(configured, data, *, fields_reader=None):
    """Resolve unnamed metadata profiles against the saved runtime participants."""
    names, unresolved = {}, []
    for player in configured:
        role = (player.findtext('Type/PlayerType') or player.findtext('Type', '')).strip()
        profile = player.findtext('Profile', '').strip()
        name = player.findtext('Name', '').strip()
        if role not in ('2', 'Computer') or not (profile or name):
            continue
        key = profile or name
        names[key] = name or f'Profil {profile}'
        if not name:
            unresolved.append((key, player.findtext('PlayerId', '').strip(), profile))
    if not unresolved:
        return names

    player_path = ['WorldConfig', 'm_GameEngine', 'm_Players']
    participants, current = [], None
    for parents, field, raw, is_text in (fields_reader or binary_fields)(data):
        if parents == player_path and field == 'i':
            current = {}
            participants.append(current)
        elif current is not None and parents[:len(player_path)] != player_path:
            break
        elif current is not None and parents == player_path+['i']:
            if field in ('m_PlayerID', 'm_ProfileGUID', 'm_Name'):
                current[field] = bytes(raw).decode('utf-8' if is_text else 'utf-16le', 'replace').strip('\0').strip()

    for key, identity, profile in unresolved:
        candidates = [p for p in participants if p.get('m_ProfileGUID') == profile
                      and (not identity or p.get('m_PlayerID') == identity)]
        found = {p['m_Name'] for p in candidates if p.get('m_Name')}
        if len(found) == 1:
            names[key] = found.pop()
    return names


def scenario_title(game, mode):
    """Resolve explicit or verified scenario titles without guessing from save names."""
    if mode not in (1, 5):
        return '', ''
    explicit = game.findtext('.//LevelName', '').strip()
    if explicit:
        return explicit, ''
    choices = game_labels.resources()[0]['anno1404']['ScenarioName']['values']
    key = f"{mode}:{game.findtext('.//GameTypeVariation', '').strip()}"
    level = game.findtext('.//LevelFilename', '').strip().replace('\\', '/').lower()
    level_keys = [k for k, entry in choices.items() if entry.get('level_filename') == level]
    if key in choices:
        if level_keys and key not in level_keys:
            return '', ''
    elif mode == 1 and len(level_keys) == 1:
        key = level_keys[0]
    else:
        return '', ''
    return game_labels.value('anno1404', 'ScenarioName', [key]), key


def read_save(path, stage, output, *, redraw=False, render=True, image_names=None, metadata_only=False):
    """Read full details by default; metadata-only reads are for history grouping."""
    if metadata_only and render:
        raise ValueError('Metadata-only reads cannot render maps')
    files = read_archive(path)
    game = metadata_tree(files['game2.xml'])
    stats = metadata_tree(files['stats.xml'])
    version = stats.findtext('.//Version', '').strip()
    match = re.search(r'v?(\d+)', version)
    major = int(match[1]) if match else None
    seed = int(game.findtext('.//Seed'))
    mode = int(game.findtext('.//GameType'))
    duration = int(stats.findtext('.//PlayingTimeMilliSec'))
    players = game.findall('.//PlayerInfos/i') or game.findall('.//FactionInfos/i')
    profiles = []
    for player in players:
        role = (player.findtext('Type/PlayerType') or player.findtext('Type', '')).strip()
        name = player.findtext('Name', '').strip()
        if role in ('1', 'Human') and name:
            profiles.append(name)
    settings = read_settings(game)
    difference = game.findtext('.//GameTypeVariation', '')
    scenario = game.findtext('.//ScenarioID', '')
    scenario_name, scenario_key = scenario_title(game, mode)
    raw = unpack(files['save.sww'])
    saved_fields = SaveFields(raw, inventory=not metadata_only, annotations=render)
    if mode == 0:
        settings.update(read_victory_conditions(raw, saved_fields.reader('quests')))
    computer_names = computer_profile_names(players, raw, fields_reader=saved_fields.reader('players'))
    computers = sorted(computer_names.values())
    width, height, islands, elevations = read_land(raw, fields_reader=saved_fields.reader('land'))
    from shared.anno_island_inventory import legacy_inventory
    try:
        island_inventory = None if metadata_only else legacy_inventory(
            raw, saved_fields.reader('inventory'), settlement_fields=saved_fields.reader('settlements'))
    except (ValueError, KeyError, IndexError, struct.error):
        # Preserve a readable map when its optional inventory cannot be decoded.
        island_inventory = None
    configured_players = {int(p.findtext('PlayerId')) for p in players if (p.findtext('PlayerId') or '').isdigit()}
    map_key = digest([width, height, islands])
    # Identical settings and island placements can span several editions and several campaigns.
    variant = digest([mode, seed, difference, scenario if mode != 0 else '', map_key, {k: v for k, v in settings.items() if k != 'RandomMap'}, sorted(computer_names)])
    image, variants = None, {}
    if render:
        annotations = map_annotations(raw, configured_players, width, height,
                                      fields_reader=saved_fields.reader('annotations'))
        previews, signature = island_previews()
        image = f'map-images/{digest([map_key, MAP_RENDER_VERSION, signature, annotations, seed, path.name])[:24]}.png'
        if image_names is not None:
            image = 'map-images/' + image_names.name(variant, Path(image).name)
        variants = {key: 'map-images/'+name for key,name in ownership_variants(Path(image).name, annotations).items()}
        draw_map(stage/image, width, height, elevations, annotations, islands=islands, seed=seed, save_name=path.name, inventory=island_inventory, previews=previews)
    return {
        'content': hashlib.sha256(files['save.sww']).hexdigest(),
        'variant': variant, 'map': image, 'map_variants': variants, 'seed': seed, 'mode': mode,
        'modeLabel': ('Kampagne · Kapitel ' + str(int(difference)+1) if mode == 4 and difference.isdigit()
                      else f'Szenario · {scenario_name}' if scenario_name
                      else MODES.get(mode, f'Spielmodus {mode}')),
        'scenario_name': scenario_name, 'scenario_key': scenario_key,
        'edition': ('History Edition' if major is not None and major >= 3 else
                    'Venedig' if major == 2 else 'Anno 1404' if major == 1 else (version or 'Unbekannt')),
        'settings': settings, 'display_settings': display_settings(game, settings),
        'world': f'{width} × {height}', 'islands': island_inventory['counts']['buildable'] if island_inventory else None,
        'island_inventory': island_inventory,
        'duration': duration, 'profiles': list(dict.fromkeys(profiles)) or ['Unbekannt'], 'computers': computers,
        'game': game.findtext('.//gameId', '') or '0', 'chapter': difference,
    }


def preview_image_names(save):
    variants = save.get('map_variants', {})
    if not isinstance(variants, dict):
        return set()
    names = set()
    for link in (save.get('map'), *variants.values()):
        if not isinstance(link, str):
            return set()
        path = Path(link)
        if path.parent != Path('map-images') or path.suffix != '.png':
            return set()
        names.add(path.name)
    return names


def collect(sources, stage, output, refresh):
    image_names = MapImageNames('anno1404', output)
    cache_path = cached_report_file('anno1404', output, CACHE)
    cache = read_report_cache(cache_path, dict, refresh=refresh)
    # Re-read mode-dependent display metadata; raw variant inputs stay unchanged.
    redraw = refresh or cache.get('version') != CACHE_VERSION
    redraw_images = (refresh or cache.get('renderer') != MAP_RENDER_VERSION or cache.get('stable_images') != 1
                     or cache.get('preview_signature') != island_previews()[1])
    old = {} if redraw else report_cache_entries(cache, cache_path)
    current = {}
    by_content = {}
    failures = []
    paths = sorted({p.resolve() for folder in sources if folder.is_dir()
                    for p in folder.rglob('*.sww') if p.is_file()})
    report_progress('scan', 0, len(paths))
    for index, path in enumerate(paths, 1):
        checkpoint()
        try:
            stat = path.stat()
            fingerprint = [stat.st_mtime_ns, stat.st_size]
            item = old.get(str(path))
            cached_data = item.get('data') if isinstance(item, dict) else None
            valid_data = isinstance(cached_data, dict) and {'content', 'variant', 'map'} <= cached_data.keys()
            if not valid_data or item.get('fingerprint') != fingerprint:
                if str(path) in old and not valid_data:
                    print(f'Ungültige Scan-Zwischendaten werden neu gelesen: {path.name}', file=sys.stderr)
                item = {'fingerprint': fingerprint, 'details_version': None,
                        'data': read_save(path, stage, output, render=False, metadata_only=True)}
            current[str(path)] = item
            save = dict(item['data'], path=str(path), name=path.name, timestamp=stat.st_mtime)
            existing = by_content.get(save['content'])
            # A copied or imported save must not inflate the total or change its observed first date.
            if existing is None or (save['timestamp'], save['path']) < (existing['timestamp'], existing['path']):
                by_content[save['content']] = save
        except (OSError, ValueError, KeyError, TypeError, IndexError, struct.error, ET.ParseError, zlib.error) as error:
            current.pop(str(path), None)
            failures.append(f'{path} | {type(error).__name__}: {error}')
        if index % 50 == 0:
            print(f'{index}/{len(paths)} Dateien geprüft.', flush=True)
        report_progress('scan', index, len(paths))
    diagnostics = output_cache_directory('anno1404', 'reports', output) / 'anno1404-errors.txt'
    if failures:
        diagnostics.parent.mkdir(parents=True, exist_ok=True)
        diagnostics.write_text('\n'.join(failures)+'\n', encoding='utf-8')
        print(f'Warnung: {len(failures)} nicht lesbare Spielstände übersprungen. Siehe {diagnostics}.', flush=True)
    else:
        diagnostics.unlink(missing_ok=True)
    if not by_content:
        raise ValueError('Keine lesbaren .sww-Dateien in den Anno-1404-Spielstandordnern gefunden.')
    latest = {}
    for save in by_content.values():
        previous = latest.get(save['variant'])
        if previous is None or (save['timestamp'], save['path']) > (previous['timestamp'], previous['path']):
            latest[save['variant']] = save
    report_progress('maps', 0, len(latest))
    reused = {}
    for index, save in enumerate(latest.values(), 1):
        checkpoint()
        entry = current[save['path']]
        names = preview_image_names(save)
        digests = entry.get('image_digests')
        inventory = save.get('island_inventory') or {}
        # Legacy full entries carry their inventory version (or the original
        # version 6 for unavailable inventories); metadata-only entries do not.
        details_version = entry.get('details_version', inventory.get('version', 6))
        if (redraw_images or details_version != INVENTORY_VERSIONS['anno1404']
                or inventory and inventory.get('version') != INVENTORY_VERSIONS['anno1404']
                or not isinstance(digests, dict) or names != digests.keys() or not map_images_match(output, digests)):
            data = read_save(Path(save['path']), stage, output, redraw=redraw_images, image_names=image_names)
            if data['content'] != save['content'] or data['variant'] != save['variant']:
                raise ValueError('Spielstand wurde während der Kartenerstellung geändert')
            save.update(data)
            digests = {name: image_digest(stage / 'map-images' / name) for name in sorted(preview_image_names(data))}
            entry.update(data=data, details_version=INVENTORY_VERSIONS['anno1404'], image_digests=digests)
        else:
            reused.update(digests)
        report_progress('maps', index, len(latest))
    image_names.write(stage)
    write_reused_map_images(stage, reused)
    (stage/CACHE).write_text(json.dumps({'version': CACHE_VERSION, 'renderer': MAP_RENDER_VERSION, 'stable_images': 1,
                                        'preview_signature': island_previews()[1],
                                        'files': current}, ensure_ascii=False), encoding='utf-8')
    return list(by_content.values()), len(paths) - len(failures)


def campaign_key(save):
    return digest([save['game'], save['variant'], sorted(save['profiles'])])


def report(saves, file_count, sources, statistics=None):
    by_variant = defaultdict(list)
    best_per_game = {}
    for save in saves:
        by_variant[save['variant']].append(save)
        # The game reuses IDs between different maps; include the map and full setup.
        game = (save['game'], save['variant'], tuple(sorted(save['profiles'])))
        key = (save['duration'], save['timestamp'], save['path'])
        if game not in best_per_game or key > best_per_game[game][0]:
            best_per_game[game] = (key, save['profiles'][0])
    totals = Counter()
    counts = Counter()
    for (duration, _, _), profile in best_per_game.values():
        totals[profile] += duration
        counts[profile] += 1

    def date(stamp):
        local = datetime.fromtimestamp(stamp)
        return (local-datetime(1899, 12, 30)).total_seconds()/86400

    rows = []
    for key, members in by_variant.items():
        members.sort(key=lambda v: (v['timestamp'], v['path']))
        first, last = members[0], members[-1]
        longest = max(members, key=lambda v: (v['duration'], v['timestamp'], v['path']))
        profiles = sorted({name for save in members for name in save['profiles']})
        editions = sorted({save['edition'] for save in members})
        seed = last['seed'] if last['seed'] or last['mode'] == 0 else None
        diff = max(0, longest['duration']-last['duration'])
        shown_settings = game_labels.applicable_1404_settings(
            last.get('display_settings', last['settings']), last['mode'])
        values = [
            seed, 'V-' + key[:8].upper(), last['modeLabel'], ', '.join(editions), 'Inselkarte öffnen',
            len(members), ', '.join(profiles), ', '.join(last['computers']),
            date(first['timestamp']), first['name'], date(last['timestamp']), last['name'],
            last['duration']/86400000, longest['duration']/86400000, date(longest['timestamp']),
            longest['name'], diff/86400000 if diff else None, last['world'], last['islands'],
            *(game_labels.value('anno1404', k, [shown_settings[k]]) if shown_settings.get(k) else None
              for k in DISPLAY_SETTINGS),
        ]
        campaign_statistics = [statistics[campaign] for campaign in sorted({campaign_key(save) for save in members})
                               if statistics and campaign in statistics]
        totals_row = variant_totals(campaign_statistics, len(members))
        rows.append({'values': values, 'mode': last['mode'], 'source': last['path'],
                     'island_inventory': last.get('island_inventory'),
                     'scenario_name': last.get('scenario_name', ''), 'scenario_key': last.get('scenario_key', ''),
                     'image': last['map'], 'map_variants': last.get('map_variants', {}), 'editions': editions, 'profiles': profiles,
                     'timestamp': last['timestamp'], 'oldest': first['timestamp'], 'longest': longest['duration'],
                     'settings': dict(zip(DISPLAY_SETTINGS.values(), values[19:])), 'raw_settings': last['settings'],
                     'display_settings': shown_settings,
                     'paths': [first['path'], last['path'], longest['path']],
                     'statistics': campaign_statistics, 'totals': totals_row})
    rows.sort(key=lambda row: (-row['timestamp'], row['values'][1]))
    note = (f'{len({save["seed"] for save in saves if save["seed"] or save["mode"] == 0})} Seeds · '
            f'{len(rows)} Kartenvarianten · {len(saves)} Spielstände'
            + (f'  ·  {file_count-len(saves)} identische Kopien zusammengefasst' if file_count != len(saves) else ''))
    updated = datetime.now().strftime('%d.%m.%Y %H:%M')
    ranking = [(name, counts[name], ms) for name, ms in sorted(totals.items(), key=lambda pair: (-pair[1], pair[0]))]
    return {
        'headers': HEADERS, 'widths': WIDTHS, 'dates': DATE_COLUMNS, 'times': TIME_COLUMNS, 'rows': rows,
        'ranking': ranking, 'note': note, 'updated': updated, 'total': duration_label(sum(totals.values())),
        'sources': [str(source) for source in sources if source.is_dir()],
        'editions': dict(Counter(save['edition'] for save in saves)),
    }


def duration_label(ms):
    seconds = round(ms / 1000)
    hours, remainder = divmod(seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    return f'{hours}:{minutes:02}:{seconds:02}'


def write_html(stage, payload):
    (stage / HTML).write_text(render_grid_page(payload, duration_label), encoding='utf-8')


def write_excel(stage, payload):
    from anno1404.tools.anno_excel_export import write_workbook
    write_workbook(stage/XLSX, payload)


def publish(stage, output):
    checkpoint()
    publish_map_report('anno1404', stage, output, output / XLSX)


def configure(settings):
    """Bind one explicit configuration within this game worker process."""
    global CONFIG, PREVIEWS, PREVIEW_SIGNATURE
    if settings.game != 'anno1404':
        raise ValueError('Die Einstellungsdatei gehört nicht zu anno1404.')
    checkpoint()
    settings.validate('analyze')
    CONFIG = settings
    PREVIEWS = PREVIEW_SIGNATURE = None


def island_previews():
    """Optional installed graphics; demos explicitly retain the portable height map."""
    global PREVIEWS, PREVIEW_SIGNATURE
    if PREVIEW_SIGNATURE is None:
        PREVIEW_SIGNATURE = 'heightmap'
        if CONFIG is not None and CONFIG.values.get('map_style', 'auto') != 'heightmap':
            folder = CONFIG.path('game_data')
            if folder is not None and (folder/'data0.rda').is_file():
                from shared.anno_legacy_assets import IslandPreviews
                try:
                    PREVIEWS = IslandPreviews(folder, output_cache_directory('anno1404', 'reports', CONFIG.report_output))
                    PREVIEW_SIGNATURE = PREVIEWS.signature
                except (OSError, ValueError, struct.error, zlib.error) as error:
                    logging.getLogger(__name__).warning('Inselgrafiken nicht verfügbar: %s', error)
    return PREVIEWS, PREVIEW_SIGNATURE


def run(settings, *, rescan=False):
    """Generate outputs from explicit settings without parsing process arguments."""
    main(['--rescan'] if rescan else [], settings=settings)
    return settings.report_output / 'map-gallery.html'


def main(argv=None, *, settings=None):
    configure(settings if settings is not None else settings_for('anno1404'))
    import msvcrt

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save-folder', type=Path, action='append', help='Zusätzlicher Ordner mit Anno-1404-Saves')
    parser.add_argument('--output', type=Path, default=CONFIG.report_output)
    parser.add_argument('--rescan', action='store_true')
    args = parser.parse_args(argv)
    report_cache = output_cache_directory('anno1404', 'reports', args.output)
    with reserve_paths([CONFIG.output, args.output, CONFIG.log_output, report_cache]):
        CONFIG.validate('analyze')
        protect_output(args.output, CONFIG.all_sources()+(args.save_folder or []))
        protect_output(report_cache, CONFIG.all_sources()+(args.save_folder or []))
        output = args.output.resolve()
        output.mkdir(parents=True, exist_ok=True)
        sources = sorted(set(source_folders()) | {p.resolve() for p in (args.save_folder or [])})
        report_cache.mkdir(parents=True, exist_ok=True)
        with (report_cache/'analysis.lock').open('a+b') as lock:
            try:
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            except OSError as error:
                raise ValueError('Die Auswertung läuft in diesem Ordner bereits.') from error
            with temporary_directory(prefix='.anno-1404-') as temp:
                stage = Path(temp)
                (stage/'map-images').mkdir()
                saves, count = collect(sources, stage, output, args.rescan)
                statistics, statistics_cache = collect_statistics(
                    [dict(campaign=campaign_key(save), path=Path(save['path']), source=save['name'],
                          profile=', '.join(save['profiles']), seed=save['seed'], stamp=save['timestamp'], play_ms=save['duration'])
                     for save in saves], Statistics1404(read_archive, unpack, binary_fields, metadata_tree),
                    cached_report_file('anno1404', output, 'anno1404-statistics.json'), ZoneInfo(CONFIG.zone), args.rescan)
                (stage/'anno1404-statistics.json').write_text(json.dumps(statistics_cache,ensure_ascii=False),encoding='utf-8')
                payload = report(saves, count, sources, statistics)
                report_progress('reports')
                write_html(stage, payload)
                write_excel(stage, payload)
                with ZipFile(stage/XLSX) as archive:
                    if archive.testzip():
                        raise ValueError('Excel-Datei ist unvollständig.')
                publish(stage, output)
            (output/'anno1404-errors.txt').unlink(missing_ok=True)
        print(payload['note'])
        print('Editionen: ' + ', '.join(f'{k} ({v})' for k, v in sorted(payload['editions'].items())))
        print(f'Excel, HTML und Kartenbilder: {output}')



if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(f'Aktualisierung abgebrochen: {error}', file=sys.stderr)
        sys.exit(1)
