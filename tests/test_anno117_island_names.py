"""Protect the native area-to-user-text join independently of text table order."""
import struct
import unittest
from unittest.mock import patch

from shared.anno_island_details import (
    anno117_island_name_key, modern_area_names, user_generated_texts,
)


class Anno117IslandNameTests(unittest.TestCase):
    def test_native_key_vectors_from_three_distinct_regions(self):
        for area, key in ((8452, 0xbc31f101f3eb9206),
                          (8451, 0xb06f3101f7ba69d4),
                          (18241, 0xe42a338182b83cda)):
            with self.subTest(area=area):
                self.assertEqual(anno117_island_name_key(area), key)
        with self.assertRaises(ValueError):
            anno117_island_name_key(0x10000)

    def test_display_text_is_used_without_exposing_raw_or_invalid_input(self):
        p=('MetaGameManager','MetaUserGeneratedTextManager','UserGeneratedTexts','[]')
        rows=[(p,struct.pack('<Q',11)),(p+('RawText',),'Unfiltered input'.encode('utf-16le')),
              (p+('DisplayText',),'Current name & <port> 🌊\0'.encode('utf-16le')),
              (p,struct.pack('<Q',22)),(p+('RawText',),'Pending input'.encode('utf-16le')),
              (p,struct.pack('<Q',33)),(p+('DisplayText',),b'\x00'),
              (p,struct.pack('<Q',44)),(p+('DisplayText',),b'')]
        with patch('shared.anno_island_details.fields',return_value=iter(rows)):
            self.assertEqual(user_generated_texts(b''),{11:'Current name & <port> 🌊',44:''})

    def test_area_join_uses_keys_and_preserves_default_names_for_unmatched_texts(self):
        p=('GameSessionManager','AreaInfo','[]')
        rows=[]
        for area in (18241,8451,8452,9000):
            rows += [(p,struct.pack('<H',area)),(p,b''),
                     (p+('CityNameGuid',),struct.pack('<Q',area+100)),
                     (p+('OwnerProfile',),struct.pack('<I',41))]
        texts={0xbc31f101f3eb9206:'Renamed Latium',77:'Unrelated ship',
               0xe42a338182b83cda:'Renamed Aegyptus',0xb06f3101f7ba69d4:'Renamed Albion'}
        names={str(area+100):'Default '+str(area) for area in (18241,8451,8452,9000)}
        with patch('shared.anno_island_details.fields',return_value=iter(rows)):
            result=modern_area_names(b'',names,{'41':'Player'},custom_texts=texts)
        self.assertEqual([result[area]['name'] for area in (8452,8451,18241,9000)],
                         ['Renamed Latium','Renamed Albion','Renamed Aegyptus','Default 9000'])
        self.assertTrue(all(value['owner']=='Player' and value['occupied'] for value in result.values()))

    def test_empty_display_text_restores_original_name_and_other_games_do_not_hash(self):
        p=('GameSessionManager','AreaInfo','[]')
        rows=[(p,struct.pack('<H',8451)),(p+('CityNameGuid',),struct.pack('<Q',100))]
        for texts in (None,{anno117_island_name_key(8451):''}):
            with self.subTest(texts=texts),patch('shared.anno_island_details.fields',return_value=iter(rows)):
                self.assertEqual(modern_area_names(b'',{'100':'Original'},{},custom_texts=texts)[8451]['name'],
                                 'Original')


if __name__ == '__main__':
    unittest.main()
