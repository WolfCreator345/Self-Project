import json, sys, re, collections
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from classify import load, classify, SUBJECTS, THEMES
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

SRC, OUT = sys.argv[1], sys.argv[2]
PER_SHELF, PER_SHELF_SLIM, SHELVES_PER_UNIT = 30, 60, 6
books = classify(load())

def ddc_key(c):
    try: return float(c)
    except: return 9999.0

# Shelf placement: within each rack, group by theme (in the theme order), then call number, then accession.
theme_order = {r: [n for n, _ in THEMES[r]] for r in THEMES}
for r in THEMES:  # de-duplicate theme names keeping first position
    seen = []; [seen.append(n) for n in theme_order[r] if n not in seen]; theme_order[r] = seen
placed = []
for rack in sorted(SUBJECTS):
    items = [b for b in books if b['rack'] == rack]
    items.sort(key=lambda b: (theme_order[rack].index(b['theme']), ddc_key(b['cls']), b['bno'], b['acc']))
    used = 0.0
    for b in items:
        slim = b['theme'].startswith('Bare Acts')
        cost = 1 / (PER_SHELF_SLIM if slim else PER_SHELF)
        if used + cost > int(used) + 1 + 1e-9:
            used = float(int(used) + 1)
        shelf_index = int(used)
        used += cost
        unit = shelf_index // SHELVES_PER_UNIT + 1
        b['unit'] = f"{rack}{unit}"
        b['shelf'] = shelf_index % SHELVES_PER_UNIT + 1
        b['location'] = f"{b['unit']}-{b['shelf']}"
        placed.append(b)
order = {id(b): i for i, b in enumerate(placed)}

NAVY, GOLD, RED = '312B6A', 'CDAD69', 'C22222'
head_font = Font(bold=True, color='FFFFFF', name='Calibri', size=11)
head_fill = PatternFill('solid', fgColor=NAVY)
thin = Side(style='thin', color='D9D6E8')
wrap = Alignment(wrap_text=True, vertical='top')

def sheet(ws, headers, rows, widths, colour_col=None):
    ws.append(headers)
    for c in ws[1]:
        c.font, c.fill = head_font, head_fill
        c.alignment = Alignment(wrap_text=True, vertical='center')
    for r in rows: ws.append(r)
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = 'C2'
    ws.auto_filter.ref = ws.dimensions
    ws.row_dimensions[1].height = 32
    for row in ws.iter_rows(min_row=2):
        for c in row: c.alignment = wrap; c.border = Border(bottom=thin)
    if colour_col:
        for row in ws.iter_rows(min_row=2):
            rack = row[colour_col - 1].value
            if rack in SUBJECTS:
                row[colour_col - 1].fill = PatternFill('solid', fgColor=SUBJECTS[rack][1][1:])
                row[colour_col - 1].font = Font(bold=True, color='FFFFFF')

wb = openpyxl.Workbook()
H = ['Accession No.', 'Barcode', 'Title', 'Author', 'Ed.', 'Place & Publisher', 'Year', 'Class No.', 'Book No.',
     'Call No.', 'Class No. as entered', 'Class No. source', 'Rack', 'Subject', 'Theme', 'Rack unit', 'Shelf',
     'Location', 'Shelf order', 'Cover colours', 'Notes']
W = [10, 15, 48, 22, 7, 26, 7, 11, 10, 18, 12, 26, 6, 30, 34, 8, 6, 9, 8, 17, 34]
def row(b):
    s = SUBJECTS[b['rack']]
    return [b['acc'], b['barcode'], b['title'], b['author'] or '', b['ed'] if b['ed'] is not None else '',
            b['pub'] or '', b['year'] if b['year'] is not None else '', b['cls'], b['bno'], f"{b['cls']} {b['bno']}".strip(),
            '' if b['cls_raw'] is None else str(b['cls_raw']), b['cls_source'], b['rack'], s[0], b['theme'],
            b['unit'], b['shelf'], b['location'], order[id(b)] + 1, f"{s[1]} → {s[2]}", '; '.join(b['notes'])]

ws = wb.active; ws.title = 'Catalogue'
sheet(ws, H, [row(b) for b in sorted(books, key=lambda b: b['acc'])], W, colour_col=13)
for r in ws.iter_rows(min_row=2):
    if r[11].value.startswith('Suggested'): r[7].fill = PatternFill('solid', fgColor='FFF2CC'); r[8].fill = PatternFill('solid', fgColor='FFF2CC')
    elif r[20].value and 'Book No. suggested' in r[20].value: r[8].fill = PatternFill('solid', fgColor='FFF2CC')
    r[1].font = Font(name='Consolas', bold=True)

ws2 = wb.create_sheet('Shelf order')
sheet(ws2, ['Location', 'Barcode'] + [h for h in H if h not in ('Location', 'Barcode')],
      [[r[17], r[1]] + [v for i, v in enumerate(r) if i not in (17, 1)] for r in (row(b) for b in placed)],
      [9, 15] + [w for i, w in enumerate(W) if i not in (17, 1)], colour_col=14)

