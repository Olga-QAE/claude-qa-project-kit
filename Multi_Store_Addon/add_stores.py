#!/usr/bin/env python3
"""Add multi-store support to an EXISTING QA project folder (made by init_project.sh from starter_kit).

Usage:   python3 add_stores.py <project_folder> [--conf stores.conf] [--dry-run]
Needs:   Python 3.8+ (standard library only). The project must contain CLAUDE.md and .claude/setup.info.

What it does (safe to run again; adding a store later = add a [store.CODE] block and run again):
  * creates 01_Knowledge_Base/Stores/_STORES.md (registry) and Stores/<CODE>.md  (existing rows / files are never overwritten;
    a new store is appended)
  * creates skill <prefix>-stores (once, never overwritten)
  * adds / refreshes marked blocks (between <!-- MULTISTORE:BEGIN --> and <!-- MULTISTORE:END -->) in CLAUDE.md, README.md,
    the env-runner agent, the test-cases / delegation / task-wrapup skills, STATUS and INPUT templates, _KB_MAP.md, 03_TestRail/README.md
    - in .claude/ and in the backup copy 00_Templates/Claude_Setup/ alike, so check_setup.sh stays green
  * copies 03_TestRail/_generator/store_coverage.py and runs it when Case_Index.tsv exists
  * backs up every changed file to _Archive_old_versions/multistore_addon_<time>/ (Claude may not read that folder)
Nothing outside the project folder is touched. Existing task folders are not changed."""
import argparse, configparser, datetime, glob, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.join(HERE, 'addon_kit')
BEGIN, END = '<!-- MULTISTORE:BEGIN -->', '<!-- MULTISTORE:END -->'
CODE_RE = re.compile(r'^[A-Z0-9]{2,6}$')

ap = argparse.ArgumentParser(description='Add multi-store support to an existing QA project folder.')
ap.add_argument('project')
ap.add_argument('--conf', default=os.path.join(HERE, 'stores.conf'))
ap.add_argument('--dry-run', action='store_true', help='show what would change, write nothing')
a = ap.parse_args()
root = os.path.abspath(os.path.expanduser(a.project))
DRY = a.dry_run
STAMP = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
log, warns = [], []


def die(msg): sys.exit('ERROR: ' + msg)
def one_line(v): return re.sub(r'\s+', ' ', (v or '').replace('|', '/')).strip()
def fill(v, what): return v if v else '@@FILL: ' + what + '@@'
def rd(p): return open(p, encoding='utf-8').read()
def kit(name): return rd(os.path.join(KIT, name))


# ---------- project and config ----------
if not os.path.isdir(root): die('project folder not found: ' + root)
info = {}
sp = os.path.join(root, '.claude', 'setup.info')
if not os.path.isfile(sp) or not os.path.isfile(os.path.join(root, 'CLAUDE.md')):
    die('this does not look like a project made by init_project.sh (CLAUDE.md or .claude/setup.info missing)')
for line in open(sp, encoding='utf-8'):
    k, _, v = line.strip().partition('=')
    info[k] = v
KEY, PFX = info.get('KEY', ''), info.get('PREFIX', '')
if not KEY or not PFX: die('.claude/setup.info has no KEY / PREFIX')
if not os.path.isfile(a.conf): die('config not found: %s (copy stores.conf.example to stores.conf and fill it)' % a.conf)

cp = configparser.ConfigParser(interpolation=None, inline_comment_prefixes=None)
cp.read(a.conf, encoding='utf-8')
stores, ref = [], None
for sec in cp.sections():
    if not sec.lower().startswith('store.'): continue
    code = sec.split('.', 1)[1].strip().upper()
    if not CODE_RE.match(code): die('store code "%s" must be 2-6 capital letters or digits' % code)
    if any(s['code'] == code for s in stores): die('store code %s is listed twice' % code)
    g = lambda k: one_line(cp.get(sec, k, fallback=''))
    s = dict(code=code, name=g('name') or code, locale=g('locale'), currency=g('currency'), int_url=g('int_url'),
             stg_url=g('stg_url'), prod_url=g('prod_url'), email=g('test_email'), payment=g('payment'),
             delivery=g('delivery'), design=g('design'), scope=g('admin_scope'),
             reference=g('reference').lower() in ('yes', 'y', 'true', '1'))
    if s['reference']:
        if ref: die('more than one store has reference = yes')
        ref = code
    stores.append(s)
