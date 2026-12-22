"""Build Case_Index.tsv and Coverage_Map.md from a downloaded TestRail export (CSV or XLSX).
Run from the project root or from 03_TestRail (output always goes to 03_TestRail):
    python3 _generator/build_index.py raw_export/<file>.csv [--ticket-regex "PRJ-\\d+"] [--section-col "Section Hierarchy"]
Column names are auto-detected (case-insensitive): ID, Title, Section Hierarchy / Section, Priority, Type, References, Preconditions.
If a column is missing it is left empty. Only the standard library is needed (openpyxl only for .xlsx)."""
import argparse, collections, csv, os, re, sys
OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # always the 03_TestRail folder

ap = argparse.ArgumentParser()
ap.add_argument('src'); ap.add_argument('--ticket-regex', default=r'[A-Z][A-Z0-9_]+-\d+')
ap.add_argument('--section-col', default=None); ap.add_argument('--sheet', default=None)
a = ap.parse_args()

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
if not rows: sys.exit('ERROR: no rows read')
cols = {c.lower().strip(): c for c in rows[0].keys()}
def col(*names):
    for n in names:
        if n.lower() in cols: return cols[n.lower()]
sec_c = a.section_col or col('section hierarchy', 'section'); id_c = col('id', 'case id')
ti_c = col('title'); pr_c = col('priority'); ty_c = col('type'); rf_c = col('references', 'refs')
missing = [n for n, c in (('ID', id_c), ('Title', ti_c)) if not c]
if missing:
    sys.exit(f"ERROR: required column(s) not found: {', '.join(missing)}. Columns in the file: {', '.join(rows[0].keys())}. Nothing was written.")
if not sec_c: print('WARNING: no Section / Section Hierarchy column found; all cases go to the empty section', file=sys.stderr)
# one line per case: tabs, CR and LF inside any value become spaces (they would break the TSV)
g = lambda r, c: re.sub(r'[\t\r\n]+', ' ', str(((r.get(c, '') if c else '') or ''))).strip()
rows = [r for r in rows if g(r, id_c) or g(r, ti_c)]  # drop completely empty rows
if not rows: sys.exit('ERROR: no non-empty rows (no ID and no Title anywhere). Nothing was written.')
seen = collections.Counter(g(r, id_c) for r in rows if g(r, id_c))
dups = sorted(i for i, n in seen.items() if n > 1)
if dups: print(f"WARNING: duplicate case IDs: {', '.join(dups[:10])}{' ...' if len(dups) > 10 else ''}", file=sys.stderr)
tick = re.compile(a.ticket_regex)
def tickets(r): return sorted(set(tick.findall(g(r, rf_c) + ' ' + g(r, ti_c))))

tsv = 'Section\tTitle\tPriority\tType\tTickets\tID\n' + ''.join(
    '\t'.join([g(r, sec_c), g(r, ti_c), g(r, pr_c), g(r, ty_c), ','.join(tickets(r)), g(r, id_c)]) + '\n' for r in rows)

sec = collections.OrderedDict()
for r in rows: sec.setdefault(g(r, sec_c), []).append(r)
top = collections.OrderedDict()
for r in rows: top.setdefault(g(r, sec_c).split(' > ')[0], []).append(r)
tk = collections.defaultdict(collections.Counter)
for r in rows:
    for t in tickets(r): tk[t][g(r, sec_c).split(' > ')[0]] += 1

out = ['# TestRail coverage map', '',
       f'Generated from `{a.src}`: {len(rows)} cases, {len(sec)} sections. The export is a snapshot — TestRail itself may be newer.', '',
       '## How to use when writing test cases for a task',
       '1. `grep -n -E -i "<PRJ-XXX|keyword|section>" Coverage_Map.md` — find related sections / tickets.',
       '2. `grep -E -i "<keyword|ticket|section>" Case_Index.tsv` (columns: Section, Title, Priority, Type, Tickets, ID). Never read the raw export in full.',
       '3. Open full steps only for the few matches (`python3 _generator/show_case.py raw_export/<file> "<title>"`, or `--id C123` for one exact ID; do not use `grep -A`: a case can span many lines and grep cuts it).',
       '4. Classify each planned case: Reuse / Update / New. New cases follow the conventions in `README.md`.', '',
       '## Top-level sections', '', '| Section | Cases |', '|---|---|']
out += [f'| {k} | {len(v)} |' for k, v in top.items()]
out += ['', '## Tickets covered', '', '| Ticket | Cases | Top-level sections |', '|---|---|---|']
for t in sorted(tk): out.append(f"| {t} | {sum(tk[t].values())} | {', '.join(f'{k} ({v})' for k, v in tk[t].most_common())} |")
P = ['Critical', 'High', 'Medium', 'Low']
out += ['', '## Sections', '', '| Section | Cases | Crit/High/Med/Low | Tickets |', '|---|---|---|---|']
for s, xs in sec.items():
    pc = collections.Counter(g(x, pr_c) for x in xs)
    out.append(f"| {s} | {len(xs)} | {'/'.join(str(pc[p]) for p in P)} | {', '.join(sorted({t for x in xs for t in tickets(x)}))} |")
def atomic_write(name, text):
    # write to a temp file first, replace the old file only after everything succeeded
    tmp = os.path.join(OUT, name + '.tmp')
    with open(tmp, 'w', encoding='utf-8') as fh: fh.write(text)
    os.replace(tmp, os.path.join(OUT, name))
atomic_write('Case_Index.tsv', tsv)
atomic_write('Coverage_Map.md', '\n'.join(out) + '\n')
print(f'{len(rows)} cases, {len(sec)} sections, {len(tk)} tickets -> Case_Index.tsv, Coverage_Map.md')
