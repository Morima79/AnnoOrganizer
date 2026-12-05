"""Protect selection through runtime links, including unused and completed quests."""
from pathlib import Path
import struct
import unittest

from anno1404.tools import analyze_saves as maps
from shared.anno_victory1404 import (
    QUEST_PATH, QUEST_TARGETS, VICTORY_KEYS, read_victory_conditions,
)


def quest(identity, guid, children=(), start=100, state=2):
    rows = [(QUEST_PATH, 'Quest', b'', False)]
    fields = {'m_QuestID': str(identity).encode(), 'QuestGUID': str(guid).encode(),
              'm_StartTime': str(start).encode(), 'm_QuestState': str(state).encode(),
              'm_SubQuests': b''.join(struct.pack('<I', value) for value in children)}
    rows += [(QUEST_PATH + ['Quest'], key, value, True) for key, value in fields.items()]
    return rows


class VictoryTests(unittest.TestCase):
    def read(self, rows):
        return read_victory_conditions(b'', lambda _: iter(rows))

    def test_every_verified_target_resolves_by_runtime_id(self):
        for guid, (key, target) in QUEST_TARGETS.items():
            for parent in [8050142, 8051176, 8051181]:
                with self.subTest(guid=guid, parent=parent):
                    result = self.read(quest(9, parent, [42]) + quest(42, guid))
                    self.assertEqual(result[key], target)
                    self.assertEqual({v for k, v in result.items() if k != key}, {'off'})

    def test_unused_templates_and_child_completion_do_not_change_selection(self):
        rows = quest(352, 8050142, [385])
        rows += quest(385, 8051100, state=3)
        rows += quest(390, 8051110, start=-1, state=1)
        rows += quest(391, 8051112, start=-1, state=1)
        rows += quest(353, 8051176, start=-1, state=0)
        self.assertEqual(self.read(rows)['VictoryMetropolisQuests'], '15')

    def test_no_conditions_is_distinct_from_missing_evidence(self):
        self.assertEqual(set(self.read(quest(1, 8050142)).values()), {'off'})
        self.assertEqual(set(self.read(quest(1, 8050142, start=-1, state=0)).values()), {'off'})
        self.assertEqual(set(self.read([]).values()), {''})
        self.assertEqual(set(read_victory_conditions(b'', maps.binary_fields).values()), {''})

    def test_incomplete_unknown_or_conflicting_links_stay_unknown(self):
        cases = [quest(1, 8050142, [99]),
                 quest(1, 8050142, [2]) + quest(2, 999999),
                 quest(1, 8050142, [2, 3]) + quest(2, 8051110) + quest(3, 8051112),
                 quest(1, 8050142) + quest(2, 8051176),
                 quest(1, 8050142, [2]) + quest(2, 8051110) + quest(2, 8051112),
                 quest(1, 8050142)[:-1]]
        malformed = quest(1, 8050142)
        malformed[-1] = (QUEST_PATH + ['Quest'], 'm_SubQuests', b'x', False)
        cases.append(malformed)
        for rows in cases:
            with self.subTest(rows=rows):
                self.assertEqual(set(self.read(rows).values()), {''})

    def test_nested_monument_objectives_are_not_duplicate_conditions(self):
        rows = quest(1, 8050142, [2]) + quest(2, 8050801, [3, 4])
        rows += quest(3, 8050799) + quest(4, 8050800)
        self.assertEqual(self.read(rows)['VictoryMonument'], 'both')

    def test_bundled_endless_demo_reaches_the_display_settings(self):
        path = Path(__file__).resolve().parents[1] / 'anno1404/demo/saves/Demo-04/demo-04.sww'
        result = maps.read_save(path, path.parent, path.parent, render=False)
        self.assertEqual(result['display_settings']['VictoryMetropolisQuests'], '30')
        self.assertEqual(result['display_settings']['VictoryNoblemen'], '10000')
        self.assertEqual(len([k for k in VICTORY_KEYS if result['display_settings'][k] != 'off']), 10)


if __name__ == '__main__':
    unittest.main()
