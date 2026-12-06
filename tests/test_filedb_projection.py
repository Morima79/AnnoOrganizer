"""Selective legacy traversal must preserve leaves, markers and stopping rules."""
import sys
import struct
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).parent))
from test_save_editor import filedb_rows
from shared.anno_file_formats import fields, inflate, legacy_fields


class LegacyPrefixTests(unittest.TestCase):
    def test_missing_prefix_does_not_hide_a_truncated_field(self):
        data = bytearray(inflate(filedb_rows([(('Root', 'Value'), b'payload')], version=1)))
        data[data.index(b'payload')-1] = 100
        for prefix in (None, ('Missing',), ('Root',)):
            with self.subTest(prefix=prefix):
                with self.assertRaisesRegex(ValueError, 'Unvollständiges FileDB-V1-Feld'):
                    list(fields(bytes(data), prefix=prefix))

    def test_unknown_numeric_container_names_remain_selectable(self):
        data = bytearray(inflate(filedb_rows([(('Root', 'Value'), b'payload')], version=1)))
        struct.pack_into('<H', data, 0, 1234)
        self.assertEqual([(p, bytes(v)) for p, v in fields(bytes(data), prefix=('1234',))],
                         [(('1234', 'Value'), b'payload')])

    def test_prefix_matches_the_original_filtered_stream(self):
        rows = [(('Before', 'Value'), b'first'),
                (('Root', 'AreaInfo', '[]'), b'\x01\0'),
                (('Root', 'AreaInfo', 'Name'), b'port'),
                (('Root', 'Objects', 'Position'), b'\0'*12),
                (('After', 'Value'), b'last'),
                (('Root', 'AreaInfo', 'Name'), b'not in first subtree')]
        data = bytes(inflate(filedb_rows(rows, version=1)))
        for containers in (False, True):
            for prefix in (None, (), ('Root',), ('Root', 'AreaInfo'),
                           ('Root', 'AreaInfo', 'Name'), ('Missing',), ('After',)):
                with self.subTest(prefix=prefix, containers=containers):
                    expected = []
                    found = False
                    for path, raw in legacy_fields(data, containers=containers):
                        if prefix is None or path[:len(prefix)] == prefix:
                            found = True
                            expected.append((path, bytes(raw)))
                        elif prefix is not None and found:
                            break
                    actual = [(p, bytes(v)) for p, v in fields(data, prefix=prefix, containers=containers)]
                    self.assertEqual(actual, expected)


if __name__ == '__main__':
    unittest.main()
