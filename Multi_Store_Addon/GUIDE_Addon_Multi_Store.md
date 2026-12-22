# Add-on: several stores in one QA project folder

Supplement to `GUIDE_Setting_Up_a_QA_Claude_Project.md`. The main guide was written for one store. This add-on upgrades an **already created** project folder to several stores of **one codebase** (one Jira project, one TestRail project, shared admin) with one command and one small config file. The main guide and `starter_kit/` are not changed.

---

## 1. The idea

| Principle | Meaning |
|---|---|
| **Reference store + deltas** | Common logic is tested in full on one reference store. Other stores get smoke plus their store-specific checks. Knowledge is described once, store files hold only differences |
| **Registry** | `01_Knowledge_Base/Stores/_STORES.md` is the only place with store URLs, test e-mails, locale, currency, payment, delivery and design differences. Claude never asks you for them again |
| **Result = store x environment** | A Pass on one store is never copied to another. `STATUS.md` gets a matrix (store x INT / STG) |
| **Store tag** | `[CODE]` in test case titles, bug titles and run-log names. No tag in TestRail = Common case |
| **Minimal manual work** | You fill `stores.conf` once. Claude decides Affected stores from the Jira text, runs per store and fills the matrix |

## 2. Quick start (10 minutes)

1. Copy `stores.conf.example` to `stores.conf` and fill it (section 3). Unknown values can stay empty.
2. Check what will change (nothing is written):
   ```bash
   python3 add_stores.py ~/Documents/Claude/MYPROJ --dry-run
   ```
3. Apply:
   ```bash
   python3 add_stores.py ~/Documents/Claude/MYPROJ
   ```
   Needs Python 3.8+ and no extra packages. The project must have been created by `init_project.sh` (`CLAUDE.md` and `.claude/setup.info` exist).
4. Fix what the script reports: every empty value is a visible marker (two at-signs + `FILL: ...`) in `Stores/*.md`. `bash check_setup.sh` lists them with file and line. Repeat until `SETUP OK`.
5. Reload the skills in your Claude app if you installed them by zip (main guide, section 5.3): the new skill `<prefix>-stores` and the changed ones. In Claude Code nothing to do.
6. Smoke test (section 9).

## 3. stores.conf

One `[store.CODE]` block per store, plus `[common]` for the shared admin URLs.

| Key | Example | Used for |
|---|---|---|
| block name `[store.CODE]` | `[store.FI]` | CODE = 2-6 capital letters or digits. Becomes the tag `[FI]` |
| `reference` | `yes` | Exactly one store. The others omit the key |
| `name`, `locale`, `currency` | `Store One`, `fi-FI`, `EUR` | Registry and store file |
| `int_url`, `stg_url`, `prod_url` | `https://...` | Registry. Several URLs: comma separated |
| `test_email` | `qa+s1NN@example.com` | `NN` = any number, a new one for every new account or order |
| `payment`, `delivery`, `design` | `card, invoice` / `courier` / `own footer links` | Store differences table and the store file |
| `admin_scope` | `Website / Store View name` | Which scope to select in the admin for this store |
| `[common] *_admin_url` | `https://int-admin...` | One admin for all stores |

Rules: one short line per value; do not paste tables; no credentials. `stores.conf` is only a bootstrap. After the first run the registry is the source of truth: edit it there.

## 4. What the script changes

Every change is idempotent: managed text sits between `<!-- MULTISTORE:BEGIN -->` and `<!-- MULTISTORE:END -->` and is refreshed on every run. Everything else in the files is untouched. Changed files are copied first to `_Archive_old_versions/multistore_addon_<time>/` (Claude may not read that folder). `.claude/` and `00_Templates/Claude_Setup/` are patched identically, so the sync check stays green.

| File | Change |
|---|---|
| `01_Knowledge_Base/Stores/_STORES.md` | New. Stores table, differences table, shared admin. Existing rows are never overwritten, new stores are appended |
| `01_Knowledge_Base/Stores/<CODE>.md` | New, one per store. Differences from the reference store; created once |
| `.claude/skills/<prefix>-stores/SKILL.md` | New skill: decide Affected stores, test depth, store-specific checklist, run and report per store. Created once, never overwritten |
| `CLAUDE.md` | Section 7 "Stores": rules and one routing row |
| `README.md`, `01_Knowledge_Base/_KB_MAP.md` | One line / one row pointing to the registry |
| `00_Templates/STATUS_template.md` | `Stores` block: Affected stores + matrix (store x INT / STG) for new tasks |
| `00_Templates/INPUT_Jira_template.md` | Field `Affected stores` for new tasks |
| `.claude/agents/<prefix>-env-runner.md` | Store parameter: URL, e-mail, locale and currency from the registry, one store per run, store in the log name |
| skills `test-cases`, `delegation`, `task-wrapup` | Short multi-store block each (Common / Store-specific cases, one run per store, names and index line) |
| `03_TestRail/README.md`, `_generator/store_coverage.py` | Tag convention; script that writes `Store_Coverage.md` (cases per store and section) |

Existing task folders are not modified; they keep working. New tasks use the new templates.

## 5. Working rules