if not stores: die('no [store.CODE] blocks in ' + a.conf)
if not ref: die('mark exactly one store with reference = yes')
common = {k: one_line(cp.get('common', k, fallback='')) for k in ('int_admin_url', 'stg_admin_url', 'prod_admin_url')}

# an existing registry wins: the reference store is changed there by hand, never silently by a re-run
_reg_old = os.path.join(root, '01_Knowledge_Base', 'Stores', '_STORES.md')
if os.path.isfile(_reg_old):
    _m = re.search(r'Reference store: \*\*([A-Z0-9]{2,6})\*\*', rd(_reg_old))
    if _m and _m.group(1) != ref:
        warns.append('stores.conf marks %s as reference, but the registry says %s. The registry wins (%s is used everywhere). '
                     'To change the reference store edit "Reference store" and the Role column in _STORES.md by hand, then run again.'
                     % (ref, _m.group(1), _m.group(1)))
        ref = _m.group(1)
if ref not in [s['code'] for s in stores]:
    die('the registry says the reference store is %s, but %s has no [store.%s] block. Nothing was written. Add that block back '
        '(the reference store must stay in the list), or first change "Reference store" and the Role column in _STORES.md by hand.'
        % (ref, a.conf, ref))


# ---------- file helpers ----------
def backup_dir(): return os.path.join(root, '_Archive_old_versions', 'multistore_addon_' + STAMP)

def write(rel, text, why):
    p = os.path.join(root, rel)
    old = rd(p) if os.path.isfile(p) else None
    if old == text: return False
    if not DRY:
        if old is not None:
            b = os.path.join(backup_dir(), rel)
            os.makedirs(os.path.dirname(b), exist_ok=True)
            shutil.copy2(p, b)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, 'w', encoding='utf-8', newline='\n').write(text)
    log.append(('created' if old is None else 'updated') + ': ' + rel + ' (' + why + ')')
    return True

def mirrors(rel):
    out = [rel]
    cs = os.path.join(root, '00_Templates', 'Claude_Setup')
    if os.path.isdir(cs):
        if rel.startswith('.claude/agents/'): out.append('00_Templates/Claude_Setup/agents/' + rel[len('.claude/agents/'):])
        if rel.startswith('.claude/skills/'): out.append('00_Templates/Claude_Setup/skills/' + rel[len('.claude/skills/'):])
    return out

def patch(rel, block, anchor=None, why='multi-store block'):
    """Insert / refresh the marked block. anchor = line prefix to insert BEFORE (otherwise append at the end)."""
    for r in mirrors(rel):
        p = os.path.join(root, r)
        if not os.path.isfile(p):
            warns.append('missing, skipped: ' + r); continue
        t = rd(p)
        wrapped = BEGIN + '\n' + block.rstrip('\n') + '\n' + END + '\n'
        if BEGIN in t and END in t:
            new = re.sub(re.escape(BEGIN) + r'.*?' + re.escape(END) + r'\n?', lambda m: wrapped, t, flags=re.S)
        else:
            pos = -1
            if anchor:
                m = re.search(r'^' + re.escape(anchor), t, flags=re.M)
                pos = m.start() if m else -1
            if pos >= 0: new = t[:pos] + wrapped + '\n' + t[pos:]
            else: new = t.rstrip('\n') + '\n\n' + wrapped
        write(r, new, why)

def first(pattern):
    h = sorted(glob.glob(os.path.join(root, pattern)))
    return os.path.relpath(h[0], root).replace(os.sep, '/') if h else None


# ---------- registry ----------
REG = '01_Knowledge_Base/Stores/_STORES.md'
H1 = '| Code | Name | Role | Locale | Currency | INT | STG | PROD | Test e-mail |'
H2 = '| Code | Payment | Delivery | Design | Admin scope |'
def row1(s):
    return '| %s | %s | %s | %s | %s | %s | %s | %s | %s |' % (
        s['code'], s['name'], 'Reference' if s['code'] == ref else 'Store',
        fill(s['locale'], s['code'] + ' locale'), fill(s['currency'], s['code'] + ' currency'),
        fill(s['int_url'], s['code'] + ' INT URL'), fill(s['stg_url'], s['code'] + ' STG URL'),
        fill(s['prod_url'], s['code'] + ' PROD URL'), fill(s['email'], s['code'] + ' test e-mail'))
