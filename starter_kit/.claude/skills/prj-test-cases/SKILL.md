---
name: prj-test-cases
description: "PRJ QA: use before writing test cases or a checklist for a PRJ task or epic — check coverage in the downloaded TestRail export, classify Reuse/Update/New, write the cases and the TestRail New / Update CSV files."
---
# PRJ — test cases and checklists

All files in English. Baseline: the downloaded export in `03_TestRail/raw_export/`, or TestRail itself if CLAUDE.md section 0 lists it as connected (read only).
Nothing is added to TestRail by Claude — the user imports `PRJ-XXX_TestRail_New.csv` and edits the cases listed in `PRJ-XXX_TestRail_Update.csv` by hand.

## 1. Inputs
- `02_Tasks/PRJ-XXX_<Name>/INPUT_Jira.md` (description, acceptance criteria, last 5 comments). Missing → ask the user to paste the Jira text in the chat; save it yourself (skill `prj-task-wrapup`, section 2).
- KB files for the area (`01_Knowledge_Base/_KB_MAP.md`).

## 2. Check existing coverage first (mandatory)
Folder: `03_TestRail/`. If the cases are written by subagent `prj-qa-writer`, skip this section: the subagent does it.
1. `Coverage_Map.md` — do not read whole. Read the top (usage, conventions), then `grep -n -E -i "<PRJ-XXX|keyword|section>"` (-E is needed for `|`).
2. `grep -E -i "<keyword|PRJ-XXX|section>" Case_Index.tsv` (columns: Section, Title, Priority, Type, Tickets, ID). Never load `raw_export/*` in full.
   Open full steps only for the few matches: `python3 _generator/show_case.py raw_export/<file>.csv "<title>"`, or `--id C123` for exactly one ID (a text that equals an ID shows only that case, so `C1` does not also show `C10`; `--id` never searches titles). Never `grep -A`: steps span many lines and would be cut, which gives a false Reuse.
3. Classify each planned case: **Reuse** (cite section + title / ID), **Update** (what changes), **New** (the gap).
   State the counts (Reuse N / Update N / New N).

No baseline (no `Case_Index.tsv` or export, and TestRail is not connected): write `Coverage not checked (no TestRail baseline)` in the reply and `Not checked` in the Reuse/Update/New column. Do not label cases Reuse or New, and create the New CSV only after the user confirms that no existing coverage has to be checked.

## 3. Write the cases
- Format: `01_Knowledge_Base/QA_Standards/QA_Artifacts_Bug_Report_Test_Case_Checklists.md` (test case section only).
- Fields: ID, Title, Preconditions, Test Data, Steps, Expected, Postconditions.
- Content rules:
  - Never verify an integration only by "record exists": check lines, prices, discounts, taxes, shipping, statuses, duplicates, downstream documents.
  - Add regression checks for critical flows touched: @@CRITICAL_FLOWS@@.
  - State which spec each expected result is based on; if specs disagree, add an open question and note it for `Known_Conflicts.md`.
- In-scope cases (acceptance criteria + Jira comments) and "Additional findings / questions" are separate sections.

## 4. Files (task folder `02_Tasks/PRJ-XXX_<Short_Name>/`)
- `PRJ-XXX_<Topic>_Test_Cases.xlsx` (or `_Checklist.xlsx`) — human-readable cases with a Reuse/Update/New column.
- `PRJ-XXX_TestRail_New.csv` (only New) and `PRJ-XXX_TestRail_Update.csv` (only Update; skip an empty file) — UTF-8 with BOM, **exact column order from `03_TestRail/README.md` → "Import column order"**.
  Never import the Update file: CSV import creates duplicates. Update rows: keep the section + title of the existing case and add the existing case ID in References/Notes.
- List in the reply what the user must do: import the New file and apply the Update file by hand (steps in `03_TestRail/README.md`).
After a feature reaches PROD: propose moving its cases from the "feature" run set to regression (a new Update file with the changed field).
When done, run skill `prj-task-wrapup`.
