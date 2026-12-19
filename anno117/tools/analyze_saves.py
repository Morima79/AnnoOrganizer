'Update Excel reports and island galleries from local Anno 117 saves.'
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from functools import lru_cache
from hashlib import sha256
from html import escape
from io import BytesIO
import json
import os
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from shared.anno_settings import settings_for, protect_output, user_cache_directory, output_cache_directory
from shared.anno_execution import checkpoint, report_progress
from shared.anno_output_lock import reserve_paths
from shared.anno_output_transaction import temporary_directory, publish_files, cached_report_file, publish_map_report, MapImageNames
import shared.anno_game_settings as game_labels
from shared.anno_map_catalog import render_card, render_catalog_page
from shared.anno_map_markers import island_role_117, special_island_data, draw_markers, draw_owned_flag, landscape_sheet, draw_map_title
from shared.anno_map_variants import campaign_variants, latest_known_values, map_variant_identity
from shared.anno_save_summary import collect_statistics, variant_totals
from shared.anno_save_statistics import FileDBStatistics, single_header_value
from shared.anno_save_sources import account_and_archive_saves
CONFIG = None

from shared.anno_profile_playtime import profile_name, profile_playtime, ranking_html
import struct
import sys

from shared.anno_file_formats import fields, members, rda_index, read_asset, val

HERE = Path(__file__).resolve().parent
ACCOUNT = None
ARCHIVE = None
ARCHIVE_SAVE_PREFIX = '/archive/'
GAME = None
REGIONS = {3245: 'Latium', 6627: 'Albion', 149679: 'Aegyptus'}
# German labels from config.rda (assets.xml and texts_german.xml).
DLC_NAMES = {67902:'Verheißung des Vulkans', 67903:'Das Hippodrom', 67904:'Erwachen des Deltas'}
RIVALS = {31099:'Dorian', 31100:'Tarragon', 31101:'Licia Ma'}
EMPERORS = {31637:'Gnaeus Firmius Calidus', 31721:'Kaiser Lucius Augustus', 31722:'Julia Augusta'}
VALUE_NAMES = {'DefaultStartProvince': REGIONS, 'ActiveDLCs': DLC_NAMES,
               'DefaultSecondParties': RIVALS, 'SetupStartEmperor': EMPERORS}
DETAIL_LABELS = {'DefaultSecondParties':'Rivalen (Standard)', 'SetupStartEmperor':'Kaiser',
                 'EnableCampaign':'Kampagne', 'GameSeed':'Seed'}
GEO_SETTINGS = {
    'SetupMapTemplateType':'Kartentyp', 'SetupStartSession':'Weltgrösse',
    'SetupStartSessionIslandSize':'Inselgrösse', 'SetupStartSessionIslandDifficulty':'Inselschwierigkeit',
    'SetupFertility':'Fruchtbarkeit', 'SetupRawMaterial':'Vorkommen', 'SetupStartForestSize':'Wald',
    'DefaultStartProvince':'Startprovinz', 'ActiveDLCs':'Aktive DLCs',
}
TIME_COLUMNS = ['Ältester Save des Seeds','Neuester Save des Seeds','Ältester Save der Variante',
                'Neuester Save der Variante','Spielzeit im neuesten Save','Längste gespeicherte Spielzeit',
                'Datum des Saves mit längster Spielzeit','Save mit längster Spielzeit']
MAP_KEYS = set(GEO_SETTINGS) | {'GameSeed','EnableCampaign','EnableScenario','CreativeMode',
                               'SetupContinentalIslandStart','SetupContinentalIslandAllowRivalSettling',
                               'DefaultSecondParties','ActiveMods','ActiveLocalMods'}
DISPLAY_KEYS = ['GeneratedWorldSize' if key == 'SetupStartSession' else 'GeneratedIslandSize' if key == 'SetupStartSessionIslandSize' else key for key in GEO_SETTINGS]
SETTINGS = [game_labels.name('anno117', key, fallback) for key, fallback in zip(DISPLAY_KEYS, GEO_SETTINGS.values(), strict=True)]


def int_pair(raw):
    return struct.unpack('<ii', raw)


def read_save(file):
    payloads = dict(members(file, {'gamesetup.a7s','header.a7s','meta.a7s'}))
    setup = defaultdict(list)
    for key, raw in fields(payloads['gamesetup.a7s']):
        if key[0]=='GameSetupManager' and len(key)>1 and key[-1]!='count' and (
            key[1] in MAP_KEYS or key[1].startswith('Setup') and key[1]!='SetupSlots'
        ):
            setup[key[1]].append(val(raw))
    header = {key[-1]:val(raw) for key,raw in fields(payloads['header.a7s'])
              if len(key)==2 and key[0]=='CorporationProfile' and key[-1] in
              {'GameSeed','SavedActivePlaytime','CorporationTime','WallTimeOnSave','ID'}}
    meta = {key[-1]:val(raw) for key,raw in fields(payloads['meta.a7s']) if key==('LastModTime',)}
    seed = setup['GameSeed'][0]
    stamp = meta['LastModTime']
    play = header.get('SavedActivePlaytime', header['CorporationTime'])
    if seed != header['GameSeed'] or not all(isinstance(v,int) for v in (seed,stamp,play)):
        raise ValueError('Seed oder Zeitangaben konnten nicht bestätigt werden.')
    campaign_id = header['ID']
    if not isinstance(campaign_id, int) or campaign_id <= 0:
        raise ValueError('Partie-ID fehlt oder ist ungültig')
    return dict(setup=setup, seed=seed, stamp=stamp, play=play, campaign_id=campaign_id,
                active='SavedActivePlaytime' in header)


def save_origin(key):
    if key.startswith(ARCHIVE_SAVE_PREFIX):
        return 'Archiv', key.removeprefix(ARCHIVE_SAVE_PREFIX)
    return 'Spielkonto', key


def save_label(key):
    origin, relative = save_origin(key)
    return str(Path(origin, relative)) if origin == 'Archiv' else relative


def load_report_cache(path, refresh):
    """Let a fresh scan replace unreadable or malformed report metadata."""
    if refresh:
        return {}
    try:
        saved = json.loads(path.read_text(encoding='utf-8'))
        if not isinstance(saved, dict):
            raise ValueError('Erwartet wurde ein JSON-Objekt.')
        return saved
    except FileNotFoundError:
        return {}
    except (OSError, ValueError) as exc:
        print(f'Zwischendaten {path.name} werden neu erstellt: {exc}', file=sys.stderr)
        return {}


