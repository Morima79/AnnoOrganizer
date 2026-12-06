"""Selective legacy traversal must preserve leaves, markers and stopping rules."""
import sys
import struct
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).parent))
from test_save_editor import filedb_rows
from shared.anno_file_formats import fields, inflate, legacy_fields


class LegacyPrefixTests(unittest.TestCase):
    def test_retained_names_match_filtered_leaves_and_preserve_containers(self):
        rows = [(('Root', 'Selected', 'Selected', 'Value'), b'first'),
                (('Root', 'Other', 'Value'), b'omit'),
                (('Root', 'Other', 'Selected'), b'leaf'),
                (('Root', 'Other', 'Last'), b'omit too')]
        for version in (1, 2):
            data = bytes(inflate(filedb_rows(rows, version=version)))
            for prefix in (None, (), ('Root',), ('Root', 'Other'), ('Missing',)):
                for containers in (False, True):
                    full = [(path, bytes(raw)) for path, raw in
                            fields(data, prefix=prefix, containers=containers)]
                    for keep in (set(), {'Selected'}, {'Root'}, {'Missing'}):
                        with self.subTest(version=version, prefix=prefix, containers=containers, keep=keep):
                            expected = [(path, raw) for path, raw in full
                                        if (containers and not raw) or any(name in keep for name in path)]
                            actual = [(path, bytes(raw)) for path, raw in
                                      fields(data, keep=keep, prefix=prefix, containers=containers)]
                            self.assertEqual(actual, expected)

    def test_missing_prefix_does_not_hide_a_truncated_field(self):
        data = bytearray(inflate(filedb_rows([(('Root', 'Value'), b'payload')], version=1)))
        data[data.index(b'payload')-1] = 100
        for prefix in (None, ('Missing',), ('Root',)):
            for keep in (None, set(), {'Missing'}):
                with self.subTest(prefix=prefix, keep=keep):
                    with self.assertRaisesRegex(ValueError, 'Unvollständiges FileDB-V1-Feld'):
                        list(fields(bytes(data), prefix=prefix, keep=keep))

    def test_unknown_numeric_container_names_remain_selectable(self):
        data = bytearray(inflate(filedb_rows([(('Root', 'Value'), b'payload')], version=1)))
        struct.pack_into('<H', data, 0, 1234)
        self.assertEqual([(p, bytes(v)) for p, v in fields(bytes(data), prefix=('1234',))],
                         [(('1234', 'Value'), b'payload')])
        self.assertEqual([(p, bytes(v)) for p, v in
                          fields(bytes(data), prefix=('1234',), keep={'1234'})],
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
