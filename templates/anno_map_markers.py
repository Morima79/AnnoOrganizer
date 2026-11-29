"""Identify explicit special-island roles and draw high-contrast map markers."""
from io import BytesIO
from pathlib import PurePosixPath
import xml.etree.ElementTree as ET

MARKERS = {'pirate': ('P', '#a63232', 'Piraten'),
           'trader': ('H', '#896015', 'Freie Händler')}


def island_role_117(filename):
    """Only classify the game's explicitly named third-party island assets."""
    path = filename.lower().replace('\\', '/')
    if '/islands/3rdparty/' not in path:
        return None
    stem = PurePosixPath(path).stem
    for role in MARKERS:
        if '_3rdparty_' + role + '_' in stem:
            return role
    return None


def special_islands(data, text_data=None):
    """Join RandomIsland roles to participant names in the installed assets."""
    texts = {}
    if text_data:
        tree = ET.fromstring(text_data)
        texts = {item.findtext('LineId'): item.findtext('Text') for item in tree.findall('./Texts/Text')}
    islands, participants = {}, {}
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
        name = (texts.get(values.findtext('Text/OasisId') or values.findtext('Text/LineID'))
                or values.findtext('Text/LocaText/English/Text'))
        if name:
            for identity in (values.findtext('Standard/GUID'), values.findtext('Profile/ParticipantID')):
                if identity:
                    participants[identity] = name
        asset.clear()
    return {path: {'role': role, 'name': participants.get(identity, 'Name unbekannt')}
            for path, (role, identity) in islands.items()}


def draw_markers(draw, markers, font):
    """Draw after terrain composition so neighbouring islands cannot hide markers."""
    for number, (identity, x, y) in enumerate(markers, 1):
        _, color, _ = MARKERS[identity['role']]
        draw.ellipse((x-13, y-13, x+13, y+13), fill=color, outline='white', width=2)
        draw.text((x, y), str(number), font=font, fill='white', anchor='mm')


def draw_legend(draw, markers, position, font):
    """List every numbered island, keeping the same order as the map markers."""
    x, y = position
    for index, (identity, _, _) in enumerate(markers):
        _, color, label = MARKERS[identity['role']]
        text = f"{index+1}  {identity['name']} · {label}"
        left, top = x+(index%2)*410, y+(index//2)*23
        draw.rounded_rectangle((left, top, left+draw.textlength(text, font=font)+12, top+20),
                               radius=3, fill=color)
        draw.text((left+6, top+2), text, font=font, fill='white')
