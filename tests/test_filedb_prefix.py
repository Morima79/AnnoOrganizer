"""Protect targeted FileDB subtree reads used for terrain fingerprints."""
import unittest

from shared.anno_file_formats import fields, inflate
from test_save_editor import filedb_rows


class FileDBPrefixTests(unittest.TestCase):
    def test_prefix_reads_first_matching_subtree_in_both_versions(self):
        rows = [(('Before', 'Blob'), b'\0' * 64),
                (('Root', 'Wanted', 'Value'), b'first'),
                (('Root', 'Other', 'Value'), b'other'),
                (('Root', 'Wanted', 'Value'), b'second')]
        for version in (1, 2):
            raw = inflate(filedb_rows(rows, version))
            with self.subTest(version=version):
                actual = [(p, bytes(v)) for p, v in fields(raw, prefix=('Root', 'Wanted'))]
                self.assertEqual(actual, [(('Root', 'Wanted', 'Value'), b'first')])
                self.assertEqual([(p, bytes(v)) for p, v in fields(raw)], rows)
                self.assertEqual(list(fields(raw, prefix=('Missing',))), [])

    def test_array_tag_aliases_and_tag_attribute_name_collisions(self):
        for version in (1, 2):
            raw = inflate(filedb_rows([(('Root', '[]', 'Root'), b'value')], version))
            with self.subTest(version=version):
                self.assertEqual([(p, bytes(v)) for p, v in fields(raw, prefix=('Root', '[]'))],
                                 [(('Root', '[]', 'Root'), b'value')])


if __name__ == '__main__':
    unittest.main()
