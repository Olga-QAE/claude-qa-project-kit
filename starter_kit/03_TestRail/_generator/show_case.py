"""Show the FULL rows (every column, multi-line steps included) of a TestRail export whose ID or Title contains the text.
    python3 _generator/show_case.py raw_export/<file>.csv "<part of title or ID>" [--max 5] [--sheet NAME]
Use it instead of `grep -A`: in a CSV one case can span many lines and grep cuts it, which gives a false Reuse.
Standard library only (openpyxl for .xlsx)."""
import argparse, csv, sys

ap = argparse.ArgumentParser()
ap.add_argument('src'); ap.add_argument('text')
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
needle = a.text.lower().strip()
if not needle: sys.exit('ERROR: empty search text')
keys = [k for k in (rows[0].keys() if rows else []) if k and k.lower().strip() in ('id', 'case id', 'title')]
hits = [r for r in rows if needle in ' '.join(str(r.get(k) or '') for k in (keys or r.keys())).lower()]
if not hits:
    sys.exit(f'No case with "{a.text}" in {", ".join(keys) or "any column"}. Try a shorter keyword.')
for n, r in enumerate(hits[:a.max], 1):
    print(f'=== case {n} of {len(hits)} ===')
    for k, v in r.items():
        v = str(v or '').strip()
        if k and v: print(f'{k}:' + ('\n  ' + v.replace('\n', '\n  ') if '\n' in v else ' ' + v))
if len(hits) > a.max: print(f'... {len(hits) - a.max} more; narrow the text or use --max.')