def scan(accounts, cache, refresh, *, archive=None):
    old = load_report_cache(cache, refresh)
    files = {(ARCHIVE_SAVE_PREFIX if source == 'Archiv' else '') + str(file.relative_to(root)): file
             for root, source, file in account_and_archive_saves(accounts, archive, '.a8s')}
    if not files:
        roots = f'{accounts} und {archive}' if archive is not None else str(accounts)
        raise ValueError(f'Keine .a8s-Spielstände unter {roots} gefunden.')

    def read(item):
        key, file = item
        stat = file.stat()
        signature = [stat.st_size,stat.st_mtime_ns,stat.st_ino,stat.st_ctime_ns]
        cached = old.get(key)
        if key in old and (not isinstance(cached, dict) or cached.get('signature') in (None, signature)):
            if (isinstance(cached, dict) and cached.get('signature') == signature
                    and isinstance(cached.get('setup'), dict)
                    and all(isinstance(cached.get(field), int) for field in ('campaign_id', 'seed', 'stamp', 'play'))
                    and isinstance(cached.get('active'), bool)):
                return key, cached
            print(f'Ungültige Scan-Zwischendaten werden neu gelesen: {file.name}', file=sys.stderr)
        try:
            row = read_save(file)
        except (KeyError,ValueError,OSError,IndexError,struct.error) as exc:
            raise ValueError(f'{file.name}: {exc}') from exc
        after = file.stat()
        if [after.st_size,after.st_mtime_ns,after.st_ino,after.st_ctime_ns]!=signature:
            raise ValueError(f'Der Save {file.name} wurde während der Auswertung geändert.')
        return key, {**row,'signature':signature}

    with ThreadPoolExecutor(max_workers=6) as workers:
        result = {}
        report_progress('scan', 0, len(files))
        for index, (key, row) in enumerate(workers.map(read, files.items()), 1):
            checkpoint()
            result[key] = row
            report_progress('scan', index, len(files))
        return result


# Verified default harbour assets and their owning participant profiles.
EGYPT_HARBORS = {153121: (153067, 'trader'), 155936: (153068, 'trader'),
                 153122: (153069, 'pirate'), 145104: (145051, 'trader')}
EGYPT_PROJECT_PROFILE = 182192
MAP_GEOMETRY_VERSION = 11


def participant_color_guids(data, *, field_reader=None):
    """Read explicit current colours for each saved participant independently."""
    participant = None
    colors = defaultdict(set)
    for path, value in (field_reader or fields)(data):
        if path == ('MetaGameManager', 'MetaGameObjectManager', 'MetaObjectMap', '[]', 'guid'):
            participant = val(value)
        elif (participant is not None and path[-3:] == ('MetaParticipant', 'CustomCompanyColorGuids', '[]')
              and len(value) == 4 and val(value)):
            colors[str(participant)].add(val(value))
    return {profile: next(iter(values)) for profile, values in colors.items() if len(values) == 1}


def single_player_color(header, data, *, field_reader=None):
    """Accept only the verified single-human save format and its current colour."""
    values = list(fields(header)) if header else []
    peers = [val(v) for p, v in values if p == ('CorporationProfile', 'UsedPeerCount')]
    slot = None
    slots_present = False
    slot_colors = []
    for path, value in values:
        if path == ('CorporationProfile', 'SetupSlots', 'Slot', 'ID', 'id'):
            slot = val(value)
            slots_present = True
        elif path == ('CorporationProfile', 'SetupSlots', 'Slot', 'ColorGuid'):
            slot_colors.append((slot, val(value)))
    colors = {color for slot, color in slot_colors if slot == 0 or not slots_present}
    if (peers and peers != [1]) or len(colors) != 1:
        return None
    if not peers:
        totals = {p[-1]: bytes(v) for p, v in values
                  if p in (('CorporationProfile', 'TotalMoney'), ('CorporationProfile', 'TotalPopulation'))}
        if any(single_header_value(totals.get(key), 5) is None for key in ('TotalMoney', 'TotalPopulation')):
            return None
    participant = None
    current_colors = set()
    for path, value in (field_reader or fields)(data):
        if path == ('MetaGameManager', 'MetaGameObjectManager', 'MetaObjectMap', '[]', 'guid'):
            participant = val(value)
        elif (participant == 41 and path[-3:] == ('MetaParticipant', 'CustomCompanyColorGuids', '[]')
              and len(value) == 4 and val(value)):
            current_colors.add(val(value))
    if len(current_colors) > 1:
        return None
    return next(iter(current_colors or colors))


def settled_areas(data, *, field_reader=None):
    """Anchor each settled area at a building belonging to its current owner."""
    from math import isfinite
    owners, objects = {}, []
    area = None
    current = None
    for path, value in (field_reader or fields)(data):
        if path == ('GameSessionManager', 'AreaInfo', '[]'):
            area = val(value)
        elif path == ('GameSessionManager', 'AreaInfo', '[]', 'OwnerProfile'):
            owners[area] = val(value)
        if len(path) == 8 and path[3:] == ('AreaObjectManager', 'GameObject', 'objects', '[]', 'guid'):
            current = dict(area=int(path[2].split('_')[-1]), owner=None, building=False)
            objects.append(current)
        elif current is not None and path[3:7] == ('AreaObjectManager', 'GameObject', 'objects', '[]'):
            tail = path[7:]
            if tail == ('OwnerProfile',):
                current['owner'] = val(value)
            elif tail == ('Position',) and len(value) == 12:
                x, _, y = struct.unpack('<3f', value)
                if isfinite(x) and isfinite(y):
                    current['position'] = [x, y]
            if tail and tail[0] in ('Building', 'Warehouse', 'Residence7'):
                current['building'] = True
    result = []
    buildings = defaultdict(list)
    for obj in objects:
        if (obj['building'] and 'position' in obj
                and obj['owner'] in (None, owners.get(obj['area']))):
            buildings[obj['area']].append(obj['position'])
    for area in sorted(area for area, owner in owners.items() if owner):
        owner = owners[area]
        points = buildings[area]
        if points:
            centre = [sum(p[axis] for p in points)/len(points) for axis in (0, 1)]
            anchor = min(points, key=lambda p: sum((p[axis]-centre[axis])**2 for axis in (0, 1)))
            result.append(dict(area=area, profile=owner, position=anchor))
    return result


