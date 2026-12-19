"""Check shared map workbook layout, game columns and offline image links."""
from datetime import datetime
import hashlib
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch
import warnings
import xml.etree.ElementTree as ET
from zipfile import ZipFile

from shared.anno_excel_export import write_workbook

NS = {'s': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
REGIONS = {
    'anno117': ('Latium', 'Albion', 'Aegyptus', 'Weitere Provinz 1', 'Weitere Provinz 2'),
    'anno1800': ('Alte Welt', 'Neue Welt', 'Kap Trelawney', 'Arktis', 'Enbesa'),
}


def example_rows(stage, regions):
    images = stage / 'map-images'
    images.mkdir()
    links = []
    for index, label in enumerate((*regions, 'Szenario · Extra A', 'Szenario · Extra B')):
        relative = f'map-images/region-{index}.png'
        (stage / relative).write_bytes(b'Example image')
        links.append(dict(label=label, path=relative))
    return [dict(identity=(123456, 'Variant', '=1+1'), links=links,
                 settings=[2, '=Profile', 'Normal', 'Save', 1, 1.5])]


def cell(package, sheet, address):
    node = ET.fromstring(package.read(f'xl/worksheets/sheet{sheet}.xml')).find(
        f'.//s:c[@r="{address}"]', NS)
    value = node.find('s:v', NS).text
    if node.get('t') == 's':
        strings = ET.fromstring(package.read('xl/sharedStrings.xml'))
        value = ''.join(strings[int(value)].itertext())
    return node, value


class SharedExcelTests(unittest.TestCase):
    def test_workbook_reuses_registered_images_and_publication_verifies_excel_only_links(self):
        from shared import anno_output_transaction as transaction
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            stage, output = root / 'stage', root / 'output'
            stage.mkdir()
            output.mkdir()
            rows = example_rows(stage, REGIONS['anno1800'])
            shutil.move(stage / 'map-images', output / 'map-images')
            files = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                     for p in (output / 'map-images').iterdir()}
            manifest = stage / transaction.REUSED_MAP_IMAGES
            manifest.write_text(json.dumps(dict(version=1, files=files)), encoding='utf-8')
            target = output / 'result.xlsx'

            def write():
                return write_workbook('anno1800', rows, ['Difficulty'], ['Games', 'Playtime'],
                                      stage, target, output, datetime(2026, 1, 2), '', [])

            with patch.object(transaction, 'fingerprint', wraps=transaction.fingerprint) as fingerprint:
                references = write()
                fingerprint.assert_not_called()
            self.assertEqual(references, set(files))
            with ZipFile(stage / 'report.xlsx') as package:
                self.assertIsNone(package.testzip())
            missing = {name: digest for name, digest in files.items() if name != 'region-0.png'}
            manifest.write_text(json.dumps(dict(version=1, files=missing)), encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'Kartenbild fehlt'):
                write()

            (stage / 'map-images').mkdir()
            (output / 'map-images/region-0.png').replace(stage / 'map-images/region-0.png')
            references = write()
            (stage / 'map-gallery.html').write_text('<img src="map-images/region-2.png">', encoding='utf-8')
            (output / 'map-gallery.html').write_text('old report', encoding='utf-8')
            target.write_bytes(b'old workbook')
            for name in transaction.REPORT_CACHE_FILES['anno1800']:
                (stage / name).write_text('{}', encoding='utf-8')

            def publish():
                with patch.object(transaction, 'output_cache_directory', return_value=root / 'cache'):
                    transaction.publish_map_report('anno1800', stage, output, target,
                                                   workbook_source='report.xlsx', workbook_references=references)

            reused = output / 'map-images/region-1.png'
            original = reused.read_bytes()
            reused.write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError, 'Kartenbild wurde verändert oder fehlt'):
                publish()
            self.assertEqual(target.read_bytes(), b'old workbook')
            self.assertEqual((output / 'map-gallery.html').read_text(encoding='utf-8'), 'old report')
            reused.write_bytes(original)
            manifest.unlink()
            with self.assertRaisesRegex(ValueError, 'Kartenbild für den Excel-Bericht fehlt'):
                publish()
            manifest.write_text(json.dumps(dict(version=1, files=missing)), encoding='utf-8')
            publish()
            self.assertEqual({path.name for path in (output / 'map-images').iterdir()}, set(files))
            with ZipFile(target) as package:
                self.assertIsNone(package.testzip())

    def test_games_share_layout_without_mixing_titles_regions_links_or_formats(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            for index, game in enumerate(('anno117', 'anno1800', 'anno117')):
                with self.subTest(game=game, run=index):
                    stage = root / str(index)
                    stage.mkdir()
                    rows = example_rows(stage, REGIONS[game])
                    write_workbook(game, rows, ['Schwierigkeit'], ['Partien', 'Spielzeit'],
                                   stage, root / 'reports/result.xlsx', root / 'published',
                                   datetime(2026, 1, 2, 3, 4), '25:01:01', [('=Profile', 2, 90061000)])
                    with ZipFile(stage / 'report.xlsx') as package:
                        names = [item.get('name') for item in ET.fromstring(
                            package.read('xl/workbook.xml')).find('s:sheets', NS)]
                        self.assertEqual(names, ['Aktuelle Spielstände', 'Kartenseeds', 'Spielzeit pro Profil'])
                        self.assertEqual(cell(package, 2, 'A2')[1], f'Anno {game[4:]} · Kartenseeds')
                        headers = [cell(package, 2, f'{column}6')[1] for column in 'DEFGH']
                        self.assertEqual(headers, list(REGIONS[game]))
                        self.assertEqual(cell(package, 2, 'I7')[1], 'Extra A')
                        self.assertEqual(cell(package, 2, 'P7')[1], 'Extra B')
                        for address in ('C7', 'K7'):
                            node, value = cell(package, 2, address)
                            self.assertTrue(value.startswith('='))
                            self.assertIsNone(node.find('s:f', NS))
                        styles = ET.fromstring(package.read('xl/styles.xml'))
                        custom = {int(item.get('numFmtId')): item.get('formatCode')
                                  for item in styles.findall('s:numFmts/s:numFmt', NS)}
                        for address, code in (('A7', '0'), ('J7', '#,##0'), ('O7', '[h]:mm:ss')):
                            node, value = cell(package, 2, address)
                            fmt = styles.find('s:cellXfs', NS)[int(node.get('s', 0))]
                            number = int(fmt.get('numFmtId'))
                            self.assertEqual(custom.get(number, {1: '0', 3: '#,##0', 46: '[h]:mm:ss'}.get(number)), code)
                        self.assertEqual(float(cell(package, 2, 'O7')[1]), 1.5)
                        self.assertAlmostEqual(float(cell(package, 3, 'D6')[1]), 90061 / 86400)
                        links = [link for link in ET.fromstring(
                            package.read('xl/worksheets/_rels/sheet2.xml.rels'))
                            if link.get('Type', '').endswith('/hyperlink')]
                        self.assertEqual(len(links), 7)
                        for link in links:
                            self.assertEqual(link.get('TargetMode'), 'External')
                            self.assertIn('published/map-images/region-', link.get('Target').replace('\\', '/'))

    def test_empty_maps_and_profiles_keep_headers_without_placeholder_records(self):
        for game in REGIONS:
            for maps, profiles in ((False, False), (True, False), (False, True)):
                with self.subTest(game=game, maps=maps, profiles=profiles), tempfile.TemporaryDirectory() as directory:
                    stage = Path(directory).resolve()
                    rows = example_rows(stage, REGIONS[game]) if maps else []
                    ranking = [('Profile', 1, 1000)] if profiles else []
                    with warnings.catch_warnings():
                        warnings.simplefilter('error')
                        write_workbook(game, rows, ['Difficulty'], ['Games', 'Playtime'],
                                       stage, stage / 'result.xlsx', stage, datetime(2026, 1, 2), '', ranking)
                    with ZipFile(stage / 'report.xlsx') as package:
                        self.assertIsNone(package.testzip())
                        self.assertEqual(cell(package, 2, 'A6')[1], 'Seed')
                        self.assertEqual(cell(package, 3, 'A5')[1], 'Rang')
                        for sheet, empty, row in ((2, not maps, 7), (3, not profiles, 6)):
                            document = ET.fromstring(package.read(f'xl/worksheets/sheet{sheet}.xml'))
                            if empty:
                                self.assertIsNone(document.find(f'.//s:row[@r="{row}"]', NS))
                                self.assertIsNone(document.find('s:tableParts', NS))
                            else:
                                self.assertIsNotNone(document.find('s:tableParts', NS))

    def test_missing_map_images_fail_for_both_games(self):
        for game in REGIONS:
            with self.subTest(game=game), tempfile.TemporaryDirectory() as directory:
                stage = Path(directory).resolve()
                rows = example_rows(stage, REGIONS[game])
                (stage / rows[0]['links'][0]['path']).unlink()
                with self.assertRaisesRegex(ValueError, 'Kartenbild fehlt'):
                    write_workbook(game, rows, ['Schwierigkeit'], ['Partien', 'Spielzeit'],
                                   stage, stage / 'result.xlsx', stage, datetime(2026, 1, 2), '', [])
