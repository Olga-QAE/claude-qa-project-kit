---
name: prj-task-wrapup
description: "PRJ QA: use at the end of any work on a PRJ task (run, retest, bug, comment, answer, status change) and when creating a task folder or new file — naming, locations, STATUS.md and _TASKS_INDEX.md updates."
---
# PRJ — where files go and how to close a work step

All file content and names in English. Deleting, renaming or moving existing files and editing `01_Knowledge_Base/` — ask the user first.

## 1. Where new work goes
| New thing | Location | Name |
|---|---|---|
| Work on a ticket | `02_Tasks/PRJ-XXX_<Short_Name>/` | `INPUT_Jira.md`, `INPUT_Confluence_<page>.md`, `PRJ-XXX_<Topic>_<Checklist\|Test_Cases>.xlsx`, `PRJ-XXX_TestRail_New.csv`, `PRJ-XXX_TestRail_Update.csv`, `BUG_PRJ-XXX_<Short_Title>.md`, `COMMENT_PRJ-XXX_QA_<DD-MM>.md`, `RUN_PRJ-XXX_<ENV>_<DD-MM>.md` |
| Screenshots | `02_Tasks/PRJ-XXX_*/screenshots/` | `PRJ-XXX_<case>_<what>.png` |
| Bug / research not tied to a ticket | `01_Knowledge_Base/<Area>/` or a feature folder | `BUG_<Short_Title>.md`, `RESEARCH_<Topic>.md` |
| New / updated spec text | `01_Knowledge_Base/<Area>/` as a separate `.md` (ask first) | row in `_KB_MAP.md` + `Source_Index.md` |
| Older version of a file | `_Archive_old_versions/<Area>/` | never keep `_1`, ` 2`, `backup` copies next to the current file (exception: run logs of the same day are history, `_2`, `_3`) |
| Scratch files | outside the project folder, or delete when done | — |
Drafts stay local — nothing is posted to Jira / TestRail / Confluence by Claude.
One topic = one current file. After creating a new folder or KB file, update `README.md`.

## 2. New task
Triggered when the user's message has a ticket key + Jira text (description, acceptance criteria, last 5 comments) or says "new task". The user never copies files — do all of it:
1. Create `02_Tasks/PRJ-XXX_<Short_Name>/`.
2. Write the user's pasted text to `INPUT_Jira.md` in the layout of `00_Templates/INPUT_Jira_template.md` (meaning unchanged; unknown fields = `unknown`; Jira status / fix version / build taken from the comments if stated).
3. Copy `00_Templates/STATUS_template.md` → `STATUS.md` and fill key, name, status `Not started`, last update.
4. Add one line to `02_Tasks/_TASKS_INDEX.md` (keep the column layout).
5. Reply with one line listing the created files, then continue with the requested stage.
If the text is missing — ask the user to paste it in the chat (not to create files).

## 3. End of any work on a task (mandatory) — also the meaning of "Close stage"
1. `STATUS.md` → overwrite **Current snapshot** (status, counts, open bugs, questions, next steps, last update).
2. `STATUS.md` → add a new dated entry **on top of History**: `### DD.MM.YYYY — ENV — <what happened>`. Append only; a correction is a new entry.
   If History has more than 3 entries, move the oldest **unchanged** to `STATUS_HISTORY.md` (newest on top; heading `# PRJ-XXX — History archive`)
   and keep the line ``Older entries: `STATUS_HISTORY.md`.`` under the History heading.
3. `02_Tasks/_TASKS_INDEX.md` → update only this task's line.
Token rule: targeted edits only. Find the index line with `grep -n "PRJ-XXX" 02_Tasks/_TASKS_INDEX.md`; read `STATUS.md` only up to `## History` plus the first entry.
Do these edits in the main session; delegate to `prj-housekeeper` only when the main session runs on Opus or several tasks need updating.

Result counts for a run are taken after the latest `## Evidence audit` section of the run log, not from the old per-case lines.

## 4. After "Close stage" — suggest the next chat
After the wrap-up print: what was done, open items, and the ready start text of the next stage
(1 → 2: "PRJ-XXX — run the checklist on INT via PRJ env-runner, smoke first. Data: …"; 2 → 3: "PRJ-XXX — run on STG the checklist tested on INT with data from the RUN log, verify fixes of open bugs, prepare the QA comment").
Record the stage in the History entry (`Stage 1 / 2 / 3`).
