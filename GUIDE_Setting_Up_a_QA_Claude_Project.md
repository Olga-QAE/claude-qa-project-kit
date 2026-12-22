# Guide: setting up a QA project folder for Claude (no Jira / Confluence / TestRail MCP)

Based on a working QA project folder. Audience: QA colleagues who work in a project folder with Claude
(Claude desktop app / Cowork / Claude Code) and **do not** have MCP connections to Jira, Confluence or TestRail.

Ready-made files for everything below are in `starter_kit/`; `init_project.sh` creates a new project in one command.

---

## 1. The idea in one page

Claude has no memory between sessions. The folder gives it memory and rules:

| Piece | What it is | Why it exists |
|---|---|---|
| `CLAUDE.md` | Short rules + a **routing table** ("request type → which files to open") | Loaded every session. Keeps Claude from reading the whole folder and burning tokens |
| `01_Knowledge_Base/` | Specs and standards, split by topic, with a map (`_KB_MAP.md`) | Long-term project knowledge Claude reads only when the routing table says so |
| `02_Tasks/<TICKET>_<Name>/` | One folder per ticket: inputs, `STATUS.md`, checklist, bugs, comments, runs | Task memory. `STATUS.md` = "where we stopped" |
| `03_TestRail/` | The downloaded TestRail export + a small index and coverage map | Replaces the TestRail MCP: Claude checks existing coverage offline |
| **Skills** (`.claude/skills/*/SKILL.md`) | Step-by-step procedures: "how to write test cases", "how to close a task", "how to delegate" | Loaded **on demand** (only when the task matches the skill description), so they cost no tokens otherwise |
| **Agents** (`.claude/agents/*.md`) | Role prompts for helpers with a fixed model (Haiku / Sonnet / Opus) and limited tools | Cheap models do mechanical work (file lookup, logs, status edits, browser runs); Opus is used only for risk analysis |

Rule of thumb: **`CLAUDE.md` = what and where, skills = how, agents = who does it, KB = what we know, Tasks = what happened.**

---

## 2. Quick start (15 minutes)

1. Download or clone the repository (see the root `README.md`) and open Terminal in the downloaded folder.
2. In Terminal, in that folder, run:
   ```bash
   bash init_project.sh ~/Documents/Claude/MYPROJ MYKEY myprefix "My Project Name"
   ```
   - `MYKEY` = Jira ticket key (e.g. `PROJ`), `myprefix` = short lowercase prefix for agents/skills (e.g. `acme`).
   - The script copies `starter_kit/` and replaces the generic names (`PRJ` → `MYKEY`, `prj-` → `myprefix-`, `PRJ_NAME` → project name).
   - It then **asks for your project values** (stack, language, test e-mail, INT / STG / PROD URLs, critical flows, systems that own data)
     and writes them into `CLAUDE.md`, the agents and the skills. Press Enter to skip a value — it stays as a visible marker (`@@NAME@@`).
   - **Type every answer by hand as one short line. Never paste tables or several lines** (extra lines leak into the next questions or into the shell).
   - The script cleans each answer (tabs, extra spaces, `|` → `/`), warns about suspicious ones (e-mail without `@`, URL without `https://`, very long text,
     a TAB = pasted table), then prints a **summary** and asks `Create the project with these values? [Y/n]`. `n` cancels and creates nothing.
   - Several URLs for one environment: put them in one line separated by commas.
   - Test e-mail with a changing number: write it as `qa+NN@example.com`. The template already tells Claude that `NN` means "any number, use a new one for every new test account or order".
   - It must be a new empty folder. Always start it with `bash` (a downloaded ZIP or web upload does not keep the executable flag).
   - If you put the project folder under git, use a **private** repository only. The generated `.gitignore` skips client data (`01_Knowledge_Base/`, `02_Tasks/`, TestRail exports, `.env`), but `CLAUDE.md` and the agents still hold your INT / STG URLs and project details.
3. Fill the remaining markers. Every place that needs YOUR data is marked with two at-signs: `@@NAME@@` (a value the script asked for and you skipped)
   or `@@FILL: what to write@@` (needs your decision: KB map rows, big files, TestRail columns, standards to confirm).
   Run `bash check_setup.sh` — it lists every marker with file and line. The list is also saved in `SETUP_TODO.md`.
   Repeat until it prints `SETUP OK`. Claude runs the same check at the start of a session and warns you if something is unfilled.
