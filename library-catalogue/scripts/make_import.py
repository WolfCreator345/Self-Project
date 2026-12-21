"""Turn the barcoded workbook into JSON batches for the website's admin-only import route.

    python3 scripts/make_import.py NFSU-BBS-Library-Catalogue-Barcoded.xlsx batches/

Each batch is POSTed to /cms/wp-json/nfsu-library/v1/import by a signed-in administrator
(cookie + X-WP-Nonce). The first batch also removes sample books and sets the subjects.
Books are matched on "key" and copies on barcode, so re-sending a batch updates, never duplicates.
"""
import collections, hashlib, json, os, re, sys
import openpyxl

SUBJECT_KEYS = {'A': 'law', 'B': 'cyber', 'C': 'computing', 'D': 'fsc', 'E': 'medicine',
                'F': 'lifesci', 'G': 'criminology', 'H': 'admin', 'J': 'general', 'K': 'fiction'}
BATCH = 100

def main(xlsx, out, added_day='2026-12-21'):
    wb = openpyxl.load_workbook(xlsx)
    ws = wb['Catalogue']
    hdr = [c.value for c in ws[1]]
    rows = [dict(zip(hdr, r)) for r in ws.iter_rows(min_row=2, values_only=True)]
    racks = {r[0]: r for r in wb['Racks'].iter_rows(min_row=2, values_only=True)}
    subjects = [{'key': SUBJECT_KEYS[k], 'name': racks[k][1], 'rack': k, 'from': racks[k][8], 'to': racks[k][9]} for k in sorted(racks)]
    norm = lambda t: ' '.join(re.sub(r'[^a-z0-9 ]', ' ', t.lower()).split())
    groups = collections.OrderedDict()
    for r in sorted(rows, key=lambda r: r['Accession No.']):
        groups.setdefault(norm(r['Title']) + '|' + str(r['Ed.']).strip().lower(), []).append(r)
    books = []
    for k, cs in groups.items():
        f = cs[0]
        hh, mm = divmod(max(c['Accession No.'] for c in cs), 60)  # later accessions read as newer arrivals
        books.append({'key': 'acc:' + hashlib.sha1(k.encode()).hexdigest()[:20], 'title': f['Title'],
                      'author': str(f['Author'] or ''), 'edition': str(f['Ed.'] or ''), 'publisher': str(f['Place & Publisher'] or ''),
                      'year': str(f['Year'] or ''), 'class_no': f['Class No.'], 'book_no': f['Book No.'], 'theme': f['Theme'],
                      'subject': SUBJECT_KEYS[f['Rack']], 'added': f'{added_day} {hh % 24:02d}:{mm:02d}:00',
                      'copies': [{'barcode': c['Barcode'], 'rack': c['Rack unit'], 'shelf': c['Shelf']} for c in cs]})
    os.makedirs(out, exist_ok=True)
    for i in range(0, len(books), BATCH):
        body = {'books': books[i:i + BATCH]}
        if i == 0:
            body.update(remove_sample=True, subjects=subjects)
        with open(os.path.join(out, f'batch{i // BATCH:02d}.json'), 'w') as fh:
            json.dump(body, fh)
    print(len(books), 'titles,', sum(len(b['copies']) for b in books), 'copies')

if __name__ == '__main__':
    main(*sys.argv[1:3])
