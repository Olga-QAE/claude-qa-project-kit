"""Show the FULL rows (every column, multi-line steps included) of a TestRail export.
    python3 _generator/show_case.py raw_export/<file>.csv "<part of the title>" [--max 5] [--sheet NAME]
    python3 _generator/show_case.py raw_export/<file>.csv --id C123          (exactly this ID, nothing else)
Without --id: if the text equals an ID exactly (C1), only that case is shown (not C10, C11); otherwise the text is searched
in the ID and Title columns as a part of the value. Use it instead of `grep -A`: in a CSV one case can span many lines and
grep cuts it, which gives a false Reuse. Standard library only (openpyxl for .xlsx)."""
import argparse, csv, sys

ap = argparse.ArgumentParser()
ap.add_argument('src'); ap.add_argument('text', nargs='?', default='')
ap.add_argument('--id', dest='case_id', default=None, help='show only the case with exactly this ID')
ap.add_argument('--max', type=int, default=5); ap.add_argument('--sheet', default=None)
a = ap.parse_args()
csv.field_size_limit(min(sys.maxsize, 2**31 - 1))


def load(path):
    if path.lower().endswith(('.xlsx', '.xlsm')):
        import openpyxl
        wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
        ws = wb[a.sheet] if a.sheet else wb.worksheets[0]
        rows = list(ws.iter_rows(values_only=True)); head = [str(h or '').strip() for h in rows[0]]
        return [dict(zip(head, ['' if v is None else str(v) for v in r])) for r in rows[1:]]
    return list(csv.DictReader(open(path, encoding='utf-8-sig', newline='')))


try:
    rows = load(a.src)
except Exception as e:
    sys.exit(f'ERROR: cannot read {a.src}: {e}')
first = rows[0].keys() if rows else []
id_keys = [k for k in first if k and k.lower().strip() in ('id', 'case id')]
keys = [k for k in first if k and k.lower().strip() in ('id', 'case id', 'title')]
norm = lambda v: str(v or '').strip().lower()
if a.case_id is not None:
    needle = norm(a.case_id)
    if not needle: sys.exit('ERROR: empty --id')
    if not id_keys: sys.exit('ERROR: this export has no ID column, search by title instead')
    hits = [r for r in rows if any(norm(r.get(k)) == needle for k in id_keys)]
    if not hits: sys.exit(f'No case with ID "{a.case_id}" in {a.src}. IDs are matched exactly (C1 is not C10).')
else:
    needle = norm(a.text)
    if not needle: sys.exit('ERROR: give the text to search, or --id C123')
    hits = [r for r in rows if any(norm(r.get(k)) == needle for k in id_keys)]       # an exact ID wins over partial matches
    if not hits:
        hits = [r for r in rows if needle in ' '.join(str(r.get(k) or '') for k in (keys or r.keys())).lower()]
    if not hits:
        sys.exit(f'No case with "{a.text}" in {", ".join(keys) or "any column"}. Try a shorter keyword.')
for n, r in enumerate(hits[:a.max], 1):
    print(f'=== case {n} of {len(hits)} ===')
    for k, v in r.items():
        v = str(v or '').strip()
        if k and v: print(f'{k}:' + ('\n  ' + v.replace('\n', '\n  ') if '\n' in v else ' ' + v))
if len(hits) > a.max: print(f'... {len(hits) - a.max} more; narrow the text or use --max.')
