"""Read saved island roles, resources, seed slots and evidenced settlement identities."""
from collections import Counter
from functools import lru_cache
import json
from pathlib import Path
import struct

from shared.anno_file_formats import fields, val

# Independent semantic versions preserve compatible inventories in other games.
INVENTORY_VERSIONS = {'anno117': 7, 'anno1800': 7, 'anno1404': 8}
STATES = ('buildable', 'nonbuildable', 'open')


def normalize(path):
    return str(path).replace('\\', '/').lower()


@lru_cache(maxsize=1)
def rules():
    return json.loads((Path(__file__).resolve().parents[1]/'templates/island_rules.json').read_text(encoding='utf-8'))['games']


def summarize(rows, game='anno1404'):
    counts = Counter(row['state'] for row in rows)
    buildable = [row for row in rows if row['state'] == 'buildable']
    free = sum(row.get('occupied') is False for row in buildable)
    return dict(version=INVENTORY_VERSIONS[game], counts={state: counts[state] for state in STATES},
                free=free if all(row.get('occupied') is not None for row in buildable) else None, islands=rows)


def count_caption(inventory):
    """Use only player-facing construction and current unclaimed counts on PNG maps."""
    if not inventory:
        return ''
    total = inventory['counts']['buildable']
    free = inventory.get('free')
    return f'{total} bebaubar' + (f' · {free} frei' if free is not None else '')


