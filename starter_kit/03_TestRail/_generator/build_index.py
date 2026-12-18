"""Build Case_Index.tsv and Coverage_Map.md from a downloaded TestRail export (CSV or XLSX).
Run from the project root or from 03_TestRail (output always goes to 03_TestRail):
    python3 _generator/build_index.py raw_export/<file>.csv [--ticket-regex "PRJ-\\d+"] [--section-col "Section Hierarchy"]
Column names are auto-detected (case-insensitive): ID, Title, Section Hierarchy / Section, Priority, Type, References, Preconditions.
If a column is missing it is left empty. Only the standard library is needed (openpyxl only for .xlsx)."""
import argparse, collections, csv, os, re, sys
OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # always the 03_TestRail folder

ap = argparse.ArgumentParser()
ap.add_argument('src'); ap.add_argument('--ticket-regex', default=r'[A-Z][A-Z0-9]+-\d+')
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

rows = load(a.src)
if not rows: sys.exit('no rows read')
cols = {c.lower().strip(): c for c in rows[0].keys()}
def col(*names):
    for n in names:
        if n.lower() in cols: return cols[n.lower()]
sec_c = a.section_col or col('section hierarchy', 'section'); id_c = col('id', 'case id')
ti_c = col('title'); pr_c = col('priority'); ty_c = col('type'); rf_c = col('references', 'refs')
g = lambda r, c: (r.get(c, '') if c else '') or ''
tick = re.compile(a.ticket_regex)
def tickets(r): return sorted(set(tick.findall(g(r, rf_c) + ' ' + g(r, ti_c))))

with open(os.path.join(OUT, 'Case_Index.tsv'), 'w', encoding='utf-8') as f:
    f.write('Section\tTitle\tPriority\tType\tTickets\tID\n')
    for r in rows:
        f.write('\t'.join([g(r, sec_c), g(r, ti_c).replace('\t', ' '), g(r, pr_c), g(r, ty_c), ','.join(tickets(r)), g(r, id_c)]) + '\n')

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
       '1. `grep -n -i "<PRJ-XXX|keyword|section>" Coverage_Map.md` — find related sections / tickets.',
       '2. `grep -i "<keyword|ticket|section>" Case_Index.tsv` (columns: Section, Title, Priority, Type, Tickets, ID). Never read the raw export in full.',
       '3. Open full steps only for the few matches (`grep -i -A3 "<title>" raw_export/<file>`).',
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
open(os.path.join(OUT, 'Coverage_Map.md'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print(f'{len(rows)} cases, {len(sec)} sections, {len(tk)} tickets -> Case_Index.tsv, Coverage_Map.md')