def egypt_map_markers(data, *, field_reader=None):
    """Use saved NPC harbours and the pyramid project's referenced building."""
    from math import isfinite
    objects = []
    current = None
    for path, value in (field_reader or fields)(data):
        if len(path) == 8 and path[3:] == ('AreaObjectManager', 'GameObject', 'objects', '[]', 'guid'):
            current = {'guid': val(value), 'project_buildings': []}
            objects.append(current)
        elif current is not None and path[3:7] == ('AreaObjectManager', 'GameObject', 'objects', '[]'):
            tail = path[7:]
            if tail == ('Position',) and len(value) == 12:
                x, _, y = struct.unpack('<3f', value)
                if isfinite(x) and isfinite(y):
                    current['position'] = [x, y]
            elif tail == ('OwnerProfile',):
                current['owner'] = val(value)
            elif tail == ('ID',):
                current['id'] = val(value)
            elif tail == ('SectorProject', 'SectorProjectBuildings', '[]', 'ObjectID'):
                current['project_buildings'].append(val(value))
    harbors = {}
    project_ids = set()
    for obj in objects:
        expected = EGYPT_HARBORS.get(obj['guid'])
        if expected and obj.get('owner') == expected[0] and 'position' in obj:
            harbors[expected[0]] = dict(profile=expected[0], role=expected[1], position=obj['position'])
        if obj['guid'] == EGYPT_PROJECT_PROFILE and obj.get('owner') == EGYPT_PROJECT_PROFILE:
            project_ids.update(obj['project_buildings'])
    markers = [harbors[profile] for profile in sorted(harbors)]
    project_positions = [obj['position'] for obj in objects
                         if obj.get('id') in project_ids and obj.get('owner') == EGYPT_PROJECT_PROFILE
                         and 'position' in obj]
    if project_positions:
        # The project owns a small and a large pyramid; mark their shared site.
        centre = [(min(p[axis] for p in project_positions)+max(p[axis] for p in project_positions))/2
                  for axis in (0, 1)]
        markers.append(dict(role='project', name='Pyramidenbaustelle', position=centre))
    return markers


def maps_for(file):
    parts = dict(members(file, {'data.a7s', 'header.a7s'}))
    data = parts['data.a7s']
    from shared.anno_island_details import game_names, modern_players, user_generated_texts
    names = game_names('anno117', str(GAME))
    participant_fields = list(fields(data, prefix=('MetaGameManager', 'MetaGameObjectManager', 'MetaObjectMap')))
    def read_participants(data, **options):
        return iter(participant_fields)
    players = modern_players(data, names, 'anno117', field_reader=read_participants)
    custom_texts = user_generated_texts(data)
    color = single_player_color(parts.get('header.a7s'), data, field_reader=read_participants)
    colors = participant_color_guids(data, field_reader=read_participants) if color is not None else {}
    guid = None
    generation = {}
    for key, raw in fields(data, prefix=('MetaGameManager', 'GameSessions')):
        if key[-2:]==('SessionDesc','SessionGUID'):
            guid = val(raw)
            generation = {}
        if 'MapGeneratorSettings' in key and key[-1] in ('mapSize','islandSize'):
            generation[key[-1]] = val(raw)
        if key[-2:]!=('SessionData','BinaryData'):
            continue
        region = {'guid':guid,'islands':[],'shift':(0,0),'generation':generation}
        from shared.anno_island_inventory import modern_inventory
        from shared.anno_session_fields import SessionFields
        session = bytes(raw)
        context = SessionFields(session, game='anno117')
        region['island_inventory'] = modern_inventory('anno117', session, names, players, custom_texts,
                                                      own_id=41 if color is not None else None,
                                                      field_reader=context.reader)
        island = None
        for tag, value in fields(session, prefix=('GameSessionManager', 'MapTemplate')):
            if tag[2:]==('Size',):
                region['size'] = int_pair(value)
            elif tag[2:]==('IslandShift',):
                region['shift'] = int_pair(value)
            elif tag[2:]==('PlayableArea',):
                region['area'] = struct.unpack('<4i',value)
            elif tag[2:]==('Filename',):
                region['template'] = bytes(value).decode('utf-16le').rstrip('\0')
            elif tag[2:4]==('TemplateElement','Element'):
                if tag[-1]=='Position':
                    island = {'position':int_pair(value), 'rotation':0}
                    region['islands'].append(island)
                elif island is not None and tag[-1]=='MapFilePath':
                    island['file'] = bytes(value).decode('utf-16le').rstrip('\0').lower()
                elif island is not None and tag[-1]=='Rotation90':
                    island['rotation'] = val(value)
        region['islands'] = [island for island in region['islands'] if 'file' in island]
        region['markers'] = egypt_map_markers(session, field_reader=context.reader)
        if color is not None:
            areas = settled_areas(session, field_reader=context.reader)
            region['ownership'] = dict(color_guid=color,
                                       areas=[a for a in areas if a['profile'] == 41],
                                       other_areas=[a for a in areas if a['profile'] != 41], colors=colors)
        if region['islands'] and 'size' in region:
            yield region


MAP_RENDER_VERSION = '19'
TERRAIN_TONES = {
    'roman': (155, 165, 0.8),
    'celtic': (145, 155, 0.8),
    'egypt': (165, 175, 0.9),
}


def harmonize_terrain(image, province='roman'):
    """Bring terrain midtones towards a shared palette without altering alpha."""
    from PIL import Image, ImageChops, ImageEnhance
    alpha = image.getchannel('A')
    opaque = alpha.point(lambda value: 255 if value == 255 else 0)
    terrain = image.convert('L').point(lambda value: 255 if value > 40 else 0)
    mask = ImageChops.multiply(opaque, terrain)
    histogram = image.convert('L').histogram(mask)
    count = sum(histogram)
    if not count:
        return image.copy()
    minimum, maximum, saturation = TERRAIN_TONES[province]
    original_mean = sum(value * n for value, n in enumerate(histogram)) / count
    target = max(minimum, min(maximum, original_mean))
    # Share one exposure curve across RGB to keep neutral rocks neutral.
    low, high = 0.45, 2.8
    for _ in range(16):
        gamma = (low + high) / 2
        mean = sum(n * 255 * (value / 255) ** gamma for value, n in enumerate(histogram)) / count
        if mean > target:
            low = gamma
        else:
            high = gamma
    gamma = (low + high) / 2
    curve = [round(255 * (value / 255) ** gamma) for value in range(256)]
    rgb = image.convert('RGB').point(curve * 3)
    rgb = ImageEnhance.Color(rgb).enhance(saturation)
    return Image.merge('RGBA', (*rgb.split(), alpha))


