"""Protect current seed slots, hidden engine data and linked map geometry."""
import unittest
from unittest.mock import patch

from shared.anno_island_gallery import render_inventory
from shared.anno_island_geometry import modern_points, set_projection
from shared.anno_island_inventory import legacy_inventory, modern_inventory
from shared.anno_island_details import attach_modern_identities
import struct


class IslandResourceTests(unittest.TestCase):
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


if __name__ == '__main__':
    unittest.main()
