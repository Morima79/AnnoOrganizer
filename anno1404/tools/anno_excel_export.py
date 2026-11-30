'Export Excel workbooks with XlsxWriter.'
import xlsxwriter
from shared.anno_save_summary import write_statistics_sheet


def write_workbook(target, data):
    with xlsxwriter.Workbook(target, {'strings_to_formulas': False, 'strings_to_urls': False}) as book:
        current = {entry['campaign']: entry for row in data['rows'] for entry in row.get('statistics', [])}
        write_statistics_sheet(book, list(current.values()))
        sheet = book.add_worksheet('Kartenseeds')
        sheet.hide_gridlines(2)
        sheet.freeze_panes(5, 0)
        common = {'font_name': 'Arial', 'font_size': 10, 'font_color': '#25414b', 'valign': 'vcenter'}
        body = book.add_format({**common, 'text_wrap': True})
        title = book.add_format({**common, 'font_size': 16, 'bold': True})
        header = book.add_format({**common, 'bold': True, 'font_color': '#ffffff',
                                  'bg_color': '#25414b', 'text_wrap': True})
        link = book.add_format({**common, 'underline': 1, 'font_color': '#115c8c'})
        date = book.add_format({**common, 'num_format': 'dd.mm.yyyy hh:mm:ss'})
        hours = book.add_format({**common, 'num_format': '[h]:mm:ss'})
        delta = book.add_format({**common, 'num_format': '"+"[h]:mm:ss'})
        count_format = book.add_format({**common, 'num_format': '#,##0'})
        seed_format = book.add_format({**common, 'num_format': '0'})
        sheet.write('A1', 'Anno 1404 · Venedig · History Edition', title)
        sheet.set_row(0, 26)
        sheet.write('A2', data['note'])
        sheet.write('A3', 'Zuletzt aktualisiert am ' + data['updated'] + ' · Gespeicherte Gesamtspielzeit ' + data['total'])
        sheet.write('A4', 'Datumsangaben stammen aus den Dateizeitstempeln. Karteneinstellungen zeigen die gespeicherten Werte.')
        selected = [*range(8), *range(17, len(data['headers']))]
        headers = [data['headers'][i] for i in selected] + ['Partien insgesamt', 'Gespeicherte Gesamtspielzeit']
        headers[5] = 'Save-Dateien insgesamt'
        sheet.set_row(4, 34)
        for i, _ in enumerate(headers):
            sheet.set_column_pixels(i, i, data['widths'][i] if i < len(data['widths']) else 130)
        sheet.add_table(4, 0, len(data['rows'])+4, len(headers)-1, {
            'name': 'Kartenvarianten', 'style': 'Table Style Light 9',
            'columns': [{'header': v, 'header_format': header} for v in headers],
        })
        for i, row in enumerate(data['rows'], 5):
            sheet.set_row(i, 32)
            totals = row['totals']
            values = [row['values'][column] for column in selected] + [totals['campaigns'],
                      totals['play_ms']/86400000 if totals['play_ms'] is not None else None]
            for column, value in enumerate(values):
                fmt = hours if column == len(headers)-1 else seed_format if column == 0 else count_format if isinstance(value, (int, float)) else body
                sheet.write(i, column, value, fmt)
            sheet.write_url(i, 4, 'external:' + row['image'].replace('/', '\\'), link, row['values'][4])
        ranking = book.add_worksheet('Spielzeit pro Profil')
        ranking.hide_gridlines(2)
        ranking.write('A1', 'Spielzeit pro Profil', title)
        ranking.set_row(0, 26)
        ranking.write('A2', 'Pro erkannter Partie zählt der längste gespeicherte Stand.')
        ranking.write_row('A4', ['Rang', 'Profil', 'Partien', 'Spielzeit'], header)
        for i, size in enumerate((75, 220, 80, 150)):
            ranking.set_column_pixels(i, i, size)
        for i, (name, count, milliseconds) in enumerate(data['ranking'], 4):
            ranking.write_row(i, 0, [i-3, name, count], body)
            ranking.write_number(i, 0, i-3, count_format)
            ranking.write_number(i, 2, count, count_format)
            ranking.write_number(i, 3, milliseconds/86400000, hours)