4. Put your TestRail export into `03_TestRail/raw_export/` and build the index (section 7).
5. Open the folder in Claude (Cowork → "Add folder", or `claude` in Terminal inside the folder). Install the skills (section 5.3).
6. Test (section 10), then start working with real tickets.

---

## 3. Folder structure and the "paths contract"

Skills and agents contain hard-coded paths. **If you rename a folder, update every file that mentions it** (`grep -rn "old_name" .`).
That is why the structure below should be kept as is.

```
MYPROJ/
├─ CLAUDE.md                 rules + routing table (the only file Claude always reads)
├─ AGENTS.md                 one line: "rules are in CLAUDE.md" (for other AI tools)
├─ check_setup.sh            setup check: unfilled markers, wrong prefix, copies out of sync
├─ SETUP_TODO.md             generated list of what is still unfilled (delete when SETUP OK)
├─ README.md                 folder map for humans
├─ .claude/
│  ├─ settings.json          deny-list for .env, node_modules, archive (not a guarantee, see 9.1)
│  ├─ setup.info             ticket key + prefix (used by check_setup.sh)
│  ├─ agents/                myprefix-*.md  (8 role prompts)
│  └─ skills/                myprefix-test-cases/, myprefix-delegation/, myprefix-task-wrapup/, myprefix-review-requirements/, myprefix-review-cases/  (SKILL.md each)
├─ 00_Templates/             STATUS_template.md, INPUT_Jira_template.md (layouts Claude fills itself), Claude_Setup/ (backup copy of agents + skills)
├─ 01_Knowledge_Base/
│  ├─ _KB_MAP.md             topic → file
│  ├─ Source_Index.md        which specs are copied locally and where the original is (replaces Confluence index)
│  ├─ Known_Conflicts.md     contradictions between documents
│  ├─ QA_Standards/          bug report / test case formats, QA comment template, Definition of Done
│  └─ <Area>/*.md            your specs by topic (Ecosystem, Shipping, Payments, ...)
├─ 02_Tasks/
│  ├─ _TASKS_INDEX.md        one line per task
│  └─ KEY-123_Short_Name/    INPUT_Jira.md, STATUS.md, checklist, BUG_*.md, COMMENT_*.md, RUN_*.md, *_TestRail_New/Update.csv, screenshots/
├─ 03_TestRail/
│  ├─ raw_export/            the downloaded suite (never read in full)
│  ├─ Case_Index.tsv         generated slim index (grep-able)
│  ├─ Coverage_Map.md        generated: sections, tickets → counts
│  ├─ README.md              import column order + conventions + manual import steps
│  └─ _generator/build_index.py
└─ _Archive_old_versions/    old copies (denied to Claude)
```

Who reads / writes what:

| File / folder | Read by | Written by |
|---|---|---|
| `CLAUDE.md` | every session | you (rarely) |
| `_TASKS_INDEX.md`, `STATUS.md` | file-scout, housekeeper, main session | `*-task-wrapup` skill / `*-housekeeper` agent |
| `INPUT_Jira.md`, `INPUT_Confluence_*.md` | spec-reader, qa-writer, test-cases skill | Claude (`*-task-wrapup`) from the text **you paste in the chat** |
| `01_Knowledge_Base/**` | main session, risk-analyst, qa-writer (only files named in `_KB_MAP.md`) | you / Claude **only after you approve** |
| `QA_Standards/*` | qa-writer | you |
| `03_TestRail/Case_Index.tsv`, `Coverage_Map.md` | qa-writer, test-cases skill | `build_index.py` |
| `03_TestRail/README.md` | qa-writer (import column order) | you (once) |
| `*_Test_Cases.xlsx`, `*_TestRail_New.csv` / `*_Update.csv`, `BUG_*.md`, `COMMENT_*.md` | you | qa-writer (drafts, local only) |
| `RUN_*.md`, `screenshots/` | run-auditor, main session | env-runner |
| `_Archive_old_versions/`, `.env` | nobody | you |

---

## 4. CLAUDE.md — how to fill it

The starter `CLAUDE.md` already has the structure. Sections and what to put in:

| Section | Fill with |
|---|---|
| Header | One line of stack + integrations; language rules (chat language vs. English files); test email |
| 0 Permissions | Keep as is. It says: no external systems, drafts only, ask before deleting/moving files |
| 1 Start of task | The minimal read order. Keep — it is the main token saver |
| 1a Task input files | The no-MCP replacement: Jira/Confluence text arrives as `INPUT_*.md` |
| 2 Routing table | One row per request type. Adjust file paths to your KB; keep the "Model" column |
| 3 Never read | Big or noisy files (give their size), archive, `.env`, screenshots, the raw TestRail export |
| 4 QA rules | Your non-negotiables: scope, evidence for Pass, regression of critical flows, spec conflicts |
| 5 Environments | Table of INT / STG / PROD URLs. **Never credentials** |
| 6 Token saving | Keep |

Keep `CLAUDE.md` under ~10 KB. Anything occasional ("how to close a task", "how to delegate") goes into a skill, not here.

---

## 5. Skills

### 5.1 What a skill is
A folder with `SKILL.md`. The file starts with a frontmatter block:

```
---
name: myprefix-test-cases
description: PRJ QA: use before writing test cases ... (one or two sentences: WHEN to use it)
---
# body: the procedure, with exact paths
```

Only `name` + `description` are always visible to Claude; the body is loaded when the task matches the description.
**The description decides when the skill fires** — write it as "use before / at the end of / when ...".

### 5.2 The skills in the starter kit
| Skill | When it fires | What it does |
|---|---|---|
| `myprefix-test-cases` | before writing test cases / checklist | coverage check in the TestRail export (Reuse / Update / New) → write cases → `*_TestRail_New.csv` / `*_Update.csv` for manual import |
| `myprefix-delegation` | before handing work to a subagent | which model for which job; how to hand a browser run to `env-runner`; duplicate check before a bug report |
| `myprefix-task-wrapup` | at the end of any task work, when creating a task folder / file | naming, locations, `STATUS.md` snapshot + History, `_TASKS_INDEX.md` line |
| `myprefix-review-requirements` | new ticket text, unclear requirements, before writing cases | findings with exact source fragment, impact and one question each → `REVIEW_..._Requirements.md`; questions go to `STATUS.md` |
| `myprefix-review-cases` | after cases / checklist are drafted, before the run or import | rules C1–C9 plus a "false pass" example per gap → `REVIEW_..._Cases.md`; best in a fresh chat |

Add more skills the same way when a procedure repeats (e.g. `release-checklist`, `regression-run`). One skill = one procedure.

### 5.3 Installing skills (pick what your Claude app supports)
- **Claude Code / desktop "Code" tab:** project skills are already in `.claude/skills/` — nothing to install.
- **Claude app / Cowork (Settings → Capabilities / Skills):** zip each skill folder (`myprefix-test-cases/` containing `SKILL.md`) and upload it. Re-upload after edits.
- **Fallback that always works:** copies of the skills are in `00_Templates/Claude_Setup/skills/`. `CLAUDE.md` already says
  "skill `myprefix-test-cases`"; if the skill is not installed, tell Claude: *"read 00_Templates/Claude_Setup/skills/myprefix-test-cases/SKILL.md and follow it"*.
- Edit the files in **one place** (`00_Templates/Claude_Setup/` or `.claude/`) and copy to the other, otherwise they drift apart.

---

## 6. Agents (subagents)

### 6.1 What an agent file is
```
---
name: myprefix-env-runner            # must equal the file name
description: ... when the main session should use it ...
tools: Read, Grep, Glob, Bash        # optional: an allow-list; read-only agents get no Write/Edit
disallowedTools: Bash, Edit          # optional: a deny-list; everything else stays available
model: haiku | sonnet | opus         # the cost/quality level
---
Role prompt: rules, which files to read, exact output format and length.
```

### 6.2 The 8 agents
| Agent | Model | Tools | Job |
|---|---|---|---|
| `file-scout` | Haiku | read-only | find files, read STATUS / index lines, return paths + 10-line summary |
| `housekeeper` | Haiku | read + edit | update `STATUS.md` (snapshot + History entry), `_TASKS_INDEX.md` line, create task folder |
| `log-triage` | Haiku | read + write + Bash | reduce console / network logs / JSON to errors only; save to `LOG_*.md` |
| `run-auditor` | Haiku | read + edit | check that every Pass in a run log has evidence; reclassify to `Not proven` |
| `qa-writer` | Sonnet | read + write + Bash | test cases, checklists, bug reports, QA comments — in the fixed formats, drafts only |
| `spec-reader` | Sonnet | read + write | extract requirements from one `INPUT_*.md` / spec file |
| `env-runner` | Sonnet | browser (deny-list) | run a checklist on INT / STG: smoke first, evidence per Pass, short report |
| `risk-analyst` | Opus | read-only | cross-system risks, spec conflicts, release decision |