### 5.1 Test depth
| Change | Reference store | Other affected stores |
|---|---|---|
| Common logic (cart, checkout flow, account, search, admin logic) | Full | Smoke + one store-specific sanity check |
| Store-specific area changed for store X | Full on X | Smoke only if shared code is also touched |
| Admin / config (scope) | Value in the correct scope | The same check per store |
| Layout / design | Full, all breakpoints of the task | Stores with a design difference in their store file |

### 5.2 Store-specific areas (always checked on every affected store)
Language and texts (no raw keys, e-mails in the store language) · currency (symbol, separators, rounding, VAT, totals, invoice) · payment (methods per store, return from provider, cancel / failure) · delivery (methods, prices, free-shipping threshold, dates) · design differences from the store file.

### 5.3 Run order
Reference store first. Reference smoke fails: stop, do not start other stores (shared logic is suspect). Smoke fails on another store: that store is `Blocked`, the rest continue. Accounts and orders are never shared between stores.

### 5.4 Reporting
- `STATUS.md` matrix: Pass / Fail / Blocked / Not run / N/A for every store x environment.
- Bug title `[CODE]` if one store, `[ALL]` otherwise; a bug on one store is checked on the others (`Reproduces on:`).
- QA comment and Done / release decision are per store. One failing store does not downgrade the others.
- File names: `RUN_<ticket>_<ENV>_<STORE>_<DD-MM>.md`, `BUG_<ticket>_<STORE>_<Short_Title>.md`, `COMMENT_<ticket>_QA_<STORE>_<DD-MM>.md`.

## 6. Test cases and TestRail

- Common case: one case, `{STORE}` in Test Data, plus a `Store variants` table (Store | Test Data | Expected difference).
- Store-specific case: separate case with `[CODE]` in the title, e.g. `[PROJ-123-01][SE] Cart total in SEK`.
- The cases file gets a `Store` column (Common or code). The TestRail New / Update files keep the tag, so TestRail needs no new fields and no new project.
- Existing TestRail cases without a tag stay Common. Tag a case only when it is really store-specific. After a re-export: `build_index.py`, then `python3 _generator/store_coverage.py`. A store with no store-specific cases is flagged in `Store_Coverage.md` as a possible gap.

## 7. Everyday prompts (what you write)

| You write | What happens |
|---|---|
| `PROJ-123 Short_Name` + Jira text | As before. Claude fills `Affected stores` from the text (names, domains, languages, currencies, payment / delivery mentions; shared code = all stores) and states the reason. You answer only if it asks |
| `Run the checklist on INT` | One `env-runner` call per store x env, reference store first |
| `Run on STG for S2 only` | One store, data from the registry |
| `Is PROJ-123 ready for release?` | PASS / FAIL / CONDITIONAL PASS per store |
| `Add store S4` | You add a `[store.S4]` block and rerun `add_stores.py` (section 8) |

## 8. Adding a store later

Add a `[store.CODE]` block to `stores.conf` (the old blocks can stay) and run `python3 add_stores.py <project>` again. The registry gets new rows, `Stores/<CODE>.md` is created, CLAUDE.md block, STATUS and INPUT templates know the new code. Old rows and old files are not touched. Fill the new markers and run `bash check_setup.sh`.

## 9. Check that it works

- [ ] `python3 add_stores.py <project> --dry-run` shows the expected files; the second real run prints `No changes - already up to date`.
- [ ] `bash check_setup.sh` prints `SETUP OK` (no markers left in `Stores/`, no out-of-sync warnings).
- [ ] New chat: *"Which files would you open for a task that changes the delivery price on one store?"* → expects `Stores/_STORES.md`, that store's file, skill `<prefix>-stores`; not the whole KB.
- [ ] New chat: a fake ticket with Jira text → `INPUT_Jira.md` has `Affected stores` with a reason; `STATUS.md` has the matrix.
- [ ] *"Run the checklist on STG"* → separate runs per store, logs with the store code, matrix filled.

## 10. Common problems

| Symptom | Cause / fix |
|---|---|
| `ERROR: this does not look like a project made by init_project.sh` | Wrong folder, or the project was created manually. Create `.claude/setup.info` with `KEY=...` and `PREFIX=...` |
| `WARNING: no file for ... (renamed?)` | An agent or skill was renamed. Copy the block from `addon_kit/` into it by hand |
| `WARNING: reference INT URL ... not in CLAUDE.md` | Section 5 of CLAUDE.md describes another store than the one marked `reference = yes` |
| Claude asks for a store URL | A registry value is an unfilled marker. Fill it in `_STORES.md` |
| Claude tests all stores in full | `CLAUDE.md` block missing or the skill `<prefix>-stores` is not installed in the app (main guide, 5.3) |
| `Store_Coverage.md` shows all cases as Common | No tags yet. Tag only the store-specific cases (section 6) |
| Wrong values after the first run | Edit `_STORES.md` / `Stores/<CODE>.md` directly. A rerun never overwrites existing rows |

## 11. Undo

Restore the files from `_Archive_old_versions/multistore_addon_<time>/` and delete the new files (`Stores/`, skill `<prefix>-stores`, `03_TestRail/_generator/store_coverage.py`, `Store_Coverage.md`). Or just remove the text between `MULTISTORE:BEGIN` and `MULTISTORE:END` in the patched files.
