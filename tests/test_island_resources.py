"""Protect current seed slots, hidden engine data and linked map geometry."""
import unittest
import re
from unittest.mock import patch

from shared.anno_island_gallery import render_inventory, icon_css, icon_catalog
from shared.anno_island_geometry import modern_points, set_projection
from shared.anno_island_inventory import legacy_inventory, modern_inventory, summarize, count_caption
from shared.anno_island_details import attach_modern_identities, modern_area_names
from shared.anno_island_details import legacy_settlements
import struct


class IslandResourceTests(unittest.TestCase):
    def test_modern_island_name_and_owner_share_title_line(self):
        for game in ('anno117', 'anno1800'):
            for settlements, expected in (
                    ([dict(name='City & Port', owner='Player <1>')], 'City &amp; Port · Player &lt;1&gt;'),
                    ([dict(name='City')], 'City'),
                    ([dict(owner='Player')], 'Player'),
                    ([{}, dict(name='City', owner='Player'), dict(owner='Other')], 'City · Player')):
                with self.subTest(game=game, settlements=settlements):
                    inventory = dict(islands=[dict(state='buildable', resources=[], settlements=settlements)])
                    page = render_inventory(inventory, game)
                    heading = page.split('<span class="island-heading">', 1)[1].split(
                        '<span class="island-compact">', 1)[0]
                    self.assertIn('class="island-settlement island-title-identity" data-i18n-ignore> · '
                                  + expected + '</span>', heading)
                    self.assertEqual(heading.count('island-title-identity'), 1)
                    if any(s.get('owner') == 'Other' for s in settlements):
                        self.assertIn('class="island-settlement" data-i18n-ignore>Other</span>', heading)
            empty = render_inventory(dict(islands=[dict(state='buildable', resources=[])]), game)
            self.assertNotIn('island-title-identity', empty)

    def test_identical_icon_assets_are_embedded_once_for_all_resource_ids(self):
        import base64
        from shared.anno_island_gallery import ROOT
        definitions = icon_catalog()['anno1800']
        self.assertEqual(definitions['1010507']['icon'], definitions['116038']['icon'])
        css = icon_css('anno1800')
        gold = [rule for rule in css.splitlines() if '.ri-anno1800-1010507' in rule]
        self.assertEqual(len(gold), 1)
        self.assertIn('.ri-anno1800-116038', gold[0].split('{', 1)[0])
        payload = base64.b64encode((ROOT/'resource_icons'/definitions['1010507']['icon']).read_bytes()).decode()
        self.assertEqual(css.count(payload), 1)

    def test_filter_uses_owner_ids_and_retains_shared_own_islands(self):
        base = ('GameSessionManager', 'AreaInfo', '[]')
        rows = []
        for area, owner in ((1, 0), (2, 3), (3, 65535)):
            rows.extend([(base, struct.pack('<H', area)),
                         (base+('Owner', 'id'), struct.pack('<H', owner))])
        with patch('shared.anno_island_details.fields', return_value=iter(rows)):
            areas = modern_area_names(b'', {}, {'0': 'Same name', '3': 'Same name'}, own_id=0)
        self.assertEqual([areas[i]['is_own'] for i in range(1, 4)], [True, False, False])
        for own in (False, True):
            settlements = [dict(owner='Other'), dict(owner='You', is_own=own)]
            inventory = dict(islands=[dict(state='buildable', resources=[], settlements=settlements)])
            for game in ('anno117', 'anno1800', 'anno1404'):
                self.assertIn(f'data-own="{str(own).lower()}"', render_inventory(inventory, game))

    def test_1404_visible_name_matches_native_selection(self):
        engine = ['WorldConfig', 'm_GameEngine']
        world = engine + ['m_WorldManager', 'Island_1']
        objects = ['WorldConfig', 'Objects', 'Handle', 'Objects']
        def read(owners, current, populations, buildings):
            rows = [(engine, 'm_CurPlayerID', str(current).encode(), True)]
            for owner in owners:
                path = engine + ['m_Players']
                rows.append((path, 'i', b'', False))
                for key, value in dict(m_PlayerID=owner, m_Name=f'Player {owner}',
                                       m_Type=1, m_IsPlayerActive=1).items():
                    rows.append((path + ['i'], key, str(value).encode(), True))
                rows.append((world, f'm_CityName{owner}', f'City {owner}'.encode(), True))
                rows.append((objects, 'Object', b'', False))
                for key, value in dict(m_GUID=35000, islandID=1, m_PlayerID=owner).items():
                    rows.append((objects + ['Object'], key, str(value).encode(), True))
            rows.append((world, 'm_ResidentCount', struct.pack('<8i', *populations), False))
            for owner in range(30):
                rows.append((world + ['m_BuildingListsKontor'], 'i',
                             b'\0' * (4 * buildings.get(owner, 0)), False))
            return rows
        cases = [
            # Single foreign owner, shared own island, population over building count.
            ([2], 99, [0]*8, {2:1}, 2),
            ([0, 1, 2], 1, [100, 1, 1000, 0, 0, 0, 0, 0], {0:50, 1:1, 2:200}, 1),
            ([1, 3], 0, [0, 1, 0, 50, 0, 0, 0, 0], {1:100, 3:2}, 3),
            # Native zero-population fallback, then numeric ID for equal totals.
            ([1, 3], 0, [0]*8, {1:47, 3:40}, 1),
            ([2, 10], 0, [0]*8, {2:5, 10:5}, 2),
            ([1, 3], 99, [0, 50, 0, 50, 0, 0, 0, 0], {1:1, 3:100}, 1),
        ]
        from anno1404.tools.analyze_saves import SaveFields
        for owners, current, populations, buildings, selected in cases:
            with self.subTest(owners=owners, current=current, selected=selected):
                rows = read(owners, current, populations, buildings)
                settlements = legacy_settlements(b'', lambda _: iter(rows))['1']
                self.assertEqual([s['name'] for s in settlements if s['is_display_name']],
                                 [f'City {selected}'])
                inventory = dict(islands=[dict(state='buildable', resources=[], settlements=settlements)])
                page = render_inventory(inventory, 'anno1404')
                self.assertIn('class="island-settlement island-title-identity" data-i18n-ignore> · '
                              f'City {selected} · Player {selected}</span>', page)
                heading = page.split('<span class="island-heading">', 1)[1].split(
                    '<span class="island-compact">', 1)[0]
                first_identity = re.search(r'class="island-settlement[^\"]*" data-i18n-ignore>(.*?)</span>', heading)[1]
                self.assertEqual(first_identity, f' · City {selected} · Player {selected}')
                for owner in owners:
                    if owner != selected:
                        self.assertIn(f'<span class="island-settlement" data-i18n-ignore>Player {owner}</span>', heading)
                for owner in owners:
                    self.assertEqual(f'City {owner}<' in page or f'City {owner} ·' in page, owner == selected)
                    self.assertEqual(page.count(f'Player {owner}<'), 1)
                    self.assertIn(f'City {owner}', render_inventory(inventory, 'anno1800'))
                with patch('anno1404.tools.analyze_saves.binary_fields', return_value=iter(rows)):
                    projected = SaveFields(b'')
                self.assertEqual(legacy_settlements(b'', projected.reader('settlements'))['1'], settlements)

    def test_free_and_planted_seed_slots_follow_native_fertilities_in_all_views(self):
        for slot in [dict(key='islands.fertility.Wildcard'),
                     dict(key='islands.fertility.Coffee', seeded=True)]:
            with self.subTest(slot=slot):
                resources = [slot, dict(key='islands.resource.Iron'),
                             dict(key='islands.fertility.Wheat'),
                             dict(key='islands.fertility.Hemp')]
                inventory = dict(islands=[dict(state='buildable', resources=resources)])
                page = render_inventory(inventory, 'anno1404')
                expected = ['islands.fertility.Wheat', 'islands.fertility.Hemp',
                            slot['key'], 'islands.resource.Iron']
                # Compact icons and expanded body share the order; hover clones the body.
                self.assertEqual(re.findall(r'data-resource="([^"]+)"', page), expected * 2)
                self.assertIs(resources[0], slot)

    def test_free_count_uses_saved_occupancy_instead_of_displayed_owner_name(self):
        result=summarize([dict(state='buildable',occupied=True,settlements=[dict(owner='')]),
                          dict(state='buildable',occupied=False),
                          dict(state='nonbuildable',occupied=False),dict(state='open',occupied=False)])
        self.assertEqual(result['free'],1)
        self.assertEqual(count_caption(result),'2 bebaubar · 1 frei')
        self.assertIsNone(summarize([dict(state='buildable')])['free'])

    def test_owner_defaults_and_unknown_profile_names_do_not_become_free_islands(self):
        p=('GameSessionManager','AreaInfo','[]')
        rows=[(p,struct.pack('<H',1)),(p,b''),(p+('OwnerProfile',),struct.pack('<I',999)),
              (p,struct.pack('<H',2)),
              (p,struct.pack('<H',3)),(p+('Owner',),b''),(p+('Owner','id'),struct.pack('<H',0)),
              (p,struct.pack('<H',4)),(p+('Owner',),b''),(p+('Owner','id'),struct.pack('<H',0xffff)),
              (p,struct.pack('<H',5)),(p+('Owner',),b'')]
        with patch('shared.anno_island_details.fields',return_value=iter(rows)):
            identities=modern_area_names(b'',{}, {'0':'Human'})
        self.assertEqual([identities[i]['occupied'] for i in range(1,6)],[True,False,True,False,False])

    def test_current_seed_slot_and_seeded_crop_are_distinct(self):
        def read(_):
            base = ['WorldConfig','Islands','v','IslandConfig']
            for number, current, native in ((1,18,0),(2,6,18),(3,6,0)):
                yield base[:-1], 'IslandConfig', b'', False
                for key, value in [('IslandID',str(number)),('Type','0'),('Filename','known.isd')]:
                    yield base,key,value.encode(),True
                yield base+['m_FertilityV2'],'i',b'',False
                for key, value in [('m_Fertility',current),('m_NativeFertility',native)]:
                    yield base+['m_FertilityV2','i'],key,str(value).encode(),True
        with patch('shared.anno_island_inventory.rules', return_value={'anno1404':{'models':{'known.isd':{'state':'buildable'}}}}):
            result = legacy_inventory(b'',read)
        resources = [r['resources'] for r in result['islands']]
        self.assertEqual(resources, [[{'key':'islands.fertility.Wildcard'}],
                                     [{'key':'islands.fertility.Hemp','seeded':True}],
                                     [{'key':'islands.fertility.Hemp'}]])
        page = render_inventory(result,'anno1404')
        self.assertIn('is-seeded',page)
        self.assertNotIn('known.isd',page)
        self.assertNotIn('m_Fertility',page)

    def test_nonbuildable_and_unresolved_never_enter_resource_overview(self):
        rows = [dict(state=state,resources=[dict(key=key)],area=99,name='EngineName',position=[1,2])
                for state,key in [('buildable','islands.resource.Iron'),
                                  ('nonbuildable','islands.resource.Gold'),('open','islands.resource.Coal')]]
        page = render_inventory(dict(islands=rows),'anno1404')
        self.assertIn('islands.resource.Iron',page)
        self.assertNotIn('islands.resource.Gold',page)
        self.assertNotIn('islands.resource.Coal',page)
        self.assertNotIn('EngineName',page)

    def test_rotation_uses_full_model_size_and_saved_position(self):
        row = dict(file='model',area=2,position=[100,200],state='buildable')
        model={'anno117':{'model':dict(size=[20,30],areas={'2':[[1,2],[3,2],[3,4]]})}}
        with patch('shared.anno_island_geometry.shapes',return_value=model):
            self.assertEqual(modern_points('anno117',row,1),[[128,201],[128,203],[126,203]])

    def test_saved_object_positions_establish_identity_independent_of_order(self):
        row=dict(file='model',area=2,element=77,position=[100,200],settlements=[])
        model={'anno1800':{'model':dict(size=[20,30],areas={'2':[[0,0],[10,0],[10,10],[0,10]]})}}
        identities={16387:dict(name='Saved name',owner='Player')}
        path=('GameSessionManager','AreaManagers','AreaManager_16387','AreaObjectManager','GameObject','objects','[]','Position')
        with patch('shared.anno_island_geometry.shapes',return_value=model), \
             patch('shared.anno_island_details.fields',return_value=iter([(path,struct.pack('<3f',103,0,205))])):
            attach_modern_identities('anno1800',b'',[row],identities)
        self.assertEqual(row['runtime_area'],16387)
        self.assertEqual(row['settlements'],[identities[16387]])

    def test_missing_spatial_evidence_never_guesses_an_owner(self):
        row=dict(file='model',area=2,element=77,position=[100,200],settlements=[])
        with patch('shared.anno_island_details.fields',return_value=iter([])):
            attach_modern_identities('anno1800',b'',[row],{16387:dict(name='Name',owner='Player')})
        self.assertEqual(row['settlements'],[])

    def test_empty_island_is_free_only_after_all_claimed_areas_are_located(self):
        row=dict(file='model',area=2,position=[100,200],settlements=[])
        for occupied,expected in ((False,False),(True,None)):
            with self.subTest(occupied=occupied), patch('shared.anno_island_details.fields',return_value=iter([])):
                candidate=dict(row)
                attach_modern_identities('anno1800',b'',[candidate],{16387:dict(name='',owner='',occupied=occupied)})
                self.assertIs(candidate.get('occupied'),expected)


if __name__ == '__main__':
    unittest.main()