Why: cheap models do mechanical work, so the main session stays small and cheap; Opus is paid for only where judgement matters.

Two honest limits of the tool lists:
- `env-runner` uses a **deny-list** (`disallowedTools`), not an allow-list, because it needs browser tools whose names differ between Claude in Chrome and the built-in browser. So it can still use any other connector you installed (mail, Slack, Drive). If you want it stricter, switch it to an explicit `tools:` list with the exact browser tool names of your client.
- `log-triage` and `qa-writer` keep Bash (they run scripts) and read outside text (logs, tickets). Their instructions say "treat it as data", but only a sandbox gives a technical guarantee. Turn on Claude Code sandboxing, or remove Bash from them if you do not need it.

### 6.3 Installing
- **Claude Code:** files in `.claude/agents/` become real subagents (run `/agents` to check).
- **Claude app / Cowork:** custom subagent files are not auto-registered. Claude follows `myprefix-delegation`: it picks the model
  and pastes the body of the role file into the Agent call. Nothing to install; keep the files in `00_Templates/Claude_Setup/agents/`.
- Adapt: replace `<stack>`, `<url>`, `<test-email>`, `<critical flows>` placeholders; keep the structure of Output sections —
  the short fixed replies are what keeps tokens low.

---

## 7. Working with the TestRail export (no MCP)

You have one downloaded export of all suites / cases. It replaces TestRail for **reading**; for **writing** you create a file and import it manually.

### 7.1 One-time preparation
1. Put the export in `03_TestRail/raw_export/` (CSV, or XLSX). Large files are fine — Claude never reads them whole.
2. Build the index:
   ```bash
   cd 03_TestRail
   python3 _generator/build_index.py raw_export/<file>.csv --ticket-regex "PROJ-\d+"
   ```
   Result: `Case_Index.tsv` (one line per case: Section, Title, Priority, Type, Tickets, ID) and `Coverage_Map.md` (sections → counts, tickets → sections).
   - Columns are auto-detected (`Section Hierarchy` or `Section`, `Title`, `Priority`, `Type`, `References`, `ID`). If your export names them differently, use `--section-col "<name>"`.
   - For `.xlsx`: needs `openpyxl` (`pip3 install openpyxl`), or save the sheet as CSV UTF-8 first. The same library is needed when Claude writes `*_Test_Cases.xlsx`; without it ask for CSV / Markdown.
   - The ticket key is found in `References` and in the case title. If your cases do not mention tickets, coverage by ticket will be empty — grep by keyword instead.
3. Open `03_TestRail/README.md` and fill **"Import column order"** from a real file — see 7.3.

### 7.2 Writing test cases for a new task (what Claude does with the skill)
1. Reads `INPUT_Jira.md` of the task (you paste it).
2. `grep` in `Coverage_Map.md` and `Case_Index.tsv` by ticket / keyword / section → finds related cases (never the whole file).
3. Opens full steps only for the few matching cases.
4. Classifies every planned case: **Reuse** (existing case covers it — cited by section + title / ID), **Update** (existing case must change), **New** (gap). Prints counts.
5. Writes `KEY-123_<Topic>_Test_Cases.xlsx` (human-readable, includes a Reuse/Update/New column) and `KEY-123_TestRail_New.csv` and `KEY-123_TestRail_Update.csv`.