ws3 = wb.create_sheet('Racks')
rows3 = []
for rack in sorted(SUBJECTS):
    items = [b for b in placed if b['rack'] == rack]
    units = sorted({b['unit'] for b in items}, key=lambda u: int(u[1:]))
    shelves = sorted({b['location'] for b in items}, key=lambda l: (int(l.split('-')[0][1:]), int(l.split('-')[1])))
    cls = sorted({b['cls'] for b in items if b['cls']}, key=ddc_key)
    rows3.append([rack, SUBJECTS[rack][0], len(items), len({b['title'].lower() for b in items}), ', '.join(units),
                  len(shelves), f"{items[0]['location']} to {items[-1]['location']}",
                  f"{cls[0]} – {cls[-1]}" if cls else '', SUBJECTS[rack][1], SUBJECTS[rack][2],
                  '; '.join(f"{t} ({sum(1 for b in items if b['theme'] == t)})" for t in theme_order[rack] if any(b['theme'] == t for b in items))])
sheet(ws3, ['Rack', 'Subject', 'Copies', 'Titles', 'Rack units', 'Shelves used', 'First – last location',
            'Class No. range', 'Cover colour (from)', 'Cover colour (to)', 'Themes (copies)'],
      rows3, [6, 34, 8, 8, 12, 8, 16, 18, 12, 12, 90], colour_col=1)
for r in ws3.iter_rows(min_row=2):
    for i in (8, 9):
        r[i].fill = PatternFill('solid', fgColor=r[i].value[1:]); r[i].font = Font(color='FFFFFF', bold=True)

ws4 = wb.create_sheet('Shelf labels')
rows4 = []
for loc in dict.fromkeys(b['location'] for b in placed):
    items = [b for b in placed if b['location'] == loc]
    rows4.append([loc, items[0]['rack'], SUBJECTS[items[0]['rack']][0],
                  ' / '.join(dict.fromkeys(b['theme'] for b in items)), len(items),
                  f"{items[0]['cls']} {items[0]['bno']}", f"{items[-1]['cls']} {items[-1]['bno']}",
                  f"{items[0]['barcode']} … {items[-1]['barcode']}" if len(items) > 1 else items[0]['barcode']])
sheet(ws4, ['Location', 'Rack', 'Subject', 'Themes on this shelf', 'Copies', 'First call no.', 'Last call no.', 'Barcodes'],
      rows4, [9, 6, 34, 60, 8, 18, 18, 30], colour_col=2)

ws5 = wb.create_sheet('Notes')
notes = [
 ('Barcode', 'Each copy gets NFSUBBS + its 5-digit Accession No. (Acc. No. 1 = NFSUBBS00001, Acc. No. 1242 = NFSUBBS01242). One barcode per physical copy; new purchases continue from NFSUBBS01243.'),
 ('Racks', 'Racks are by subject, decided mainly by the Dewey Class No.; a few books were placed by their title where the class number pointed elsewhere (e.g. cyber-security audit books in 657–658 go to Rack B). Rack letters skip I so it is not confused with 1.'),
 ('Themes', 'Each book has a theme (topic within its subject), worked out from its title and class number. Shelves are filled theme by theme, so each shelf label (sheet "Shelf labels") lists the themes on it.'),
 ('Shelves', f'Assumed {PER_SHELF} books per shelf ({PER_SHELF_SLIM} for slim bare-act booklets) and {SHELVES_PER_UNIT} shelves per rack unit. A subject that needs more shelves continues in the next unit (A1, A2, …). Location "A2-3" = Rack A, unit 2, shelf 3. Change these numbers to your real shelf sizes and the locations can be recalculated.'),
 ('Shelf order', 'Within each theme, books stand in call-number order (Class No., then Book No.), so copies of the same title sit together. Sheet "Shelf order" is the list to follow when arranging the racks.'),
 ('Class No. source', '"Catalogue" = from your sheet. "Copied from another copy" = an untagged copy of a title that is classified elsewhere in the sheet. "Suggested from the title: please verify" = no class number anywhere in the sheet; highlighted yellow.'),
 ('Corrections', 'Some Class Nos. lost their leading zeros in Excel (5.14 → 005.14) or had the Book No. typed in (006.4/JAI/I); these are restored and noted in the Notes column. The original value is kept in "Class No. as entered".'),
 ('Cover colours', 'Each rack has a colour pair used for the book covers and rack signs on the library website, matching the site design.'),
 ('Rows', 'The original sheet had 2,017 rows: 1,242 books (Acc. No. 1–1242, none missing or repeated) and 775 empty rows, which are left out here.'),
]
sheet(ws5, ['Topic', 'Detail'], notes, [18, 120])
wb.save(OUT)
c = collections.Counter(b['rack'] for b in books)
print('saved', OUT, len(books), 'books', dict(sorted(c.items())))
for r in rows3: print(r[0], r[1], r[2], 'copies', r[4], r[5], 'shelves')
