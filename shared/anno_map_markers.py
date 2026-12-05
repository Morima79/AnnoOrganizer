"""Identify explicit special-island roles and draw high-contrast map markers."""
from io import BytesIO
from pathlib import PurePosixPath
import xml.etree.ElementTree as ET

MARKERS = {'pirate': ('P', '#a63232', 'Piraten'),
           'trader': ('H', '#896015', 'Freie Händler'),
           'quest': ('Q', '#7258a8', 'Quest'),
           'barter': ('T', '#287a70', 'Neutrale Kräfte'),
           'project': ('B', '#246e98', 'Bauprojekt')}


def draw_map_title(draw, title, seed, save_name, font, position, width, fill):
    """Fit the complete source identity into the existing image header."""
    label = f'{title} - {seed} - {save_name}' if save_name else title
    while draw.textlength(label, font=font) > width and font.size > 1:
        font = font.font_variant(size=font.size-1)
    draw.text(position, label, font=font, fill=fill)


def island_role_117(filename):
    """Only classify the game's explicitly named third-party island assets."""
    path = filename.lower().replace('\\', '/')
    if '/islands/3rdparty/' not in path:
        return None
    stem = PurePosixPath(path).stem
    for role in ('pirate', 'trader'):
        if '_3rdparty_' + role + '_' in stem:
            return role
    return None


def special_island_data(data, text_data=None, dataset_data=None):
    """Join RandomIsland roles to participant names in the installed assets."""
    texts, guid_texts = {}, {}
    if text_data:
        tree = ET.fromstring(text_data)
        texts = {item.findtext('LineId'): item.findtext('Text') for item in tree.findall('./Texts/Text')
                 if item.findtext('LineId') is not None}
        guid_texts = {item.findtext('GUID'): item.findtext('Text') for item in tree.findall('./Texts/Text')
                      if item.findtext('GUID') is not None}
    islands, participants, colors, profiles = {}, {}, {}, {}
    for _, asset in ET.iterparse(BytesIO(data), events=('end',)):
        if asset.tag != 'Asset' or asset.find('Values') is None:
            continue
        island = asset.find('Values/RandomIsland')
        if island is not None:
            path = island.findtext('FilePath')
            kind = island.findtext('IslandType')
            role = {'PirateIsland': 'pirate', 'ThirdParty': 'trader'}.get(kind)
            if path and role:
                participant = island.findtext('ThirdPartyProfile') or island.findtext('ThirdPartyParticipant')
                if participant:
                    islands[path.lower().replace('\\', '/')] = (role, participant)
        values = asset.find('Values')
        guid = values.findtext('Standard/GUID')
        if guid:
            profiles[guid] = dict(base=asset.findtext('BaseAssetGUID'),
                                  player=values.find('ConstructionAI') is not None,
                                  third_party=values.find('ThirdParty') is not None or values.find('Trader') is not None,
                                  trader=values.find('Trader') is not None,
                                  goods_trader=(values.findtext('Trader/GoodsTrader') != '0'
                                                if values.findtext('Trader/GoodsTrader') is not None else None),
                                  item_crafter=values.find('ItemCrafter') is not None,
                                  pirate=values.find('Pirate') is not None,
                                  crafter=values.find('ItemCrafterBuilding') is not None,
                                  color_guid=values.findtext('Participant/DefaultColor') or values.findtext('Profile/DefaultColor'))
        for entry in values.iter():
            if entry.tag.startswith('Color') and entry.tag[5:].isdigit() and entry.findtext('ParticipantColor'):
                try:
                    colors[entry.tag] = f'#{int(entry.findtext("ParticipantColor")) & 0xffffff:06x}'
                except ValueError:
                    pass
        color = values.findtext('ParticipantColor/ParticipantUIColor/None')
        if color is not None and values.findtext('Standard/GUID'):
            try:
                colors[values.findtext('Standard/GUID')] = f'#{int(color) & 0xffffff:06x}'
            except ValueError:
                pass
        text_id = values.findtext('Text/OasisId') or values.findtext('Text/LineID')
        name = (guid_texts.get(guid) or (texts.get(text_id) if text_id is not None else None)
                or values.findtext('Text/LocaText/English/Text'))
        if name:
            for identity in (values.findtext('Standard/GUID'), values.findtext('Profile/ParticipantID')):
                if identity:
                    participants[identity] = name
        asset.clear()
    resolved = {}
    def profile_data(guid, visiting=None):
        if guid in resolved:
            return resolved[guid]
        visiting = (visiting or set()) | {guid}
        source = profiles[guid]
        parent = profile_data(source['base'], visiting) if source['base'] in profiles and source['base'] not in visiting else {}
        result = dict(player=source['player'] or parent.get('player', False),
                      name=participants.get(guid) or parent.get('name'),
                      third_party=source['third_party'] or parent.get('third_party', False),
                      trader=source['trader'] or parent.get('trader', False),
                      goods_trader=(source['goods_trader'] if source['goods_trader'] is not None
                                    else parent.get('goods_trader', True)),
                      item_crafter=source['item_crafter'] or parent.get('item_crafter', False),
                      pirate=source['pirate'] or parent.get('pirate', False),
                      crafter=source['crafter'] or parent.get('crafter', False),
                      color_guid=source['color_guid'] or parent.get('color_guid'))
        resolved[guid] = result
        return result
    players, npcs, crafting_buildings = {}, {}, []
    for guid in profiles:
        profile = profile_data(guid)
        if profile['name']:
            participants.setdefault(guid, profile['name'])
        if profile['player'] and not profile['third_party'] and guid in participants:
            players[guid] = dict(name=participants[guid], color_guid=profile['color_guid'])
        if not profile['player'] and profile['third_party'] and guid in participants:
            trades = profile['trader'] and (profile['goods_trader'] or profile['item_crafter'])
            role = ('pirate' if profile['pirate'] else 'trader' if trades
                    else 'quest' if profile['trader'] else None)
            if role:
                npcs[guid] = dict(name=participants[guid], role=role)
        if profile['crafter'] and guid.isdigit():
            crafting_buildings.append(int(guid))
    color_ids = {}
    if dataset_data:
        for dataset in ET.fromstring(dataset_data).iter('DataSet'):
            if dataset.findtext('Name') == 'ParticipantColors':
                color_ids.update({item.findtext('Id'): item.findtext('Name') for item in dataset.findall('Items/Item')
                                  if item.findtext('Id') is not None and item.findtext('Name')})
    return {'islands': {path: {'role': role, 'name': participants.get(identity, 'Name unbekannt')}
                        for path, (role, identity) in islands.items()},
            'names': participants, 'colors': colors, 'color_ids': color_ids, 'players': players,
            'npcs': npcs, 'crafting_buildings': crafting_buildings}