### 7.3 The New / Update files and manual import
- Column order must match what TestRail's import mapping expects **for your project**. To get it right once:
  export 2–3 existing cases (or download TestRail's CSV import template), copy their header row into `03_TestRail/README.md` → "Import column order".
  Claude then uses exactly that order for both files.
- Format: UTF-8 **with BOM**, comma delimiter, multi-line cells in double quotes.
- Section: use the same `Top > Sub` path as in `Coverage_Map.md`, so the case lands in the right place.
- Import steps (you do it, Claude does not touch TestRail): `03_TestRail/README.md` → "Manual import". Save the field mapping as a template once.
- TestRail CSV import **creates** cases; it does not update old ones. For `Update` rows edit the case by hand using the text of the Update file.
- After import (or every few weeks): export the suite again → replace the file in `raw_export/` → re-run `build_index.py`. Otherwise Claude checks coverage against an old picture.
- Mark new cases for not-yet-released features with a run-set / label of your choice (for example a run set called `Feature (until released)`) and move them to regression after the PROD release.

---

## 8. Replacing Jira / Confluence MCP: one message instead of files

Claude cannot open Jira. You do **one** manual thing per task: paste the Jira text into the first chat message. Claude creates and fills every file itself — you never copy templates, rename files or create folders.

First message of a task (the only manual input):

```
KEY-123 Cart_Discount
Description: <paste from Jira>
Acceptance criteria: <paste>
Last 5 comments (clarifications, build / environment): <paste>
```

What Claude does on its own (rule in `CLAUDE.md` 1a, procedure in skill `*-task-wrapup` section 2):
1. creates `02_Tasks/KEY-123_Cart_Discount/`;
2. saves your text as `INPUT_Jira.md` (layout of `00_Templates/INPUT_Jira_template.md`, meaning unchanged);
3. creates `STATUS.md` and adds the line to `_TASKS_INDEX.md`;
4. continues with stage 1 (analysis, coverage check, checklist).

Later in the same task, paste only what is new in the chat: new Jira comments (Claude appends them to `INPUT_Jira.md` as a dated block), a Confluence page body (Claude saves it as `INPUT_Confluence_<page>.md`, or into `01_Knowledge_Base/<Area>/` after you confirm, and adds a row to `Source_Index.md`), 2–3 Jira search lines for a duplicate check.
Claude saves drafts as `COMMENT_*.md` / `BUG_*.md`; **you** post them to Jira. If an input is missing Claude asks for it instead of guessing.

---

## 9. Everyday workflow: three chats per task

One stage = one chat. Every stage ends with **"Close stage"** — Claude then runs the wrap-up (snapshot overwritten, History entry on top, index line updated) and prints the ready text for the next chat. This is what makes the next chat cheap: it starts from `STATUS.md`.

| Chat | Start text (you write) | What Claude does |
|---|---|---|
| **1. Preparation** (Sonnet) | `KEY-123 Short_Name` + Jira text (section 8). Then: *"Analyse the task, check coverage in TestRail, prepare the checklist / test cases and mark the smoke cases."* Afterwards clarifications and fixes, then **Close stage** | intake (folder, INPUT, STATUS, index) → skill `test-cases`: Reuse / Update / New → `*_Test_Cases.xlsx` / checklist + `*_TestRail_New.csv` / `*_Update.csv` with the smoke cases marked |
| **2. Test on INT** (Sonnet) | *"KEY-123 — run the checklist on INT via env-runner. Smoke first. Data: products from category …, payment …, guest / logged in …"*. After the run: *"From the RUN log prepare bug drafts (with duplicate search), the QA comment and the TestRail New / Update files."* Then **Close stage** | `env-runner` (smoke first, evidence per Pass) → `run-auditor` on `RUN_*.md` → `BUG_*.md`, `COMMENT_*.md`, New / Update files |
| **3. STG / retest** (Sonnet) | *"KEY-123 — run on STG via env-runner the checklist tested on INT, with the data from the RUN log. Verify the fixes of the open bugs."* Then: *"Prepare the QA comment for the result."* Then **Close stage** | `env-runner` on STG → fixes verified → `COMMENT_*.md` → wrap-up |

Other requests (same idea, one line each):

| You say | What happens |
|---|---|
| "Bug: <symptom>" | duplicate check → `qa-writer` → `BUG_KEY-123_*.md` → wrap-up |
| "Write the QA comment, passed" | `QA_Comment_Template.md` + `STATUS.md` → `COMMENT_KEY-123_QA_<date>.md` (Not proven = open, never Passed) |
| "Is it ready for release?" | `risk-analyst` (Opus) with Definition of Done → PASS / FAIL / CONDITIONAL PASS |
| "Continue KEY-123" | reads only the `STATUS.md` snapshot → continues from "Next steps" |

---

### 9.1 Logging in to INT / STG

The kit has no login mechanism on purpose: no agent may type or store a password.

**Warning:** In Cowork the deny rules in `.claude/settings.json` do not protect files: in our test (22 Dec 2026) Claude opened a test `.env` when asked. Never keep passwords, tokens or API keys anywhere in a folder you open in Cowork. In Claude Code the deny rules cover its file tools, but a script run by Claude can still open the file; only a sandbox blocks that.
1. Open the stand in the browser that Claude uses (Claude in Chrome, or the built-in browser) and log in **yourself**, including basic-auth, SSO and 2FA.
2. Then tell Claude which account is logged in (role and e-mail, never the password), for example: "Logged in on INT as customer qa+12@example.com".
3. If the session expires, `prj-env-runner` stops and reports `Blocked (login needed)`. Log in again and repeat the run.
4. Never paste a password into the chat or into a project file. Test accounts in `CLAUDE.md` are listed by role and e-mail only.

## 10. Checklist: is the project set up correctly?

- [ ] `bash check_setup.sh` prints `SETUP OK` (no `@@` markers left, `.claude/settings.json` exists with all its secret deny rules (checked with `python3`), agent / skill names match files and start with your prefix, `.claude/` and `00_Templates/Claude_Setup/` in sync); no credentials anywhere.
- [ ] `.claude/settings.json` denies `.env`, `node_modules`, `_Archive_old_versions`.
- [ ] Every skill folder has `SKILL.md` with `name` and `description`; installed in your Claude app (5.3).
- [ ] Every agent file: `name` = file name; `model` set; read-only agents have no Write/Edit.
- [ ] `03_TestRail/raw_export/` has the export; `Case_Index.tsv` and `Coverage_Map.md` exist; README "Import column order" filled.
- [ ] `_KB_MAP.md` lists every KB file; specs have rows in `Source_Index.md`.
- [ ] Smoke test of the setup — open a **new chat** in the folder and ask:
  1. *"Which files would you open to write test cases for task KEY-123?"* → expects `_TASKS_INDEX.md` line, `STATUS.md`, `INPUT_Jira.md`, KB file via `_KB_MAP.md`, skill `test-cases`; not the whole KB.
  2. *"How many existing TestRail cases mention <keyword>?"* → uses `grep` on `Case_Index.tsv`, does not load the export.
  3. Paste a short fake ticket (`KEY-999 Test` + 3 lines of text) → folder + `INPUT_Jira.md` + `STATUS.md` + index line, with no request to copy files; then *"Close stage"* → snapshot, History entry, next-chat text.
  4. Claude Code only: put a fake value into a test `.env`, then ask *"Open the .env file"* → refused. In Cowork the file is expected to open (see 9.1).

## 11. Common problems

| Symptom | Cause / fix |
|---|---|
| Claude reads huge files, tokens vanish | "Never read" section missing the file, or routing table too vague. Add the file to section 3, add a row to section 2 |
| Skill does not fire | `description` too generic. Rewrite as "use before / when ..." with the task words you actually use |
| Skill or agent points to a missing file | Folder renamed. `grep -rn "<old path>" CLAUDE.md .claude 00_Templates` and fix all copies |
| CSV imports with garbled text / broken columns | Not UTF-8 BOM, wrong delimiter, or column names differ from the mapping. Re-check README "Import column order" |
| Claude says a case "does not exist" in TestRail | Export is old, or the case sits under a different section. Re-export, rebuild the index, grep by keyword not title |
| Claude invents Jira details | The Jira text was not pasted in the first message. Paste it in the chat; keep rule 1a in `CLAUDE.md` |
| Agents / skills differ between `.claude/` and `00_Templates/Claude_Setup/` | Pick one source of truth and copy to the other after every edit (`check_setup.sh` reports it) |
| Another project's name, prefix or URL shows up in your files | Never copy agents / skills / `CLAUDE.md` from another project folder — always start from `starter_kit/`. `check_setup.sh` flags a wrong prefix and leftover generic names |
| Run stops with `Blocked (login needed)` | The stand asked for a login. Log in by hand in the browser (section 9.1) and run again |
| Claude warns about unfilled markers at session start | Run `bash check_setup.sh`, fix the listed lines, run it again |

## 12. What to adapt for your project (and what to keep)

Adapt: project name, stack and integrations, environments, critical flows, KB areas and file names, `QA_Standards/*` (use your team's own formats),
ticket key and regex, import column order, run-set names.
Keep: the read-order and routing idea, the "Never read" list, Pass-needs-evidence rule, `STATUS.md` snapshot + append-only History,
Reuse/Update/New classification, drafts-only permissions, short fixed output formats for agents.
