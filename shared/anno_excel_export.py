'Export Excel workbooks with XlsxWriter.'
import os
from pathlib import Path

import xlsxwriter
from shared.anno_save_summary import write_statistics_sheet
from shared.anno_output_transaction import reused_map_image_digests

GAME_REGIONS = {
    'anno117': ('Latium', 'Albion', 'Aegyptus', 'Weitere Provinz 1', 'Weitere Provinz 2'),
    'anno1800': ('Alte Welt', 'Neue Welt', 'Kap Trelawney', 'Arktis', 'Enbesa'),
}
WIDTHS = (108, 78, 103, 101, 101, 113, 81, 81, 140, 91, 235, 99, 99, 99, 150,
          108, 157, 104, 315, 378, 350, 179, 179, 190, 190, 172, 190, 190, 350, 190)


def write_workbook(game, rows, settings, times, stage, target, output, updated_at, total_playtime, profiles):
    """Write the shared report and return its image references for publication."""
    if game not in GAME_REGIONS:
        raise ValueError('Unsupported workbook game: ' + str(game))
    region_names = GAME_REGIONS[game]
    reused_images = {os.path.normcase(name) for name in reused_map_image_digests(stage)}
    references = set()

    def regional_links(row):
        by_name = {link['label']: link for link in row['links']}
        other = [link for link in row['links'] if link['label'] not in region_names]
        return [by_name.get(name) for name in region_names], other

    extra_count = max(1, max((len(regional_links(row)[1]) for row in rows), default=0))
    headers = ['Seed', 'Variante', 'Spielmodus', *region_names, 'Szenario / weitere Region',
               'Save-Dateien insgesamt', 'Profile', *settings, 'Spielstand für die Kartenbilder', *times]
    extra_start = len(headers)
    time_start = 3 + len(region_names) + 1 + 2 + len(settings) + 1
    headers.extend(f'Weitere Region {i}' for i in range(2, extra_count + 1))

    with xlsxwriter.Workbook(stage/'report.xlsx', {
        'strings_to_formulas': False, 'strings_to_urls': False,
    }) as book:
        current = {entry['campaign']: entry for row in rows for entry in row.get('statistics', [])}
        write_statistics_sheet(book, list(current.values()))
        sheet = book.add_worksheet('Kartenseeds')
        sheet.hide_gridlines(2)
        sheet.set_tab_color('#19374B')
        sheet.freeze_panes(6, 2)
        common = {'font_name':'Arial', 'font_size':10, 'font_color':'#253C4B', 'valign':'vcenter'}
        body = book.add_format({**common, 'text_wrap':True})
        head = book.add_format({**common, 'font_color':'#FFFFFF', 'bg_color':'#19374B',
                                'bold':True, 'text_wrap':True, 'align':'center'})
        title = book.add_format({**common, 'font_color':'#19374B', 'bold':True, 'font_size':16})
        note = book.add_format({**common, 'italic':True})
        date = book.add_format({**common, 'num_format':'dd.mm.yyyy hh:mm:ss'})
        time = book.add_format({**common, 'num_format':'[h]:mm:ss'})
        delta_format = book.add_format({**common, 'num_format':'"+"[h]:mm:ss'})
        count = book.add_format({**common, 'num_format':'#,##0'})
        seed_format = book.add_format({**common, 'num_format':'0'})
        link_format = book.add_format({**common, 'font_color':'#125C93', 'underline':1, 'text_wrap':True})
        sheet.set_row(1, 24)
        sheet.set_row(5, 34)
        for i in range(len(headers)):
            sheet.set_column_pixels(i, i, WIDTHS[i] if i < len(WIDTHS) else 170)
        sheet.set_row(0, 11)
        sheet.set_row(2, 18)
        sheet.set_row(3, 18)
        sheet.set_row(4, 23)
        sheet.write('A2', f'Anno {game.removeprefix("anno")} · Kartenseeds', title)
        seed_count = len({row['identity'][0] for row in rows})
        save_count = f"{sum(row['settings'][0] for row in rows):,}".replace(',', '’')
        sheet.write('A3', f'{len(rows)} Kartenvarianten aus {save_count} Spielstanddateien · {seed_count} Seeds', body)
        sheet.write('A4', 'Blaue Einträge öffnen die PNGs im Ordner map-images.', note)
        sheet.write('A5', 'Zuletzt aktualisiert am: ' + updated_at.strftime('%d.%m.%Y %H:%M') +
                    ' (Schweizer Lokalzeit) · Gesamtspielzeit: ' + total_playtime, note)
        if rows:
            sheet.add_table(5, 0, 5 + len(rows), len(headers) - 1, {
                'name':'KartenseedVarianten', 'style':'Table Style Light 9',
                'columns':[{'header':label, 'header_format':head} for label in headers],
            })
        else:
            sheet.write_row(5, 0, headers, head)
        for row_index, row in enumerate(rows, 6):
            regions, other = regional_links(row)
            values = [*row['identity'], *([None] * (len(region_names) + 1)), *row['settings']]
            lines = 3
            for column, value in enumerate(values):
                if value is None:
                    continue
                fmt = count if column in (3 + len(region_names) + 1, time_start) else time if column == time_start + 1 else body
                if column == 0:
                    fmt = seed_format
                elif fmt is body and isinstance(value, (int, float)):
                    fmt = count
                sheet.write(row_index, column, value, fmt)
                if isinstance(value, str):
                    chars = max(1, (WIDTHS[column] if column < len(WIDTHS) else 170) // 7)
                    lines = max(lines, sum(max(1, (len(line) + chars - 1) // chars)
                                           for line in value.split('\n')))
            sheet.set_row(row_index, min(400, max(45, lines * 13 + 6)))
            for column, link in [*enumerate(regions, 3),
                                 *((3 + len(region_names) if i == 0 else extra_start + i - 1, link) for i, link in enumerate(other))]:
                if link is None:
                    continue
                relative = Path(link['path'])
                image_name = os.path.normcase(relative.name) if relative.parent == Path('map-images') else None
                reused = image_name in reused_images
                if not (stage/relative).is_file() and not reused:
                    raise ValueError(f'Kartenbild fehlt: {relative}')
                address = os.path.relpath(output/relative, target.parent)
                status = sheet.write_url(row_index, column, 'external:' + address, link_format,
                                         link['label'].removeprefix('Szenario · '))
                if status != 0:
                    raise ValueError(f'Excel konnte den Kartenlink nicht speichern: {relative}')
                if image_name is not None:
                    references.add(image_name)

        ranking = book.add_worksheet('Spielzeit pro Profil')
        ranking.hide_gridlines(2)
        ranking.freeze_panes(5, 0)
        ranking.set_column_pixels(0, 0, 85)
        ranking.set_column_pixels(1, 1, 320)
        ranking.set_column_pixels(2, 2, 100)
        ranking.set_column_pixels(3, 3, 150)
        ranking.set_row(1, 25)
        ranking.set_row(4, 25)
        ranking.write('A2', 'Spielzeit pro Profil', title)
        ranking.write('A3', 'Jede Partie zählt beim Profil ihres längsten gespeicherten Stands.', note)
        if profiles:
            ranking.add_table(4, 0, 4 + len(profiles), 3, {
                'name':'Profilspielzeiten', 'style':'Table Style Light 9',
                'columns':[{'header':label, 'header_format':head}
                           for label in ('Rang', 'Profil', 'Partien', 'Spielzeit (h:mm:ss)')],
            })
        else:
            ranking.write_row(4, 0, ('Rang', 'Profil', 'Partien', 'Spielzeit (h:mm:ss)'), head)
        for index, (profile, games, milliseconds) in enumerate(profiles, 1):
            excel_row = index + 4
            ranking.set_row(excel_row, 19)
            ranking.write_row(excel_row, 0, (index, profile, games), body)
            ranking.write_number(excel_row, 0, index, count)
            ranking.write_number(excel_row, 2, games, count)
            ranking.write_number(excel_row, 3, (milliseconds // 1000) / 86400, time)
    return references
