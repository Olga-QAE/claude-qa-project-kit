---
name: project-token-optimization
description: "Use when tidying an existing QA project folder (CLAUDE.md, skills, subagents, MCP setup) to cut token usage per session: audit, slim CLAUDE.md, move occasional rules to skills, add a browser-run subagent."
---

# Tidying a project folder to save tokens

Brings an existing project folder (made by hand or by an older version of this kit) to the same layout as `starter_kit/`: a short `CLAUDE.md`, long procedures in skills, a subagent for browser runs.

Talk to the user in their language. Write the project files in the language that the project's `CLAUDE.md` defines (usually English).

## Permissions (strict)

- Read only until the user confirms a concrete list of changes. First produce drafts in the working directory and send them to the user, then ask "May I write these files?" with the file list.
- Never delete old versions of `CLAUDE.md` or `README.md`: move them into the project's archive folder with a date in the name.
- Changes to the knowledge base and to the MCP configuration need a separate confirmation.
- Do not open MCP client config files (for example `claude_desktop_config.json`): they contain access tokens. Give the user a snippet to paste instead.

## 1. Measure where tokens go

Ask for the usage breakdown of a typical session (skill `explain-usage`) or get it from the user. A typical picture: instructions ~60% (re-read on every one of 100+ steps), browser ~20% (screenshots), files ~12%, conversation ~8%.

Conclusions that held up in practice:
- Delegating the *writing* of documents to another tool saves only a few percent. Not worth it.
- Unused tools are deferred (only the name sits in context), so switching them off gains little.
- The real levers: size of `CLAUDE.md`, number of steps, browser runs done in the main session.

## 2. Audit the folder (read only)

1. List the project root (large output: filter with a script, do not read it whole).
2. Read `CLAUDE.md`, `AGENTS.md`, `README.md`, `.claude/settings.json`, `.claude/agents/*`, the status / index templates.
3. Count the size of every `## ` section of `CLAUDE.md` (characters) and decide for each: needed on every step, or only sometimes.
4. Find duplicates between `CLAUDE.md`, `README` and the standards files.
5. Show the user a table "section -> characters -> needed always?" and an honest estimate of the effect.

## 3. Target structure

**`CLAUDE.md` (target 5-7 thousand characters)**: only what is needed always:
- project, role, language;
- permissions (read-only for integrations);
- minimal order for starting a task;
- routing table "request type -> which file to open / which skill -> which model";
- a "do not read" list;
- non-negotiable quality rules (field lists live in the standards files);
- environments;
- token-saving rules (section 4).

**Skills (loaded only when needed)**: long procedures such as writing test cases, closing work on a task (where files go, STATUS / index updates), delegation (models and roles). The skill name starts with the project prefix (`acme-`), and the description starts with the project name so the skill does not fire in other projects. Propose skills with `propose_skills` (max 3 at a time). The ready-made `prj-*` skills in `starter_kit/.claude/skills/` are the model.

**Reference data** (knowledge-base map, Confluence index) goes into a separate file (`_KB_MAP.md`) that `CLAUDE.md` links with one line, not into a skill.

**`README`**: only the folder map. Naming rules are linked to the skill.

**Browser subagent** (`<prefix>-env-runner`, Sonnet): receives a checklist, environment and test data; reads pages as text, takes screenshots only for visual checks and Fail evidence; groups actions into `browser_batch`; writes the full log to `RUN_<TASK>_<ENV>_<DD-MM>.md`; answers in 20 lines or fewer. Threshold: more than about 10 browser actions go to the subagent. Model: `starter_kit/.claude/agents/prj-env-runner.md`.

## 4. Token-saving rules for `CLAUDE.md`

1. Jira / Confluence: the current description / page body and the last 5 comments; older agreed decisions are kept in `STATUS.md`; no change history.
2. Browser: do not load the full DOM; use `find` / text / JS; screenshots only for visuals; `browser_batch`; from console and Network only 4xx/5xx; long runs go to the subagent.
3. Large JSON / tables go to a file, only the summary to the chat.
4. `grep -n` / line ranges instead of whole files.
5. STATUS / index: targeted edits, not rewrites.
6. Split work into sessions (analysis -> testing -> report), connected through files.

## 5. Writing to the folder (after consent)

1. Create the archive folder and `mv` the old `CLAUDE.md` / `README` into it with the date (no deletion needed).
2. Write the new files.
3. Copy `.claude/agents/` and `.claude/skills/` from the kit templates, replacing the `prj` prefix and the `@@...@@` markers with the project's values (`init_project.sh` does this for a new project).
4. Check with `ls` / `wc -c` that everything is in place and verify that no rule from the old `CLAUDE.md` was lost.

## 6. MCP servers (advice to the user, who applies it)

- Do NOT remove the needed servers (Jira / Confluence, TestRail): they hold the access tokens.
- For a Jira / Confluence server: add the read-only switch to its `env` if the server supports one (check the variable name in the README of the version in use). Leave the tokens alone. Restricting the enabled tools gains little and risks cutting something needed.
- A duplicate browser server (for example a dev-tools server next to Claude in Chrome) can be removed. JSON has no comments: make a copy of the config first, then remove the block (watch the commas), then restart the client.

## 7. Wrap-up

Report briefly: what was written and where, where the archive is, how many characters before / after. Suggest running `explain-usage` after the next working session and comparing the "instructions" and "browser" shares.