def reduce_island_shadow(image):
    """Soften near-black DDS shadows, including opaque campaign shadows."""
    from PIL import ImageChops
    red, green, blue, alpha = image.split()
    maximum = ImageChops.lighter(ImageChops.lighter(red, green), blue)
    strength = maximum.point(lambda value: round(191 * max(0, 1 - value / 16)))
    result = image.copy()
    result.putalpha(ImageChops.subtract(alpha, ImageChops.multiply(alpha, strength)))
    return result


def center_terrain(layer):
    """Balance outer water margins without changing distances or island sizes."""
    from PIL import Image, ImageChops
    terrain = layer.convert('L').point(lambda value: 255 if value > 16 else 0)
    bounds = ImageChops.multiply(layer.getchannel('A'), terrain).getbbox()
    if bounds is None:
        return layer
    left, top, right, bottom = bounds
    dx = (layer.width - left - right) // 2
    dy = (layer.height - top - bottom) // 2
    # Keep even faint coastal pixels inside the rendered world.
    full = layer.getchannel('A').getbbox()
    dx = max(-full[0], min(dx, layer.width - full[2]))
    dy = max(-full[1], min(dy, layer.height - full[3]))
    result = Image.new('RGBA', layer.size)
    result.alpha_composite(layer, (dx, dy))
    return result


def map_view_size(region):
    """Frame Aegyptus at the outer edges of its four 960-tile quadrants."""
    width, height = region['size']
    if region['guid'] == 149679:
        return min(width, 1920), min(height, 1920)
    return width, height


def composite_terrain(layer, tile, position):
    """Soften overlapping terrain edges while preserving coastlines and holes."""
    from PIL import Image, ImageChops, ImageFilter
    alpha = tile.getchannel('A')
    padding = 8
    padded = Image.new('L', (tile.width + padding * 2, tile.height + padding * 2))
    padded.paste(alpha, (padding, padding))
    soft = padded.filter(ImageFilter.MinFilter(9)).filter(ImageFilter.GaussianBlur(2))
    soft = soft.crop((padding, padding, padding + tile.width, padding + tile.height))
    x, y = position
    existing = layer.crop((x, y, x + tile.width, y + tile.height))
    # Quadrants contain opaque black placeholders beneath settlement areas.
    terrain = existing.convert('L').point(lambda value: 255 if value > 40 else 0)
    opaque = existing.getchannel('A').point(lambda value: 255 if value == 255 else 0)
    underneath = ImageChops.multiply(opaque, terrain)
    # Only feather where existing terrain fills the exposed pixels.
    mask = ImageChops.lighter(soft, ImageChops.subtract(alpha, underneath))
    blended = tile.copy()
    blended.putalpha(ImageChops.darker(alpha, mask))
    layer.alpha_composite(blended, position)