def row2(s):
    return '| %s | %s | %s | %s | %s |' % (s['code'], fill(s['payment'], s['code'] + ' payment methods'),
        fill(s['delivery'], s['code'] + ' delivery methods'), fill(s['design'], s['code'] + ' design differences or write "none"'),
        fill(s['scope'], s['code'] + ' admin scope (website / store view)'))

def add_row(text, header, row):
    lines = text.split('\n')
    for i, l in enumerate(lines):
        if l.startswith(header):
            j = i + 2
            while j < len(lines) and lines[j].startswith('|'): j += 1
            lines.insert(j, row)
            return '\n'.join(lines)
    return text + '\n' + row + '\n'


def codes_from(text):
    """store codes = first column of the Stores table only (the shared-admin table also starts with | INT | ...)"""
    out, lines = [], text.split('\n')
    for i, l in enumerate(lines):
        if l.startswith(H1):
            j = i + 2
            while j < len(lines) and lines[j].startswith('|'):
                m = re.match(r'^\| ([A-Z0-9]{2,6}) \|', lines[j])
                if m: out.append(m.group(1))
                j += 1
            break
    return out

reg_path = os.path.join(root, REG)
if os.path.isfile(reg_path):
    t = rd(reg_path)
    have = set(codes_from(t))
    for s in stores:
        if s['code'] in have: continue
        t = add_row(t, H1, row1(s)); t = add_row(t, H2, row2(s))
    all_codes = codes_from(t)
    t = re.sub(r'One codebase, \d+ stores?\.', 'One codebase, %d stores.' % len(all_codes), t, count=1)
    write(REG, t, 'new store rows appended, existing rows untouched')
else:
    shared = ''.join('| %s | %s |\n' % (e, fill(common[k], e + ' admin URL' if e != 'PROD' else 'PROD admin URL or write "none"'))
                     for e, k in (('INT', 'int_admin_url'), ('STG', 'stg_admin_url'), ('PROD', 'prod_admin_url')))
    t = ('# Stores registry\n\n'
         'One codebase, %d stores. Reference store: **%s** (common logic is tested in full there; other stores get smoke plus their store-specific checks).\n'
         'This file is the source of truth for store URLs, e-mails, locale, currency, payment, delivery and design differences. Edit rows here, not in `stores.conf` (used only for the first setup).\n'
         'Test e-mail: `NN` means any number, use a new number for every new test account or order. Never write credentials here.\n\n'
         '## Stores\n\n%s\n|---|---|---|---|---|---|---|---|---|\n%s\n\n'
         '## Store differences\n\n%s\n|---|---|---|---|---|\n%s\n\n'
         '## Shared admin (one codebase)\n\n| Env | Admin URL |\n|---|---|\n%s\n'
         '## Notes\n\n- Details per store: `<CODE>.md` in this folder.\n- Add a store: add a `[store.CODE]` block to `stores.conf` and run `add_stores.py` again.\n'
         % (len(stores), ref, H1, '\n'.join(row1(s) for s in stores), H2, '\n'.join(row2(s) for s in stores), shared))
    write(REG, t, 'store registry')
    all_codes = [s['code'] for s in stores]

for s in stores:
    rel = '01_Knowledge_Base/Stores/%s.md' % s['code']
    if os.path.isfile(os.path.join(root, rel)): continue
    isref = s['code'] == ref
    intro = ('Reference store: all behaviour described in the knowledge base and in test cases without a store tag is verified here first.'
             if isref else 'Only the differences from the reference store (%s) are listed. Anything not listed behaves like the reference store.' % ref)
    t = kit('STORE_file_template.md')
    for k, v in dict(CODE=s['code'], NAME=s['name'], ROLE='reference' if isref else 'store', INTRO=intro,
                     LANGUAGE=fill(s['locale'], s['code'] + ' language and locale'),
                     CURRENCY=fill(s['currency'], s['code'] + ' currency'),
                     PAYMENT=fill(s['payment'], s['code'] + ' payment methods'),
                     DELIVERY=fill(s['delivery'], s['code'] + ' delivery methods'),
                     DESIGN=fill(s['design'], s['code'] + ' design differences or write "none"')).items():
        t = t.replace('{{' + k + '}}', v)
    write(rel, t, 'store details')


# ---------- blocks ----------
def sub(t):
    rows = '\n'.join('| %s | Not run | Not run | |' % c for c in all_codes)
    for k, v in dict(KEY=KEY, PFX=PFX, REF=ref, STORE_CODES=', '.join(all_codes), ROWS=rows).items():
        t = t.replace('{{' + k + '}}', v)
    return t

