---
name: prj-review-cases
description: "PRJ QA: use after test cases or a checklist are drafted and before they are run or imported — independent review against the acceptance criteria, evidence rules and TestRail coverage; reports gaps and weak expected results."
---
# PRJ — review of drafted test cases / checklist

Goal: catch weak or missing cases **before** the run. The reviewer judges the draft, not the author. Best done in a fresh chat or by `prj-risk-analyst`, so the review does not grade its own work. Read-only: findings go to a local file.

## Inputs (read only these)
- The draft: `02_Tasks/PRJ-XXX_*/PRJ-XXX_<Topic>_Test_Cases.xlsx` or `..._Checklist.xlsx` — only the needed sheet and columns.
- `INPUT_Jira.md` (acceptance criteria and comments), `REVIEW_PRJ-XXX_Requirements.md` if it exists (answers and assumptions).
- `PRJ-XXX_TestRail_New.csv` / `_Update.csv` and `03_TestRail/Coverage_Map.md` (grep by area) when cases are marked Reuse / Update / New.
- Formats: `01_Knowledge_Base/QA_Standards/QA_Artifacts_Bug_Report_Test_Case_Checklists.md`.

## Rules (each finding cites one)
| Rule | Check |
|---|---|
| C1 Coverage | Every acceptance criterion and every relevant Jira comment has at least one case; list uncovered ones |
| C2 Observable result | Expected is a value, text, status or number, not "works correctly" / "is displayed" |
| C3 Reproducible | Preconditions, test data, environment and user type are enough for someone else to run the case without asking |
| C4 Independent | A case does not rely on another case having run first, unless the dependency is written in Preconditions |
| C5 Negative and boundary | Invalid input, empty, limits, repeated action, cancel / back, guest vs logged in where the ticket allows them |
| C6 Not just "record exists" | Integrations check lines, prices, discounts, taxes, shipping, statuses, duplicates and downstream documents |
| C7 Regression | Critical flows touched by the change have a case (CLAUDE.md section 4) |
| C8 Traceability | Each expected result names its source (criterion, KB file, comment) or is marked as an assumption / open question |
| C9 TestRail | Reuse / Update / New is justified with section + title; no near-duplicates; CSV rows match the case text and import columns |

## False-pass test (the most useful part)
For each Blocker or Major gap, write one **concrete wrong behaviour that would still pass the case as written** (e.g. "the discount is shown in the summary but the order total is not reduced"). If you cannot find one, the case is probably fine.

## Output: `REVIEW_PRJ-XXX_Cases.md`
1. **Verdict** — `Approve` / `Approve after fixes` / `Rework`, with counts per severity.
2. **Findings** — `F1 · <rule> · Blocker | Major | Minor`, `Where:` (case ID or sheet row), `Problem:`, `False pass:` (when relevant), `Fix:` (one concrete change).
3. **Coverage table** — criterion → case IDs → `Covered` / `Partly` / `Missing`.
4. **Not reviewed** — what was skipped and why (for example no ticket comments pasted).

Severity: **Blocker** = a defect in the feature would pass or the case cannot be run; **Major** = weak check or missing negative / regression case; **Minor** = wording.

## After the file
- Do not edit the draft yourself. Print the verdict, the top 5 fixes and ask whether to apply them (skill `prj-test-cases` / agent `prj-qa-writer` applies them).
- After fixes, update `STATUS.md` (targeted edit) and the New / Update files if rows changed.
- Max 12 findings; merge similar ones; extra items go in one line each under "Also noticed".

Example of input and result: `examples/input.md`, `examples/output.md`.