def draw_owned_flag(draw, position, color):
    """Use one colour key for owned areas without renumbering special places."""
    x, y = position
    draw.line((x, y-22, x, y+15), fill='#10212a', width=7)
    draw.line((x, y-22, x, y+15), fill='white', width=3)
    flag = ((x+1, y-22), (x+29, y-11), (x+1, y))
    draw.line((*flag, flag[0]), fill='#10212a', width=6, joint='curve')
    draw.polygon(flag, fill=color, outline='white', width=2)


def draw_markers(draw, markers, font):
    """Draw after terrain composition so neighbouring islands cannot hide markers."""
    for number, (identity, x, y) in enumerate(markers, 1):
        _, color, _ = MARKERS[identity['role']]
        draw.ellipse((x-13, y-13, x+13, y+13), fill=color, outline='white', width=2)
        draw.text((x, y), str(number), font=font, fill='white', anchor='mm')


def legend_lines(draw, text, font, width):
    """Wrap labels identically when measuring and drawing a legend."""
    lines, line = [], ''
    for word in text.split():
        candidate = (line+' '+word).strip()
        if line and draw.textlength(candidate, font=font) > width:
            lines.append(line)
            line = word
        else:
            line = candidate
    return [*lines, line]


def draw_legend(draw, markers, position, font, width, scale=1):
    """List names vertically in the right margin without truncating them."""
    x, y = position
    draw.text((x, y), 'Legende', font=font, fill='white')
    indent, line_height, entry_height, badge = (round(n*scale) for n in (44, 29, 84, 32))
    y += indent
    for index, (identity, _, _) in enumerate(markers):
        _, color, label = MARKERS[identity['role']]
        draw.ellipse((x, y, x+badge, y+badge), fill=color, outline='white', width=2)
        draw.text((x+badge/2, y+badge/2), str(index+1), font=font, fill='white', anchor='mm')
        lines = legend_lines(draw, identity['name'], font, width-indent)
        for line in lines[:-1]:
            draw.text((x+indent, y), line, font=font, fill='white')
            y += line_height
        draw.text((x+indent, y), lines[-1], font=font, fill='white')
        draw.text((x+indent, y+line_height), label, font=font, fill='#c5d1d4')
        y += entry_height
    return y


def landscape_sheet(image, world_box, markers, font, background, water, own_color=None,
                    own_label='Eigene Inseln', other_players=()):
    """Keep the original three margins and add a compact right legend."""
    from PIL import Image, ImageDraw
    left, top, right, bottom = world_box
    side = max(right-left, bottom-top)
    height = top+side+image.height-bottom
    sheet = Image.new('RGB', (round(height*1.3), height), background)
    draw = ImageDraw.Draw(sheet)
    draw.rectangle((left, top, left+side-1, top+side-1), fill=water)
    sheet.paste(image.crop(world_box).convert('RGB'),
                (left+(side-(right-left))//2, top+(side-(bottom-top))//2))
    sheet.paste(image.crop((0, 0, image.width, top)).convert('RGB'), (0, 0))
    sheet.paste(image.crop((0, bottom, image.width, image.height)).convert('RGB'), (0, top+side))
    legend_x = left+side+left
    if markers or own_color or other_players:
        legend_width = sheet.width-legend_x-left
        original_size = getattr(font, 'size', 23)
        scale = 1
        # Keep the largest readable font that fits without resizing the world or sheet.
        while True:
            indent, line_height, entry_height, player_height = (round(n*scale) for n in (44, 29, 84, 68))
            needed = indent + sum(entry_height + (len(legend_lines(draw, m['name'], font, legend_width-indent))-1)*line_height
                                  for m, _, _ in markers)
            needed += player_height if own_color else 0
            needed += sum(player_height + (len(legend_lines(draw, p['name'], font, legend_width-44))-1)*line_height
                          for p in other_players)
            if needed <= side or getattr(font, 'size', 12) <= 12 or not hasattr(font, 'font_variant'):
                break
            font = font.font_variant(size=font.size-1)
            scale = font.size/original_size
        y = draw_legend(draw, markers, (legend_x, top), font, legend_width, scale)
        if own_color:
            draw_owned_flag(draw, (legend_x+8, y+17), own_color)
            draw.text((legend_x+44, y), own_label, font=font, fill='white')
            y += player_height
        for player in other_players:
            draw_owned_flag(draw, (legend_x+8, y+17), player['color'])
            lines = legend_lines(draw, player['name'], font, legend_width-44)
            for line in lines[:-1]:
                draw.text((legend_x+44, y), line, font=font, fill='white')
                y += line_height
            draw.text((legend_x+44, y), lines[-1], font=font, fill='white')
            y += player_height
    return sheet