patch('CLAUDE.md', sub(kit('CLAUDE_block.md')))
patch('README.md', sub('Multi-store: `01_Knowledge_Base/Stores/` holds the store registry (`_STORES.md`) and one file per store. Procedure: skill `{{PFX}}-stores`.\n'
                       'Test depth: reference store full, other stores smoke plus store-specific checks. Result files carry the store code.'))
patch('00_Templates/STATUS_template.md', sub(kit('status_block.md')), anchor='## Files in this folder')
patch('00_Templates/INPUT_Jira_template.md', sub(kit('input_block.md')), anchor='## Description')
# _KB_MAP.md: a Markdown table row, so it is not wrapped in a block comment
kb = os.path.join(root, '01_Knowledge_Base', '_KB_MAP.md')
if os.path.isfile(kb):
    t = rd(kb)
    if 'Stores/_STORES.md' not in t:
        row = '| Stores: URLs, locale, currency, payment, delivery, design differences | `Stores/_STORES.md`, `Stores/<CODE>.md` |'
        ls = t.split('\n'); at = next((i for i, l in enumerate(ls) if l.startswith('| QA standards')), None)
        if at is None: ls.append(row)
        else: ls.insert(at + 1, row)
        write('01_Knowledge_Base/_KB_MAP.md', '\n'.join(ls), 'KB map row')
else: warns.append('missing, skipped: 01_Knowledge_Base/_KB_MAP.md')

for pat, tpl in (('.claude/agents/*-env-runner.md', 'env_runner_block.md'),
                 ('.claude/skills/*-test-cases/SKILL.md', 'test_cases_block.md'),
                 ('.claude/skills/*-delegation/SKILL.md', 'delegation_block.md'),
                 ('.claude/skills/*-task-wrapup/SKILL.md', 'wrapup_block.md')):
    rel = first(pat)
    if rel: patch(rel, sub(kit(tpl)))
    else: warns.append('no file for ' + pat + ' (renamed?) - add the block by hand from addon_kit/' + tpl)

for r in mirrors('.claude/skills/%s-stores/SKILL.md' % PFX):
    if not os.path.isfile(os.path.join(root, r)): write(r, sub(kit('skill_stores_SKILL.md')), 'new skill')

patch('03_TestRail/README.md', sub(kit('testrail_readme_block.md')))
gen = '03_TestRail/_generator/store_coverage.py'
write(gen, kit('store_coverage.py'), 'store coverage report')

# sanity: reference store URL should appear in CLAUDE.md section 5
rs = next(s for s in stores if s['code'] == ref)
if rs['int_url'] and rs['int_url'] not in rd(os.path.join(root, 'CLAUDE.md')):
    warns.append('reference INT URL from stores.conf is not in CLAUDE.md section 5 - check which store that table describes')


# ---------- report ----------
print(('DRY RUN - nothing written\n' if DRY else '') + 'Project: %s (%s, prefix %s)\nStores: %s (reference: %s)\n' % (root, KEY, PFX, ', '.join(all_codes), ref))
print('\n'.join(log) if log else 'No changes - already up to date.')
for w in warns: print('WARNING: ' + w)
if not DRY:
    if os.path.isdir(backup_dir()): print('Backups of changed files: _Archive_old_versions/multistore_addon_' + STAMP)
    gen_failed = False
    if os.path.isfile(os.path.join(root, '03_TestRail', 'Case_Index.tsv')):
        gr = subprocess.run([sys.executable, os.path.join(root, gen)], capture_output=True, text=True)
        print((gr.stdout + gr.stderr).strip())
        if gr.returncode != 0:
            gen_failed = True
            print('ERROR: store_coverage.py failed (exit %d) - Store_Coverage.md was NOT updated.' % gr.returncode)
    n = sum(rd(p).count('@@FILL') for p in glob.glob(os.path.join(root, '01_Knowledge_Base', 'Stores', '*.md')))
    print('\nUnfilled values in Stores/*.md: %d (each is marked, check_setup.sh lists them).' % n)
    if os.path.isfile(os.path.join(root, 'check_setup.sh')):
        r = subprocess.run(['bash', 'check_setup.sh', '--quiet'], cwd=root, capture_output=True, text=True)
        out = (r.stdout + r.stderr).strip().split('\n')
        print('check_setup.sh: ' + ('OK' if r.returncode == 0 else 'reports problems (first lines):\n  ' + '\n  '.join(out[:8])))
    if gen_failed: sys.exit(1)
