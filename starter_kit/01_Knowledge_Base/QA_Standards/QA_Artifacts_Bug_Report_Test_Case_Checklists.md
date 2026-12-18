# QA artifacts — formats (replace with your team's standard if you have one)

@@FILL: confirm this standard or replace it with your team's own, then delete this line@@


## Bug report (`BUG_PRJ-XXX_<Short_Title>.md`)
Title · Environment (INT/STG/PROD + build) · Preconditions · Steps (numbered) · Expected · Actual · Severity (Critical/High/Medium/Low) ·
Priority · Reproducibility (Always / Sometimes / Once, with the number of tries, e.g. "3 of 3") · Confidence (Confirmed / Likely / Suspected) ·
Impact · Attachments (paths) · Notes (incl. `Possible duplicates: ...`) · Linked Task.
- **Confidence:** Confirmed = reproduced with evidence; Likely = seen once or from logs, the cause is not proven; Suspected = a hypothesis, say what check would prove it.
- **Expected** names its source (criterion, KB file, comment). If the spec is unclear, write the open question, not a guess.

### Severity matrix (by impact; priority is the team's decision)
| Severity | Impact |
|---|---|
| Critical | Data loss or corruption, wrong money amounts, a critical flow is blocked with no workaround, security issue |
| High | A main function does not work, or a workaround is hard; wrong data reaches a downstream system |
| Medium | A function works partly or only in some cases; a workaround exists |
| Low | Cosmetic, text, layout; no effect on the result of the flow |
Raise severity one level when the defect is in a critical flow (CLAUDE.md section 4); say so in Impact.

## Test case
ID · Title · Preconditions · Test Data · Steps (numbered) · Expected · Postconditions. Priority: Critical / High / Medium / Low.
Expected results are observable values (text, status, number), not "works correctly".

## Checklist
Table: ID · Check · Expected · Result (Pass/Fail/Blocked/Not proven/Not run) · Observed · Evidence · Bug.
First row = smoke case. Two extra blocks under the table:
- **Coverage:** each acceptance criterion → the check IDs that cover it (a criterion with no check is listed as uncovered, not hidden).
- **Open questions:** unanswered questions that affect expected results, each with the check IDs that depend on it.
Review before the run: skill `prj-review-cases`.

## Run log (`RUN_PRJ-XXX_<ENV>_<DD-MM>.md`)
Per case: `### <ID> — <title>` / `Result:` / `Expected:` / `Observed:` / `Evidence:` / `Errors:`.