def modern_inventory(game, data, names=None, players=None, custom_texts=None, *, own_id=None, field_reader=None):
    """Use saved per-area fertilities and roles; unknown models remain explicit."""
    catalog = rules()[game]
    elements = []
    element = None
    area_index = None
    fertility_index = None
    prefix = ('GameSessionManager', 'MapTemplate', 'TemplateElement', 'Element')
    for path, raw in fields(data, prefix=('GameSessionManager', 'MapTemplate'), containers=True):
        if path == prefix:
            element = dict(file='', position=[0, 0], role=None, area_roles={}, fertility=[], area_fertility={}, mapping=[])
            elements.append(element)
            area_index = fertility_index = None
        if element is None or path[:len(prefix)] != prefix:
            continue
        tail = path[len(prefix):]
        if tail == ('MapFilePath',):
            element['file'] = normalize(bytes(raw).decode('utf-16le').rstrip('\0'))
        elif tail == ('Position',) and len(raw) == 8:
            element['position'] = list(struct.unpack('<2i', raw))
        elif tail == ('Rotation90',):
            element['rotation'] = val(raw)
        elif tail == ('RandomIslandConfig', 'value', 'Type'):
            # The native reader defaults a present Type wrapper to Normal.
            element['role'] = 0
        elif tail == ('RandomIslandConfig', 'value', 'Type', 'id'):
            element['role'] = val(raw)
        elif tail == ('RandomIslandConfig', 'value', 'TypePerConstructionArea', '[]') and len(raw) == 2:
            area_index = val(raw)
        elif tail == ('RandomIslandConfig', 'value', 'TypePerConstructionArea', '[]', 'value', 'id'):
            element['area_roles'][area_index] = val(raw)
        elif tail == ('FertilityGuids',) and len(raw) % 4 == 0:
            element['fertility'] = list(struct.unpack('<'+'I'*(len(raw)//4), raw))
        elif tail == ('FertilitiesPerAreaIndex', '[]') and len(raw):
            if len(raw) == 2:
                fertility_index = val(raw)
            elif fertility_index is not None and len(raw) % 4 == 0:
                element['area_fertility'][fertility_index] = list(struct.unpack('<'+'I'*(len(raw)//4), raw))
        elif tail == ('MineSlotMapping', '[]') and len(raw):
            element['mapping'].append((len(raw), val(raw)))
    from shared.anno_island_details import modern_area_names
    identities = (modern_area_names(data, names or {}, players or {},
                                   custom_texts=custom_texts if game == 'anno117' else None, own_id=own_id,
                                   field_reader=field_reader)
                  if names is not None else {})
    rows = []
    for element_number, element in enumerate(elements):
        filename = element['file']
        if not filename:
            continue
        model = catalog['models'].get(filename, {})
        if model.get('background'):
            continue
        areas = [a for a in model.get('areas', []) if a['state'] != 'fragment']
        if not areas:
            # Landscape with only the background area is not another settlement.
            if model.get('areas'):
                continue
            registered_special = set(model.get('roles',[])) & {'Decoration','ThirdParty','PirateIsland'}
            areas = [dict(index=None, state='nonbuildable' if registered_special else 'open', ordinary_geometry=False)]
        for area in areas:
            index = area['index']
            state = area['state']
            role = element['area_roles'].get(index, element['role'] if len(areas) == 1 else None)
            if state not in ('nonbuildable',):
                if role in (2, 3, 4):
                    state = 'nonbuildable'
                elif (role in (0, 1, 6) or (game == 'anno117' and role == 7)) and area['ordinary_geometry']:
                    state = 'buildable'
            if len(areas) == 1 and model.get('confirmed_state'):
                state = model['confirmed_state']
            elif model.get('confirmed_state') == 'buildable' and area['ordinary_geometry'] and state != 'nonbuildable':
                state = 'buildable'
            if role is not None and role not in range(8 if game == 'anno117' else 6):
                state = 'open'
            fertility = element['area_fertility'].get(index)
            if fertility is None and (len(areas) == 1 or game == 'anno1800'):
                fertility = element['fertility']
            resource_ids = set(fertility or [])
            resource_open = fertility is None
            if game == 'anno1800':
                assignments = element['mapping']
                valid = len(assignments) % 2 == 0 and all(assignments[i][0] == 8 and assignments[i+1][0] == 4 for i in range(0,len(assignments),2))
                if valid and len(areas) == 1:
                    resource_ids.update(v for _, v in assignments[1::2] if v)
                elif valid and model.get('slot_areas'):
                    for i in range(0,len(assignments),2):
                        assigned_area = model['slot_areas'].get(str(assignments[i][1]))
                        guid = assignments[i+1][1]
                        if assigned_area == index and guid:
                            resource_ids.add(guid)
                        elif assigned_area is None and guid:
                            resource_open = True
                elif assignments:
                    resource_open = True
            resources = []
            if game == 'anno117' and model.get('mountain') and len(areas) == 1:
                resources.append(dict(key='islands.resource.Limestone'))
            for guid in sorted(resource_ids):
                definition = catalog['resources'].get(str(guid))
                if definition:
                    if definition.get('slot') in ('Random', 'River', 'WorkAreaMountain'):
                        continue
                    resources.append(dict(name=definition['name'], guid=str(guid), kind=definition.get('kind','resource')))
                else:
                    resources.append(dict(name=f'GUID {guid}', unknown=True))
                    resource_open = True
            # Names and coordinates identify individual instances without merging rotations.
            rows.append(dict(file=filename, area=index, element=element_number, runtime_area=None,
                             settlements=[], rotation=element.get('rotation',0), name=model.get('name',''),
                             position=element['position'], state=state,
                             condition=model.get('condition'), resources=resources, resources_open=resource_open))
    if identities:
        from shared.anno_island_details import attach_modern_identities
        attach_modern_identities(game, data, rows, identities, field_reader=field_reader)
    return summarize(rows, game)


def legacy_inventory(data, binary_fields, *, settlement_fields=None):
    """Join original fertility slots and resource-object configurations by island ID."""
    islands = []
    island = None
    fert = None
    config_id = config_key = None
    config_kind = None
    configs = {}
    objects = []
    obj = None
    ipath = ['WorldConfig', 'Islands', 'v', 'IslandConfig']
    opath = ['WorldConfig', 'Objects', 'Handle', 'Objects', 'Object']
    for parents, name, raw, is_text in binary_fields(data):
        text = (bytes(raw).decode('utf-8' if is_text else 'utf-16le', 'replace').rstrip('\0')
                if raw and (is_text or name in ('Name','Filename')) else '')
        if parents == ipath[:-1] and name == 'IslandConfig':
            island = dict(fertilities=[])
            islands.append(island)
        elif island is not None and parents == ipath:
            if name in ('Filename', 'Name', 'IslandID', 'Type', 'PositionX', 'PositionZ', 'Width', 'Height'):
                island[name] = text
        if parents == ipath+['m_FertilityV2'] and name == 'i':
            fert = {}
            island['fertilities'].append(fert)
        elif fert is not None and parents == ipath+['m_FertilityV2','i'] and name in ('m_Fertility','m_NativeFertility'):
            fert[name] = int(text)
        if parents == ['WorldConfig','ObjectConfigs'] and name == 'k':
            config_id = text
            configs[config_id] = {}
        elif parents == ['WorldConfig','ObjectConfigs','v']:
            config_kind = name
        elif parents == ['WorldConfig','ObjectConfigs','v','IntValues']:
            if name == 'k':
                config_key = text
            elif name == 'v' and config_kind == 'IntValues':
                configs[config_id][config_key] = text
        if parents == opath[:-1] and name == 'Object':
            obj = {}
            objects.append(obj)
        elif obj is not None and parents == opath and name in ('m_ID','m_GUID','islandID'):
            obj[name] = text
    resource_types = ('Stone','Quartz','Brine','Coal','Copper','Iron','Gold','Pearls','FurAnimals')
    fertilities = ('NoFertility','Grass','Wood','Dates','Spices','Cider','Hemp','Wheat','Herbs','Grape','Bees','Clay','Rose','Coffee','Indigo','Silk','Almond','Sugarcane','Wildcard')
    by_island = {}
    for obj in objects:
        if obj.get('m_GUID') not in ('600','601','602','603','604','605'):
            continue
        entry = by_island.setdefault(obj.get('islandID'), dict(resources=set(), rivers=0, open=False))
        if obj['m_GUID'] == '603':
            entry['rivers'] += 1
            continue
        value = configs.get(obj.get('m_ID'), {}).get('0')
        # The original Resource_cave asset (602) is the fixed fur-animal site;
        # infinite, untouched caves need no per-object configuration in saves.
        if value is None and obj['m_GUID'] == '602':
            value = '8'
        if value is not None and value.isdigit() and int(value) < len(resource_types):
            entry['resources'].add(resource_types[int(value)])
        else:
            entry['open'] = True
    rows = []
    for island in islands:
        filename = normalize(island.get('Filename',''))
        if not filename:
            continue
        model = rules()['anno1404']['models'].get(filename,{})
        role = int(island.get('Type', '-1'))
        state = model.get('state','open')
        if role in (2,3,4,5):
            state = 'nonbuildable'
        elif role not in range(7):
            state = 'open'
        if 'scenario_21_witches' in filename:
            state = 'open'
        resources = by_island.get(island.get('IslandID'),dict(resources=set(),rivers=0,open=False))
        names = [dict(key='islands.resource.'+v) for v in sorted(resources['resources'])]
        for slot in island['fertilities']:
            native = slot.get('m_NativeFertility',0)
            value = slot.get('m_Fertility',0)
            if value > 2:
                if value < len(fertilities):
                    resource = dict(key='islands.fertility.'+fertilities[value])
                    if native == 18 and value != 18:
                        resource['seeded'] = True
                    names.append(resource)
                else:
                    names.append(dict(name=f'ID {value}',unknown=True))
                    resources['open'] = True
        name = island.get('Name','')
        if not name or name.lower().startswith('scenario_'):
            name = model.get('name',name)
        rows.append(dict(file=filename, area=island.get('IslandID'),
                         name=name,
                         position=[int(island.get('PositionX',0)),int(island.get('PositionZ',0))],
                         extent=[int(island.get('Width',0)),int(island.get('Height',0))],
                         state=state, resources=names, resources_open=resources['open'],rivers=resources['rivers']))
    from shared.anno_island_details import legacy_settlements
    settlements = legacy_settlements(data, settlement_fields or binary_fields)
    for row in rows:
        row['settlements'] = settlements.get(str(row['area']), [])
        row['occupied'] = bool(row['settlements'])
    return summarize(rows)
