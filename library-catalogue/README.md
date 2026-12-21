# NFSU Bhubaneswar library catalogue: barcodes, racks and themes

`NFSU-BBS-Library-Catalogue-Barcoded.xlsx` is built from the library's catalogue sheet (`CAT. Lib. NFSUBBS.xlsx`, 1,242 books).

| Sheet | What it holds |
|---|---|
| Catalogue | Every copy in accession order, with its barcode, call number, rack, subject, theme and shelf location |
| Shelf order | The same copies in the order they stand on the racks: use it to arrange the shelves |
| Racks | One row per rack: subject, copies, shelves used, class-number range, cover colours and themes |
| Shelf labels | One row per shelf: the text for its shelf sign (themes, first and last call number) |
| Notes | How barcodes, racks, themes and shelves were decided, and what to verify |

Yellow cells are suggested class or book numbers for books that had none: please verify them.

To rebuild after changing the shelf sizes (`PER_SHELF`, `PER_SHELF_SLIM`, `SHELVES_PER_UNIT` in `scripts/build.py`):

```bash
python3 scripts/build.py "CAT. Lib. NFSUBBS.xlsx" NFSU-BBS-Library-Catalogue-Barcoded.xlsx
```

## On the website

The catalogue was imported into the library website on 21 December 2026 (744 titles, 1,242 copies, sample books removed).
Each copy's rack unit and shelf on the site match the workbook. To re-import after a change, run
`scripts/make_import.py` and have an administrator send the batches to the site's `nfsu-library/v1/import` route;
copies are matched on barcode, so nothing is duplicated.
