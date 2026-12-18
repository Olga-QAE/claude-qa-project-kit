"""Store coverage of the TestRail baseline. Reads 03_TestRail/Case_Index.tsv and the store codes from
01_Knowledge_Base/Stores/_STORES.md, writes 03_TestRail/Store_Coverage.md.
A store-specific case has [CODE] in its section or title; no tag = Common.
Run from anywhere:  python3 03_TestRail/_generator/store_coverage.py   (after build_index.py)"""
import collections, os, re, sys
TR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))      # 03_TestRail
ROOT = os.path.dirname(TR)
reg = os.path.join(ROOT, '01_Knowledge_Base', 'Stores', '_STORES.md')
idx = os.path.join(TR, 'Case_Index.tsv')
if not os.path.isfile(reg): sys.exit('no store registry: ' + reg)
if not os.path.isfile(idx): sys.exit('no Case_Index.tsv - run build_index.py first')
codes, refs, inside = [], set(), False                       # only the first column of the Stores table (header starts with "| Code | Name")
for line in open(reg, encoding='utf-8'):
    if line.startswith('| Code | Name'): inside = True; continue
    if inside:
        if not line.startswith('|'): break
        m = re.match(r'^\| ([A-Z0-9]{2,6}) \|', line)
        if m and m.group(1) not in codes:
            codes.append(m.group(1))
            if '| Reference |' in line: refs.add(m.group(1))
if not codes: sys.exit('no store codes found in the registry')
tags = {c: re.compile(r'\[' + re.escape(c) + r'\]') for c in codes}
tot = collections.Counter(); sec = collections.OrderedDict(); n = 0
with open(idx, encoding='utf-8') as f:
    next(f)
    for line in f:
        p = line.rstrip('\n').split('\t')
        if len(p) < 2: continue
        n += 1; text = p[0] + ' ' + p[1]; top = p[0].split(' > ')[0]
        hit = [c for c in codes if tags[c].search(text)] or ['Common']
        for h in hit:
            tot[h] += 1; sec.setdefault(top, collections.Counter())[h] += 1
cols = ['Common'] + codes
out = ['# Store coverage of the TestRail baseline', '',
       f'Generated from `Case_Index.tsv` ({n} cases). Store tag = `[CODE]` in the section or title; no tag = Common. Codes come from `01_Knowledge_Base/Stores/_STORES.md`.', '',
       '## Totals', '', '| ' + ' | '.join(cols) + ' |', '|' + '---|' * len(cols), '| ' + ' | '.join(str(tot[c]) for c in cols) + ' |', '']
empty = [c for c in codes if tot[c] == 0 and c not in refs]   # the reference store normally has only Common cases
if empty:
    out += ['> No store-specific cases yet for: ' + ', '.join(empty) + '. Check that language, currency, payment, delivery and design differences of these stores are covered (skill `*-stores`).', '']
out += ['## By top-level section', '', '| Section | ' + ' | '.join(cols) + ' |', '|---|' + '---|' * len(cols)]
for s, c in sec.items(): out.append(f'| {s} | ' + ' | '.join(str(c[x]) for x in cols) + ' |')
open(os.path.join(TR, 'Store_Coverage.md'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('Store_Coverage.md written:', dict(tot))
