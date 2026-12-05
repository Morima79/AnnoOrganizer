"""Resolve endless-game victory targets through saved quest-instance links.

GUIDs and target amounts were verified in the installed base/Venice quest
definitions and two controlled History Edition saves on 2026-12-05.
The legacy WorldConfig/VC* fields do not fully represent the chosen conditions.
"""
import struct


VICTORY_KEYS = (
    'VictoryGold', 'VictoryPopulation', 'VictoryQuests', 'VictoryMonument',
    'VictoryDiplomacy', 'VictoryShips', 'VictoryEnvoys', 'VictoryNoblemen',
    'VictoryAchievements', 'VictoryMetropolisQuests',
)
ROOT_GUIDS = {8050142, *range(8051176, 8051182)}
QUEST_TARGETS = {
    8050141: ('VictoryGold', '150000'),
    8050143: ('VictoryGold', '500000'),
    8050144: ('VictoryGold', '1000000'),
    8050145: ('VictoryPopulation', '5000'),
    8050146: ('VictoryPopulation', '10000'),
    8050147: ('VictoryPopulation', '30000'),
    8050799: ('VictoryMonument', 'cathedral'),
    8050800: ('VictoryMonument', 'mosque'),
    8050801: ('VictoryMonument', 'both'),
    8050802: ('VictoryQuests', '25'),
    8050803: ('VictoryQuests', '50'),
    8050804: ('VictoryQuests', '100'),
    8050805: ('VictoryDiplomacy', 'survivor'),
    8050806: ('VictoryDiplomacy', 'alliance'),
    8050807: ('VictoryShips', '20'),
    8050808: ('VictoryShips', '40'),
    8050809: ('VictoryShips', '80'),
    8050810: ('VictoryEnvoys', '2000'),
    8050811: ('VictoryEnvoys', '5000'),
    8050812: ('VictoryEnvoys', '10000'),
    8050813: ('VictoryNoblemen', '2000'),
    8050814: ('VictoryNoblemen', '5000'),
    8050815: ('VictoryNoblemen', '10000'),
    8050816: ('VictoryAchievements', 'on'),
    8051110: ('VictoryMetropolisQuests', '5'),
    8051100: ('VictoryMetropolisQuests', '15'),
    8051112: ('VictoryMetropolisQuests', '30'),
    8051102: ('VictoryEmperorQuests', '5'),
    8051096: ('VictoryEmperorQuests', '10'),
    8051104: ('VictoryEmperorQuests', '20'),
    8051106: ('VictorySultanQuests', '5'),
    8051098: ('VictorySultanQuests', '10'),
    8051108: ('VictorySultanQuests', '20'),
}
QUEST_PATH = ['WorldConfig', 'm_QuestManager', 'm_QuestPoolList',
              'm_QuestPools', 'v', 'Quests']


def _quest_instances(data, fields):
    """Read direct quest leaves without decoding packed integer arrays as text."""
    quests = []
    current = None
    for parents, name, value, _ in fields(data):
        if parents == QUEST_PATH and name == 'Quest':
            current = {}
            quests.append(current)
        elif parents == QUEST_PATH + ['Quest'] and current is not None:
            if name in {'QuestGUID', 'm_QuestID', 'm_StartTime', 'm_SubQuests', 'm_QuestState'}:
                current[name] = bytes(value)
        elif len(parents) <= len(QUEST_PATH):
            current = None
    return quests


def read_victory_conditions(data, fields):
    """Return display targets, keeping incomplete or conflicting evidence unknown.

    m_SubQuests contains little-endian runtime quest IDs, not asset GUIDs.
    Resolve only direct children of the selected end quest; unused templates,
    completed child states and nested monument objectives do not change selection.
    """
    unknown = dict.fromkeys(VICTORY_KEYS, '')
    try:
        quests = _quest_instances(data, fields)
        roots = [q for q in quests if int(q.get('QuestGUID', b'-1')) in ROOT_GUIDS]
        selected = [q for q in roots if int(q.get('m_StartTime', b'-1')) >= 0
                    or q.get('m_SubQuests')]
        if not selected:
            # A wholly inactive end-quest catalogue is the saved disabled state.
            return (dict.fromkeys(VICTORY_KEYS, 'off') if roots and
                    all(q.get('m_QuestState') == b'0' and 'm_SubQuests' in q
                        for q in roots) else unknown)
        if len(selected) != 1:
            return unknown
        by_id = {}
        for q in quests:
            identity = int(q['m_QuestID'])
            if identity in by_id:
                return unknown
            by_id[identity] = q
        packed = selected[0]['m_SubQuests']
        if len(packed) % 4:
            return unknown
        result = dict.fromkeys(VICTORY_KEYS, 'off')
        seen = set()
        for (identity,) in struct.iter_unpack('<I', packed):
            child = by_id[identity]
            key, target = QUEST_TARGETS[int(child['QuestGUID'])]
            if key in seen:
                return unknown
            seen.add(key)
            result[key] = target
        return result
    except (ValueError, KeyError, struct.error):
        return unknown
