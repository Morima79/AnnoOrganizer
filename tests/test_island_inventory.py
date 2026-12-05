"""Protect conservative classification, scoped resource joins and open cases."""
import json
from pathlib import Path
import struct
import unittest
from unittest.mock import patch

from shared.anno_file_formats import fields, inflate
from shared.anno_island_inventory import modern_inventory, legacy_inventory, rules
from shared.anno_map_catalog import render_island_inventory
from test_save_editor import filedb_rows


P = ('GameSessionManager','MapTemplate','TemplateElement','Element')


def modern_rows(filename, additions=()):
    return [(P,b''),(P+('MapFilePath',),filename.encode('utf-16le')),
            (P+('Position',),struct.pack('<2i',8,12)), *[(P+p,b) for p,b in additions]]


class IslandInventoryTests(unittest.TestCase):
    def test_chapter_seven_demo_retains_player_islands_natives_and_fur_sites(self):
        from anno1404.tools.analyze_saves import read_archive, unpack, binary_fields
        save=Path(__file__).resolve().parents[1]/'anno1404/demo/saves'
        save=next(save.rglob('demo-01.sww'))
        result=legacy_inventory(unpack(read_archive(save)['save.sww']),binary_fields)
        self.assertEqual(result['counts'],dict(buildable=6,nonbuildable=2,open=0))
        self.assertEqual(result['free'],4)
        rows={row['area']:row for row in result['islands']}
        self.assertEqual(rows['1']['settlements'][0]['name'],'Hoffenberg')
        self.assertEqual(rows['4']['settlements'][0]['name'],'Diyah')
        self.assertEqual(rows['2']['state'],'nonbuildable')
        self.assertEqual(rows['7']['state'],'nonbuildable')
        self.assertIn(dict(key='islands.resource.FurAnimals'),rows['9']['resources'])
        self.assertIn(dict(key='islands.resource.Iron'),rows['1']['resources'])
        self.assertIn(dict(key='islands.fertility.Indigo'),rows['4']['resources'])
        self.assertEqual(rows['6']['resources'],[])
        page=render_island_inventory(result)
        self.assertEqual(page.count('data-island-entry='),6)
        self.assertIn('islands.noResources',page)

    def inventory(self, filename, additions=(), game='anno117', catalog=None):
        context = patch('shared.anno_island_inventory.fields',return_value=iter(modern_rows(filename,additions)))
        with context:
            if catalog is None:
                return modern_inventory(game,b'')
            with patch('shared.anno_island_inventory.rules',return_value={game:catalog}):
                return modern_inventory(game,b'')

    def test_container_reading_retains_leaf_results_in_both_formats(self):
        for version in (1,2):
            rows=[(('Root','Type','ignored'),b'')]
            raw=inflate(filedb_rows(rows,version))
            self.assertEqual([(p,bytes(v)) for p,v in fields(raw)],rows)
            markers=list(fields(raw,prefix=('Root',),containers=True))
            self.assertIn((('Root','Type'),b''),[(p,bytes(v)) for p,v in markers])

    def test_only_present_type_wrapper_uses_normal_default(self):
        model=dict(areas=[dict(index=1,state='open',ordinary_geometry=True)])
        catalog=dict(models={'custom.a7m':model},resources={})
        self.assertEqual(self.inventory('custom.a7m',catalog=catalog)['counts']['open'],1)
        empty_type=[(('RandomIslandConfig','value','Type'),b'')]
        self.assertEqual(self.inventory('custom.a7m',empty_type,catalog=catalog)['counts']['buildable'],1)

    def test_explicit_area_role_overrides_normal_model_and_project_stays_excluded(self):
        name=next(p for p in rules()['anno117']['models'] if 'sectorproject_01.a7m' in p)
        additions=[(('RandomIslandConfig','value','Type'),b''),
                   (('RandomIslandConfig','value','TypePerConstructionArea','[]'),struct.pack('<H',1)),
                   (('RandomIslandConfig','value','TypePerConstructionArea','[]','value','id'),struct.pack('<H',0))]
        self.assertEqual(self.inventory(name,additions)['counts']['nonbuildable'],1)

    def test_aegyptus_background_and_fragments_do_not_become_islands(self):
        name=next(p for p in rules()['anno117']['models'] if Path(p).stem=='egypt_island_quadrant_01_x1_y1')
        self.assertEqual(self.inventory(name)['islands'],[])
        name=next(p for p in rules()['anno117']['models'] if p.endswith('/egypt_dlc_03_valley_large_06_layer01.a7m'))
        result=self.inventory(name)
        self.assertEqual(len(result['islands']),1)
        self.assertEqual(result['islands'][0]['area'],3)

    def test_117_mountain_resources_are_island_wide_and_deduplicated(self):
        model=dict(areas=[dict(index=1,state='buildable',ordinary_geometry=True)],mountain=True)
        catalog=dict(models={'custom.a7m':model},resources={'4049':dict(name='Eisenvorkommen')})
        additions=[(('FertilityGuids',),struct.pack('<3I',4049,4049,999999))]
        row=self.inventory('custom.a7m',additions,catalog=catalog)['islands'][0]
        self.assertEqual([r.get('name') for r in row['resources']],[None,'Eisenvorkommen','GUID 999999'])
        self.assertTrue(row['resources_open'])

    def test_1800_mapping_guids_use_saved_assignments_without_counting_zero(self):
        model=dict(areas=[dict(index=1,state='buildable',ordinary_geometry=True)])
        catalog=dict(models={'custom.a7m':model},resources={'10':dict(name='Copper')})
        additions=[(('MineSlotMapping','[]'),struct.pack('<Q',0x80341fc000000005)),
                   (('MineSlotMapping','[]'),struct.pack('<I',10)),
                   (('MineSlotMapping','[]'),struct.pack('<Q',2)),
                   (('MineSlotMapping','[]'),struct.pack('<I',0))]
        row=self.inventory('custom.a7m',additions,'anno1800',catalog)['islands'][0]
        self.assertEqual(row['resources'],[dict(name='Copper', guid='10', kind='resource')])

    def test_taborime_keeps_player_and_npc_areas_separate(self):
        name=next(p for p in rules()['anno1800']['models'] if p.endswith('/colony02_3rdparty10_01.a7m'))
        result=self.inventory(name,game='anno1800')
        self.assertEqual(result['counts'],dict(buildable=1,nonbuildable=1,open=0))

    def test_continental_island_excludes_caecilia_even_with_saved_normal_role(self):
        name=next(p for p in rules()['anno117']['models'] if p.endswith('/roman_dlc01_island_continental_01.a7m'))
        additions=[]
        for index in (1,2):
            additions += [(('RandomIslandConfig','value','TypePerConstructionArea','[]'),struct.pack('<H',index)),
                          (('RandomIslandConfig','value','TypePerConstructionArea','[]','value','id'),struct.pack('<H',0))]
        result=self.inventory(name,additions)
        self.assertEqual([(r['area'],r['state']) for r in result['islands']],[(1,'buildable'),(2,'nonbuildable')])
        self.assertEqual(result['counts'],dict(buildable=1,nonbuildable=1,open=0))
        self.assertEqual(render_island_inventory(result,'anno117').count('data-island-entry='),1)

    def test_normal_model_does_not_grant_unassigned_shared_areas(self):
        model=dict(areas=[dict(index=i,state='open',ordinary_geometry=True) for i in (1,2)])
        catalog=dict(models={'custom.a7m':model},resources={})
        additions=[(('RandomIslandConfig','value','Type'),b'')]
        result=self.inventory('custom.a7m',additions,catalog=catalog)
        self.assertEqual(result['counts']['open'],2)

    def test_unknown_explicit_role_remains_open_even_for_known_regular_model(self):
        model=dict(areas=[dict(index=1,state='buildable',ordinary_geometry=True)])
        additions=[(('RandomIslandConfig','value','Type','id'),struct.pack('<H',99))]
        result=self.inventory('custom.a7m',additions,catalog=dict(models={'custom.a7m':model},resources={}))
        self.assertEqual(result['counts']['open'],1)

    def test_117_saved_volcanic_role_retains_resources_and_player_buildability(self):
        models=rules()['anno117']['models']
        volcanic=[name for name,model in models.items() if model.get('roles') == ['VolcanicIsland']]
        self.assertEqual(len(volcanic),5)
        for name in volcanic:
            with self.subTest(model=name):
                additions=[(('RandomIslandConfig','value','Type','id'),struct.pack('<H',7)),
                           (('FertilitiesPerAreaIndex','[]'),struct.pack('<H',1)),
                           (('FertilitiesPerAreaIndex','[]'),struct.pack('<2I',2202,4049))]
                result=self.inventory(name,additions)
                self.assertEqual(result['counts']['buildable'],1)
                page=render_island_inventory(result,'anno117')
                self.assertIn('data-island-entry="1"',page)
                self.assertIn('data-resource="4049"',page)

    def test_legacy_f073_variants_and_seed_item_scope(self):
        def read(_):
            ip=['WorldConfig','Islands','v','IslandConfig']
            for filename in ('addondata/levels/islands/scenarios/scenario_21_witches.isd',
                             'data/levels/islands/campaign/mission_07_scribble_358.isd'):
                yield ip[:-1],'IslandConfig',b'',False
                for name,value in [('Filename',filename),('IslandID','1'),('Type','0'),('Name','<Witch>')]:
                    yield ip,name,value.encode(),True
                yield ip+['m_FertilityV2'],'i',b'',False
                yield ip+['m_FertilityV2','i'],'m_Fertility',b'6',True
                yield ip+['m_FertilityV2','i'],'m_NativeFertility',b'18',True
        result=legacy_inventory(b'',read)
        self.assertEqual([r['state'] for r in result['islands']],['open','buildable'])
        self.assertEqual(result['islands'][0]['resources'],[dict(key='islands.fertility.Hemp', seeded=True)])
        page=render_island_inventory(result)
        self.assertNotIn('&lt;Witch&gt;',page)
        self.assertNotIn('island-open',page)
        self.assertIn('islands.fertility.Hemp',page)
        self.assertIn('is-seeded',page)
        self.assertNotIn('islands.fertility.Wildcard',page)

    def test_catalog_has_no_private_paths_or_research_dependencies(self):
        path=Path(__file__).resolve().parents[1]/'templates/island_rules.json'
        raw=path.read_text(encoding='utf-8')
        self.assertNotIn('OneDrive',raw)
        self.assertNotIn('Savegames',raw)
        self.assertNotIn('local-data',raw)
        self.assertEqual(set(json.loads(raw)['games']),{'anno117','anno1800','anno1404'})


if __name__=='__main__':
    unittest.main()