class Maps:
    def __init__(self, game, directory, cache_directory=None, *, output=None):
        self.game = game
        self.directory = directory
        self.cache_directory = cache_directory
        self.assets = None
        if output is not None:
            from PIL import __version__ as pillow_version
            from shared.anno_asset_tables import source_signatures
            from shared.anno_map_render_cache import MapRenderCache
            fonts = Path(os.environ.get('WINDIR', r'C:\Windows')) / 'Fonts'
            dependencies = [*sorted(game.glob('*.rda')),
                            Path(__file__).resolve().parents[2] / 'templates/island_shapes.json',
                            *(fonts / (name + '.ttf') for name in ('segoeui', 'segoeuib'))]
            self.render_cache = MapRenderCache('anno117', output, directory.parent)
            self.render_signature = self.render_cache.signer([pillow_version, source_signatures(dependencies)])

    def load_assets(self):
        """Build archive and marker tables only when an image needs drawing."""
        if self.assets is not None:
            return
        game = self.game
        self.assets = {}
        metadata = {}
        for archive in sorted(game.glob('*.rda')):
            terrain_archive = 'provinces' in archive.name or archive.name.startswith('zz_patch')
            for name, record in rda_index(archive):
                if name in ('data/base/config/export/assets.xml', 'data/base/config/gui/texts_german.xml'):
                    metadata[name] = record
                if terrain_archive and name.endswith(('gamemapimage.png','gamemapimage_0.dds',
                                  '.a7minfo','combinedprovince_mapimage.png')) and record[-1]:
                    self.assets[name] = record
        if not self.assets:
            raise ValueError(f'Keine Kartengrafiken unter {game} gefunden.')
        source = metadata.get('data/base/config/export/assets.xml')
        texts = metadata.get('data/base/config/gui/texts_german.xml')
        from shared.anno_asset_tables import cached_asset_table
        marker_data = cached_asset_table('anno117', 'map-markers-de', sorted(game.glob('*.rda')),
            lambda: special_island_data(read_asset(source), read_asset(texts) if texts else None) if source else {})
        self.roles = marker_data.get('islands', {})
        self.participant_names = marker_data.get('names', {})
        self.participant_colors = marker_data.get('colors', {})
        self.player_profiles = marker_data.get('players', {})

    @lru_cache(maxsize=160)
    def tile(self, island):
        from PIL import Image
        self.load_assets()
        parent, _, name = island.rpartition('/')
        name = Path(name).stem
        key = f'{parent}/_gamedata/{name}/gamemapimage_0.dds'
        # Use runtime DDS consistently; never mix in PNG preview graphics.
        record = self.assets.get(key)
        if record is None:
            return None
        cached = None
        if self.cache_directory is not None:
            stat = Path(record[0]).stat()
            signature = (MAP_RENDER_VERSION, key, record, stat.st_size, stat.st_mtime_ns)
            filename = sha256(repr(signature).encode('utf-8')).hexdigest() + '.png'
            cached = self.cache_directory / filename
            try:
                with Image.open(cached) as image:
                    return image.convert('RGBA')
            except (OSError, ValueError):
                pass
        image = Image.open(BytesIO(read_asset(record))).convert('RGBA')
        province = island.split('/provinces/', 1)[-1].split('/', 1)[0]
        if province in TERRAIN_TONES:
            image = harmonize_terrain(image, province)
        if province in ('roman', 'celtic'):
            image = reduce_island_shadow(image)
        if cached is not None:
            self.cache_directory.mkdir(parents=True, exist_ok=True)
            with temporary_directory(prefix='.anno117-terrain-') as temp:
                stage = Path(temp)
                source = stage / cached.name
                image.save(source)
                publish_files([(source, cached)], stage / 'backup')
        return image

    @lru_cache(maxsize=200)
    def bounds(self, island):
        self.load_assets()
        asset = self.assets.get(island+'info')
        if asset is None:
            return None
        info = {key[-1]:value for key,value in fields(read_asset(asset))
                if key in (('MapSize',), ('ActiveMapRect',))}
        if 'MapSize' not in info or 'ActiveMapRect' not in info:
            return None
        return int_pair(info['MapSize']), struct.unpack('<4i',info['ActiveMapRect'])

    def image_name(self, region, seed, save_name, variant_identity):
        guid = region['guid']
        image_data = {key:value for key,value in region.items() if key != 'generation'}
        image_data['source_title'] = [seed, save_name]
        name = f'{guid}-{sha256((MAP_RENDER_VERSION+json.dumps(image_data,sort_keys=True)).encode()).hexdigest()[:14]}.png'
        if getattr(self, 'image_names', None) is not None:
            name = self.image_names.name((variant_identity, guid), name)
        return name

    def render_cached(self, region, seed=None, save_name='', variant_identity=None):
        """Restore verified complete image sets and their interactive projections."""
        name = self.image_name(region, seed, save_name, variant_identity)
        inputs = json.loads(json.dumps(region))
        inputs.pop('generation', None)
        inventory = inputs.get('island_inventory')
        if inventory:
            inventory.pop('image_size', None)
            for island in inventory['islands']:
                island.pop('map_polygon', None)
        signature = self.render_signature([MAP_RENDER_VERSION, name, seed, save_name, inputs])
        restored = self.render_cache.restore(signature)
        if (isinstance(restored, dict) and isinstance(restored.get('result'), dict)
                and restored['result'].get('path') == 'map-images/' + name and 'inventory' in restored):
            region['island_inventory'] = json.loads(json.dumps(restored['inventory']))
            return dict(restored['result'])
        result = self.render(region, seed, save_name, variant_identity)
        names = [Path(value).name for key, value in result.items() if key == 'path' or key.endswith('_path')]
        self.render_cache.remember(signature, names, dict(result=result, inventory=region.get('island_inventory')))
        return result

    def render(self, region, seed=None, save_name='', variant_identity=None):
        from PIL import Image, ImageDraw, ImageFont
        self.load_assets()
        guid = region['guid']
        label = REGIONS.get(guid, f'Provinz {guid}')
        name = self.image_name(region, seed, save_name, variant_identity)
        path = self.directory/name
        owned_path = path.with_stem(path.stem+'-owned')
        others_path = path.with_stem(path.stem+'-others')
        all_path = path.with_stem(path.stem+'-players')
        ownership = region.get('ownership', {})
        own_color = getattr(self, 'participant_colors', {}).get(str(ownership.get('color_guid')))
        has_owned = bool(own_color and ownership.get('areas'))
        other_areas, other_players = [], {}
        for area in ownership.get('other_areas', []):
            profile = str(area['profile'])
            player = getattr(self, 'player_profiles', {}).get(profile)
            if player is None:
                continue
            color_guid = ownership.get('colors', {}).get(profile, player.get('color_guid'))
            color = getattr(self, 'participant_colors', {}).get(str(color_guid))
            if color:
                other_areas.append(dict(position=area['position'], color=color))
                other_players[profile] = dict(name=player['name'], color=color)
        has_others = bool(other_areas)
        result = {'path':'map-images/'+name,'label':label}
        if has_owned:
            result['owned_path'] = 'map-images/'+owned_path.name
        if has_others:
            result['others_path'] = 'map-images/'+others_path.name
        if has_owned and has_others:
            result['all_path'] = 'map-images/'+all_path.name
        if (getattr(self, 'image_names', None) is None and path.exists() and (not has_owned or owned_path.exists()) and (not has_others or others_path.exists())
                and (not (has_owned and has_others) or all_path.exists())):
            return result
        size_x,size_y = region['size']
        if not (0 < size_x <= 15000 and 0 < size_y <= 15000):
            raise ValueError(f'Ungültige Kartengrösse für {label}: {region["size"]}')
        view_x, view_y = map_view_size(region)
        scale = 820/max(view_x,view_y)
        width,height = round(view_x*scale),round(view_y*scale)
        image = Image.new('RGBA',(width+48,height+104),'#14232a')
        draw = ImageDraw.Draw(image)
        draw.rectangle((24,56,width+23,height+55), fill='#214655')
        missing = 0
        layer = Image.new('RGBA',(width,height))
        layer_draw = ImageDraw.Draw(layer)
        markers = []
        ownership_offset = (0, 0)
        if guid==149679:
            # Aegyptus has four terrain quadrants under the saved settlement areas.
            for x in range(2):
                for y in range(2):
                    name_part = f'egypt_island_quadrant_01_x{x}_y{y}'
                    path_part = f'data/dlc03/provinces/egypt/islands/pool/{name_part}/{name_part}.a7m'
                    tile = self.tile(path_part)
                    if tile:
                        side = round(960*scale)
                        layer.alpha_composite(tile.resize((side,side),Image.Resampling.LANCZOS),
                                              (round(x*960*scale),height-round((y+1)*960*scale)))
        shift_x,shift_y = region['shift']
        for island in region['islands']:
            file = island['file']
            x,y = island['position']
            rotation = island['rotation']%4
            tile,bounds = self.tile(file), self.bounds(file)
            if tile is None or bounds is None:
                missing += 1
                px = round((x+shift_x)*scale)
                py = height-round((y+shift_y)*scale)
                layer_draw.ellipse((px-4,py-4,px+4,py+4),outline='#ffd68d',width=2)
                continue
            (mw,mh),(x0,y0,x1,y1) = bounds
            # Save positions refer to the untrimmed island rectangle.
            crop_boxes = ((x0,y0,x1,y1),(mh-y1,x0,mh-y0,x1),
                          (mw-x1,mh-y1,mw-x0,mh-y0),(y0,mw-x1,y1,mw-x0))
            left,bottom,right,top = crop_boxes[rotation]
            tile = tile.rotate(90*rotation,expand=True)
            tile = tile.resize((max(1,round((right-left)*scale)),max(1,round((top-bottom)*scale))),
                               Image.Resampling.LANCZOS)
            position = (round((x+shift_x+left)*scale), height-round((y+shift_y+top)*scale))
            role = island_role_117(file)
            identity = getattr(self, 'roles', {}).get(file)
            if identity or role:
                identity = identity or {'role': role, 'name': 'Name unbekannt'}
                markers.append((identity, position[0]+tile.width/2, position[1]+tile.height/2))
            if guid == 149679:
                composite_terrain(layer, tile, position)
            else:
                layer.alpha_composite(tile, position)
        if guid == 6627 and not missing:
            before = layer.getbbox()
            layer = center_terrain(layer)
            after = layer.getbbox()
            if before and after:
                ownership_offset = (after[0]-before[0], after[1]-before[1])
                markers = [(role, x+after[0]-before[0], y+after[1]-before[1]) for role, x, y in markers]
        if region.get('markers'):
            for item in region['markers']:
                x, y = item['position']
                if not (0 <= x <= view_x and 0 <= y <= view_y):
                    continue
                identity = dict(role=item['role'], name=item.get('name') or
                                getattr(self, 'participant_names', {}).get(str(item.get('profile')), 'Name unbekannt'))
                markers.append((identity, x*scale, height-y*scale))
        image.alpha_composite(layer,(24,56))
        from shared.anno_island_inventory import count_caption
        detail = count_caption(region.get('island_inventory'))
        fonts = Path(os.environ.get('WINDIR',r'C:\Windows'))/'Fonts'
        draw_markers(draw, [(role, x+24, y+56) for role, x, y in markers],
                     ImageFont.truetype(str(fonts/'segoeuib.ttf'),15))
        draw_map_title(draw, label, seed, save_name, ImageFont.truetype(str(fonts/'segoeuib.ttf'),28),
                       (24,12), width, '#f5eddb')
        draw.text((24,height+70),detail,
                  font=ImageFont.truetype(str(fonts/'segoeui.ttf'),15),fill='#d5e1e2')
        sheet = landscape_sheet(image, (24,56,24+width,56+height), markers,
                                ImageFont.truetype(str(fonts/'segoeui.ttf'),23), '#14232a', '#214655')
        from shared.anno_island_geometry import set_projection
        side = max(width, height)
        set_projection(region.get('island_inventory'), sheet.size,
                       lambda p: (24+(side-width)//2+(p[0]+shift_x)*scale+ownership_offset[0],
                                  56+(side-height)//2+height-(p[1]+shift_y)*scale+ownership_offset[1]),
                       'anno117')
        sheet.save(path)
        for show_own, show_others, target in ((has_owned, False, owned_path),
                                               (False, has_others, others_path),
                                               (has_owned, has_others, all_path)):
            if not (show_own or show_others) or (target == all_path and not (show_own and show_others)):
                continue
            variant = image.copy()
            variant_draw = ImageDraw.Draw(variant)
            areas = ([dict(position=a['position'], color=own_color) for a in ownership['areas']] if show_own else [])
            if show_others:
                areas += other_areas
            for area in areas:
                x, y = area['position']
                if 0 <= x <= view_x and 0 <= y <= view_y:
                    draw_owned_flag(variant_draw, (24+x*scale+ownership_offset[0],
                                                  56+height-y*scale+ownership_offset[1]), area['color'])
            sheet_variant = landscape_sheet(variant, (24,56,24+width,56+height), markers,
                                            ImageFont.truetype(str(fonts/'segoeui.ttf'),23), '#14232a', '#214655',
                                            own_color if show_own else None,
                                            'Eigene Sektoren' if guid == 149679 else 'Eigene Inseln',
                                            [other_players[p] for p in sorted(other_players)] if show_others else ())
            sheet_variant.save(target)
        return result


def clock(seconds):
    hours, minutes = divmod(seconds,3600)
    minutes, seconds = divmod(minutes,60)
    return f'{hours}:{minutes:02d}:{seconds:02d}'


def mode_for(setup):
    for key, label in (('EnableCampaign','Kampagne'),('EnableScenario','Szenario'),('CreativeMode','Kreativmodus')):
        if any(setup.get(key,[])):
            return label
    return 'Sandkasten'


def setting_value(key, values):
    if not values:
        return '—'
    if game_labels.known('anno117', key) and key not in ('ActiveDLCs', 'DefaultStartProvince'):
        return game_labels.value('anno117', key, values)
    labels = VALUE_NAMES.get(key)
    if labels is None:
        return ', '.join(map(str, values))
    return ', '.join(labels.get(value, f'ID {value}') for value in values)


def generated_size(geometry, key):
    sizes = {region['generation'][key] for region in geometry
             if region.get('generation', {}).get(key) is not None}
    if len(sizes) == 1:
        size = sizes.pop()
        return game_labels.value('anno117', 'GeneratedWorldSize' if key == 'mapSize' else 'GeneratedIslandSize', [size])
    return ', '.join(f"{REGIONS.get(region['guid'], region['guid'])}: {game_labels.value('anno117', 'GeneratedWorldSize' if key == 'mapSize' else 'GeneratedIslandSize', [size])}"
                     for region in geometry
                     if (size := region.get('generation', {}).get(key)) is not None) or '—'


def prepare(saves, accounts, map_writer, zone, cached_maps, statistics=None, *, archive=None):
    entries = [dict(seed=row['seed'], campaign=row['campaign_id'], order=(row['stamp'], name),
                    setup=row['setup'], item=(name, row)) for name, row in saves.items()]
    groups = campaign_variants('anno117', entries)
    seed_bounds = defaultdict(list)
    for row in saves.values():
        seed_bounds[row['seed']].append(row['stamp'])
    results = []
    new_maps = {}
    def chronological(save):
        return save[1]['stamp'], save[0]
    report_progress('maps', 0, len(groups))
    for index, (seed, rows) in enumerate(groups, 1):
        checkpoint()
        rows.sort(key=chronological)
        latest_name,latest = rows[-1]
        record_name,record = max(rows,key=lambda save:(save[1]['play'],chronological(save)))
        first,last = min(seed_bounds[seed]),max(seed_bounds[seed])
        stamps = (first,last,rows[0][1]['stamp'],latest['stamp'],record['stamp'])
        dates = [datetime.fromtimestamp(stamp,zone) for stamp in stamps]
        epoch = datetime(1899,12,30)
        serials = [(dt.replace(tzinfo=None)-epoch).total_seconds()/86400 for dt in dates]
        display = [dt.strftime('%d.%m.%Y %H:%M:%S') for dt in dates]
        newest_seconds, record_seconds = latest['play']//1000,record['play']//1000
        delta = record_seconds-newest_seconds if record['stamp']<latest['stamp'] else 0
        geometry = []
        source = latest_name
        for name, row in reversed(rows):
            old = cached_maps.get(name)
            from shared.anno_island_inventory import INVENTORY_VERSIONS
            if (isinstance(old, dict) and old.get('format') == MAP_GEOMETRY_VERSION
                    and old.get('signature') == row['signature'] and isinstance(old.get('maps'), list)
                    and all(isinstance(region, dict) and isinstance(region.get('island_inventory'), dict)
                            and region['island_inventory'].get('version') == INVENTORY_VERSIONS['anno117']
                            for region in old['maps'])):
                geometry = old['maps']
            else:
                if name in cached_maps and (not isinstance(old, dict) or not isinstance(old.get('maps'), list)):
                    print(f'Ungültige Karten-Zwischendaten werden neu gelesen: {save_label(name)}', file=sys.stderr)
                origin, relative = save_origin(name)
                root = archive if origin == 'Archiv' else accounts
                geometry = list(maps_for(root / relative))
            new_maps[name] = {'signature':row['signature'],'maps':geometry,'format':MAP_GEOMETRY_VERSION}
            if geometry:
                source = name
                break
        known_setup = latest_known_values(row['setup'] for _, row in reversed(rows))
        variant_identity = map_variant_identity('anno117', seed, known_setup, latest['campaign_id'])
        source = save_label(source)
        links = []
        if geometry:
            render = getattr(map_writer, 'render_cached', None) or map_writer.render
            links = [render(region, seed, Path(source).name, variant_identity) for region in geometry]
        profiles = Counter(str(Path(save_label(name)).parent) for name, _ in rows)
        profiles = '\n'.join(f'{name} ({n})' for name,n in sorted(profiles.items()))
        settings = [setting_value(key, known_setup.get(key, [])) for key in GEO_SETTINGS]
        settings[1] = generated_size(geometry, 'mapSize')
        settings[2] = generated_size(geometry, 'islandSize')
        campaign_statistics = [statistics[key] for key in sorted({f"{r['seed']}:{r['campaign_id']}" for _, r in rows})
                               if statistics and key in statistics]
        totals = variant_totals(campaign_statistics, len(rows))
        start = [totals['campaigns'], totals['play_ms']/86400000 if totals['play_ms'] is not None else None]
        details = [*display[:4],clock(newest_seconds),clock(record_seconds),display[4],save_label(record_name)]
        results.append(dict(identity=[seed,index,mode_for(known_setup)],links=links,
                            settings=[len(rows),profiles,*settings,source,*start],delta=delta,
                            fields=[*settings,*details],raw=latest['setup'],display_setup=known_setup,generated=geometry,sizes=[
                                (link['label'],*region['size']) for link,region in zip(links,geometry,strict=True)],
                            sort={'first':stamps[2],'latest':stamps[3],
                                  'totalTime':totals['play_ms']//1000 if totals['play_ms'] is not None else 0},
                            profiles=profiles,source=source,
                            profile_names=sorted({profile_name(*save_origin(name)) for name, _ in rows}),
                            statistics=campaign_statistics, totals=totals))
        report_progress('maps', index, len(groups))
    return results,new_maps


def write_html(rows, total, stage, updated_at, total_playtime, profiles):
    from shared.anno_map_catalog import render_island_inventory
    cards = []
    for row in sorted(rows, key=lambda row: row['sort']['latest'], reverse=True):
        seed, index, mode = row['identity']
        save_details = f'<p>Kartenstand: {escape(row["source"])}</p>'
        maps = []
        for region, link in zip(row['generated'], row['links']):
            path, name = escape(link['path'], quote=True), escape(link['label'])
            variants = ''.join(' data-'+attr+'="'+escape(link[key], quote=True)+'"'
                               for key, attr in [('owned_path', 'owned-src'), ('others_path', 'others-src'), ('all_path', 'players-src')]
                               if link.get(key))
            maps.append(f'<figure><a href="{path}"{variants}><img src="{path}" loading="lazy" alt="{name}"></a>'
                        f'<figcaption>{name}</figcaption>{render_island_inventory(region.get("island_inventory"), "anno117")}</figure>')
        settings = []
        displayed = set()
        descriptions = []
        for key, display_key, fallback in zip(GEO_SETTINGS, DISPLAY_KEYS, SETTINGS, strict=True):
            name = game_labels.name('anno117', display_key, fallback, html=True)
            if display_key.startswith('Generated'):
                generation_key = 'mapSize' if display_key == 'GeneratedWorldSize' else 'islandSize'
                regions = [(region['guid'], region.get('generation', {}).get(generation_key)) for region in row['generated']]
                known = {value for _, value in regions if value is not None}
                if len(known) == 1:
                    value = game_labels.value('anno117', display_key, list(known), html=True)
                else:
                    value = ' · '.join('<span data-i18n-ignore>' + escape(str(REGIONS.get(guid, guid))) + '</span>: '
                                       + game_labels.value('anno117', display_key, [raw] if raw is not None else [], html=True)
                                       for guid, raw in regions) or game_labels.value('anno117', display_key, [], html=True)
            elif key in ('ActiveDLCs', 'DefaultStartProvince'):
                value = '<span data-i18n-ignore>' + escape(setting_value(key, row['display_setup'].get(key, []))) + '</span>'
            else:
                value = game_labels.value('anno117', key, row['display_setup'].get(key, []), html=True)
            settings.append((display_key, '<div><dt>' + name + '</dt><dd>' + value + '</dd></div>'))
            if display_key == key:
                displayed.add(key)
            if key != 'ActiveDLCs':
                descriptions.append(name + ': ' + value)
        for name, x, y in row['sizes']:
            settings.append(('MapDimensions', f'<div><dt>{escape(name)} · Kartengrösse</dt><dd>{x} × {y}</dd></div>'))
        for key, values in sorted(row['raw'].items()):
            if key in displayed and tuple(values) == tuple(row['display_setup'].get(key, [])):
                continue
            if key in ('ActiveDLCs', 'DefaultStartProvince', 'DefaultSecondParties', 'SetupStartEmperor'):
                name = game_labels.name('anno117', key, DETAIL_LABELS.get(key, GEO_SETTINGS.get(key, key)), html=True)
                detail = '<div><dt>' + name + '</dt><dd data-i18n-ignore>' + escape(setting_value(key, values)) + '</dd></div>'
            else:
                detail = game_labels.row('anno117', key, values)
            settings.append((key, detail))
        cards.append(render_card(seed, index, mode, row['profile_names'], row['profiles'], row['sort'],
                                 row.get('statistics', []), row['settings'][0], save_details,
                                 ''.join(maps), game_labels.grouped_rows('anno117', settings),
                                 ' · '.join(descriptions), source=row['source']))
    page = render_catalog_page('anno117', cards, [row['identity'][0] for row in rows], total,
                               updated_at, total_playtime, ranking_html(profiles, clock))
    (stage/'map-gallery.html').write_text(page, encoding='utf-8')


def publish(stage, output, *, workbook_references=()):
    checkpoint()
    publish_map_report('anno117', stage, output, output / 'anno117-map-seeds.xlsx',
                       workbook_references=workbook_references)


def configure(settings):
    """Bind one explicit configuration within this game worker process."""
    global CONFIG, ACCOUNT, ARCHIVE, GAME
    if settings.game != 'anno117':
        raise ValueError('Die Einstellungsdatei gehört nicht zu anno117.')
    checkpoint()
    settings.validate('analyze')
    CONFIG = settings
    ACCOUNT = settings.path('account')
    ARCHIVE = settings.path('archive')
    GAME = settings.path('game_data')
    from shared.anno_island_details import game_names
    game_names.cache_clear()


def run(settings, *, rescan=False):
    """Generate outputs from explicit settings without parsing process arguments."""
    main(['--rescan'] if rescan else [], settings=settings)
    return settings.report_output / 'map-gallery.html'


def main(argv=None, *, settings=None):
    global GAME
    configure(settings if settings is not None else settings_for('anno117'))
    import msvcrt
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--account',type=Path,default=ACCOUNT,help='Ordner accounts oder einzelnes Spielkonto')
    parser.add_argument('--archive',type=Path,default=ARCHIVE,help='Optionaler Ordner der Save-Kopien')
    parser.add_argument('--game-data',type=Path,default=GAME,help='maindata der Spielinstallation')
    parser.add_argument('--output',type=Path,default=CONFIG.report_output)
    parser.add_argument('--rescan',action='store_true')
    args=parser.parse_args(argv)
    GAME = args.game_data
    from zoneinfo import ZoneInfo
    from shared.anno_excel_export import write_workbook
    terrain_cache = user_cache_directory('anno117') / 'terrain-cache'
    report_cache = output_cache_directory('anno117', 'reports', args.output)
    with reserve_paths([CONFIG.output, args.output, CONFIG.log_output, terrain_cache, report_cache]):
        CONFIG.validate('analyze')
        sources = CONFIG.all_sources() + [args.account, args.archive, args.game_data]
        for destination in (args.output, report_cache, terrain_cache):
            protect_output(destination, sources)
        output=args.output.resolve()
        output.mkdir(parents=True,exist_ok=True)
        account=args.account.resolve()
        archive = args.archive.resolve() if args.archive is not None else None
        report_cache.mkdir(parents=True, exist_ok=True)
        with (report_cache/'analysis.lock').open('a+b') as lock:
            lock.seek(0)
            msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
            saves=scan(account,cached_report_file('anno117', output, 'anno117-scan.json'),args.rescan,
                       archive=archive)
            cache=cached_report_file('anno117', output, 'anno117-maps.json')
            maps = load_report_cache(cache, args.rescan)
            with temporary_directory(prefix='.anno117-') as temp:
                stage=Path(temp)
                cards=stage/'map-images'
                cards.mkdir()
                zone = ZoneInfo(CONFIG.zone)
                statistics_inputs = []
                playtime_inputs = []
                for name, row in saves.items():
                    origin, relative = save_origin(name)
                    root = archive if origin == 'Archiv' else account
                    statistics_inputs.append(dict(campaign=f"{row['seed']}:{row['campaign_id']}",
                                                  path=root / relative, source=save_label(name),
                                                  profile=profile_name(origin, relative), seed=row['seed'],
                                                  stamp=row['stamp'], play_ms=row['play']))
                    playtime_inputs.append((row['seed'], row, origin, relative, row['play'], row['active']))
                statistics, statistics_cache = collect_statistics(
                    statistics_inputs, FileDBStatistics('anno117', args.game_data),
                    cached_report_file('anno117', output, 'anno117-statistics.json'), zone, args.rescan)
                report_progress('assets')
                map_writer = Maps(args.game_data,cards,terrain_cache,output=output)
                map_writer.image_names = MapImageNames('anno117', output)
                rows,new_maps=prepare(saves,account,map_writer,zone,maps,statistics,archive=archive)
                map_writer.render_cache.write()
                map_writer.image_names.write(stage)
                (stage/'anno117-statistics.json').write_text(json.dumps(statistics_cache,ensure_ascii=False),encoding='utf-8')
                updated_at = datetime.now(zone)
                profiles = profile_playtime(playtime_inputs)
                total_playtime = clock(sum(ms for _, _, ms in profiles) // 1000)
                report_progress('reports')
                write_html(rows,len(saves),stage,updated_at,total_playtime,profiles)
                report='anno117-map-seeds.xlsx'
                workbook_references = write_workbook(
                    'anno117', rows, SETTINGS, ['Partien insgesamt', 'Gespeicherte Gesamtspielzeit'],
                    stage, output / report, output, updated_at, total_playtime, profiles)
                (stage/'report.xlsx').rename(stage/report)
                for name,data in (('anno117-scan.json',saves),('anno117-maps.json',new_maps)):
                    (stage/name).write_text(json.dumps(data,ensure_ascii=False),encoding='utf8')
                publish(stage, output, workbook_references=workbook_references)
        print(f'{len(saves)} Spielstände, {len(rows)} Kartenvarianten.')
        print(f'Excel und HTML: {output}')



if __name__=='__main__':
    try:
        main()
    except (OSError,ValueError,ImportError,KeyError) as exc:
        sys.exit(f'Aktualisierung abgebrochen: {exc}')
