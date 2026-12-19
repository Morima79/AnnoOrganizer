"""Check published demo cell formats and self-contained offline workbook packages."""
import importlib.util
import os
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET
from zipfile import ZipFile
import xlsxwriter

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('publish_demo_workbooks', ROOT/'scripts/publish_demo_workbooks.py')
publisher = importlib.util.module_from_spec(spec)
spec.loader.exec_module(publisher)
NS = {'s': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}


def cell_format(package, sheet, address):
    styles = ET.fromstring(package.read('xl/styles.xml'))
    custom = {int(n.get('numFmtId')): n.get('formatCode') for n in styles.findall('s:numFmts/s:numFmt', NS)}
    cell = ET.fromstring(package.read(f'xl/worksheets/sheet{sheet}.xml')).find(f'.//s:c[@r="{address}"]', NS)
    style = styles.find('s:cellXfs', NS)[int(cell.get('s', 0))]
    code = int(style.get('numFmtId'))
    return custom.get(code, {0: 'General', 1: '0', 3: '#,##0', 46: '[h]:mm:ss'}.get(code, str(code)))


class ExcelExportTests(unittest.TestCase):
    def test_download_archives_are_reproducible_when_source_timestamps_change(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            reports, first, second = (root / name for name in ('reports', 'first', 'second'))
            first.mkdir()
            second.mkdir()
            sources = []
            for game in publisher.GAMES:
                report = reports / game / 'reports'
                image = report / 'map-images/demo.png'
                image.parent.mkdir(parents=True)
                image.write_bytes(b'demo image')
                workbook = report / f'{game}-map-seeds.xlsx'
                with ZipFile(workbook, 'w') as book:
                    book.writestr('xl/worksheets/_rels/sheet1.xml.rels',
                                  '<Relationships><Relationship TargetMode="External" '
                                  'Target="map-images/demo.png"/></Relationships>')
                sources.extend((image, workbook))

            publisher.stage_downloads(reports, first)
            for source in sources:
                os.utime(source, (946684800, 946684800))
            publisher.stage_downloads(reports, second)

            for game in publisher.GAMES:
                archive = f'{game}-map-demo.zip'
                self.assertEqual((first / archive).read_bytes(), (second / archive).read_bytes())
                with ZipFile(second / archive) as package:
                    self.assertEqual(package.namelist(), [f'{game}-map-demo.xlsx', 'map-images/demo.png'])
                    for entry in package.infolist():
                        self.assertEqual(entry.date_time, (1980, 1, 1, 0, 0, 0))
                        self.assertEqual(entry.external_attr >> 16, 0o100644)

    def test_download_publisher_rolls_back_and_recovers_interrupted_updates(self):
        from shared import anno_output_transaction as transaction

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            reports, output = root / 'reports', root / 'downloads'
            output.mkdir()
            for game in publisher.GAMES:
                stem = ROOT / 'site/downloads' / f'{game}-map-demo'
                report = reports / game / 'reports'
                report.mkdir(parents=True)
                workbook = report / f'{game}-map-seeds.xlsx'
                shutil.copyfile(stem.with_suffix('.xlsx'), workbook)
                with ZipFile(workbook, 'a') as book:
                    book.writestr('docProps/demo-change.xml', '<changed/>')
                archive = stem.with_suffix('.zip')
                with ZipFile(archive) as package:
                    for image in publisher.workbook_images(workbook):
                        path = report / image
                        path.parent.mkdir(exist_ok=True)
                        path.write_bytes(package.read(image))
                for source in (stem.with_suffix('.xlsx'), archive):
                    shutil.copyfile(source, output / source.name)
            originals = {name: (output / name).read_bytes() for name in publisher.DOWNLOAD_NAMES}
            failing = output / 'anno1404-map-demo.zip'
            replace = transaction.replace_file

            def fail_once(source, target):
                if target == failing and source.name == failing.name:
                    raise PermissionError('locked offline ZIP')
                replace(source, target)

            with patch.object(publisher, 'user_cache_directory', return_value=root / 'cache/anno117'):
                recovery = publisher.download_recovery_directory(output)
                with patch.object(transaction, 'replace_file', side_effect=fail_once), \
                        self.assertRaisesRegex(PermissionError, 'locked offline ZIP'):
                    publisher.publish(reports, output)
                self.assertEqual({name: (output / name).read_bytes() for name in originals}, originals)
                self.assertFalse(recovery.exists())

                publisher.backup_downloads(output, recovery)
                (output / 'anno117-map-demo.xlsx').write_bytes(b'interrupted update')
                with self.assertRaises(FileNotFoundError):
                    publisher.publish(root / 'missing-inputs', output)
                self.assertEqual({name: (output / name).read_bytes() for name in originals}, originals)
                self.assertFalse(recovery.exists())

                publisher.publish(reports, output)
                for game in publisher.GAMES:
                    workbook = output / f'{game}-map-demo.xlsx'
                    self.assertNotEqual(workbook.read_bytes(), originals[workbook.name])
                    publisher.validate_download(workbook, workbook.with_suffix('.zip'))
                self.assertFalse(recovery.exists())

    def test_integer_display_preserves_the_saved_fractional_value(self):
        spec = importlib.util.spec_from_file_location('excel_summary', ROOT/'shared/anno_save_summary.py')
        summary = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(summary)
        with tempfile.TemporaryDirectory() as folder:
            workbook = Path(folder)/'fraction.xlsx'
            with xlsxwriter.Workbook(workbook) as book:
                summary.write_statistics_sheet(book, [{'profile': 'Demo', 'date': '24.11.2026 20:00:00',
                    'seed': 123456, 'source': 'Demo save', 'values': {'money': 12345.75}}])
            with ZipFile(workbook) as package:
                self.assertEqual(cell_format(package, 1, 'E2'), '#,##0')
                cell = ET.fromstring(package.read('xl/worksheets/sheet1.xml')).find('.//s:c[@r="E2"]/s:v', NS)
                self.assertEqual(float(cell.text), 12345.75)

    def test_demo_numeric_cells_use_integers_and_ungrouped_seeds(self):
        for game in publisher.GAMES:
            with self.subTest(game=game), ZipFile(ROOT/f'site/downloads/{game}-map-demo.xlsx') as package:
                self.assertEqual(cell_format(package, 1, 'C2'), '0')
                for cell in ('D2', 'G2', 'H2', 'I2', 'J2', 'L2'):
                    node = ET.fromstring(package.read('xl/worksheets/sheet1.xml')).find(f'.//s:c[@r="{cell}"]', NS)
                    if node.get('t') != 's':
                        self.assertEqual(cell_format(package, 1, cell), '#,##0', cell)
                row = 6 if game == 'anno1404' else 7
                self.assertEqual(cell_format(package, 2, f'A{row}'), '0')
                rank_row = 5 if game == 'anno1404' else 6
                self.assertEqual(cell_format(package, 3, f'C{rank_row}'), '#,##0')
                self.assertEqual(cell_format(package, 3, f'D{rank_row}'), '[h]:mm:ss')
                self.assertNotIn(b'#,##0.##', package.read('xl/styles.xml'))

    def test_offline_packages_contain_only_the_workbook_and_referenced_demo_images(self):
        for game in publisher.GAMES:
            workbook = ROOT/f'site/downloads/{game}-map-demo.xlsx'
            images = publisher.workbook_images(workbook)
            with self.subTest(game=game), ZipFile(workbook.with_suffix('.zip')) as package:
                self.assertIsNone(package.testzip())
                self.assertEqual(sorted(package.namelist()), sorted([workbook.name, *images]))
                self.assertEqual(package.read(workbook.name), workbook.read_bytes())
                self.assertTrue(all(package.read(image).startswith(b'\x89PNG\r\n\x1a\n') for image in images))

    def test_publisher_rejects_external_links_and_traversal(self):
        for target in ('../private.png', 'map-images/../../private.png',
                       'https://example.com/private.png', 'C:/private.png',
                       'map-images/%2e%2e/private.png'):
            with self.subTest(target=target), tempfile.TemporaryDirectory() as folder:
                workbook = Path(folder)/'test.xlsx'
                with ZipFile(workbook, 'w') as package:
                    package.writestr('xl/worksheets/_rels/sheet1.xml.rels',
                                     f'<Relationships><Relationship TargetMode="External" Target="{target}"/></Relationships>')
                with self.assertRaises(ValueError):
                    publisher.workbook_images(workbook)


if __name__ == '__main__':
    unittest.main()
