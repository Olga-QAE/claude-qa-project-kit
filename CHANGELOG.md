# Changelog

All notable changes to this project are listed here, newest first.

## [1.5.8] - 2026-12-30

### Added
- `CLAUDE.md` template: section "Safe file writes" (no scripts in shared `/tmp`, stop on the first error, a copy before each change, one writer for shared files). These are instructions for Claude, not an enforced block.

### Upgrading an existing project
Copy the "Safe file writes" section into your project's `CLAUDE.md` by hand.

## [1.5.7] - 2026-12-22

### Fixed
- `check_setup.sh` reports an environment URL without a host name (for example `https://`) and a missing INT, STG or PROD row in the `CLAUDE.md` table. Keep all three rows and write `none` for an environment you do not have.
- The test-cases skill no longer says that a search for `C1` also shows `C10`.

### Upgrading an existing project
Copy `check_setup.sh` and the test-cases skill (also into `00_Templates/Claude_Setup/`) by hand.

## [1.5.6] - 2026-12-22

### Fixed
- `check_setup.sh` reports an environment URL in `CLAUDE.md` without `http://` / `https://` (write `none` if there is no such environment) and a missing `00_Templates/Claude_Setup` folder.
- Without a TestRail baseline, coverage is reported as not checked instead of classifying cases.
- `STATUS.md` counts `Not proven`; the evidence audit overrides the old per-case results.
- A second run on the same day no longer uses the name of an existing run log.
- A screenshot path without an observed value is `Not proven`.

### Upgrading an existing project
Agents, skills, `CLAUDE.md`, the STATUS template and `check_setup.sh` are not updated automatically: copy the changes by hand.

## [1.5.5] - 2026-12-22

### Security
- Documentation and the `CLAUDE.md` template no longer suggest that a `.env` in the project folder is protected. In a Cowork test Claude opened a test `.env` when asked, although the deny rule was in `.claude/settings.json`: keep no secrets in folders opened in Cowork. Existing projects: remove secrets from the folder.

## [1.5.4] - 2026-12-22

### Security
- `check_setup.sh` fails when `python3` is missing or does not run (it printed `SETUP OK` without checking `.claude/settings.json`).
- It now requires every secret deny rule exactly (`.env`, `.env.*`, `.mcp.json`, `claude_desktop_config.json`); before, any rule containing `.env` was enough, for example `Write(./.env)`. A project with an edited or old `settings.json` may now be reported: copy the missing rules it lists.

### Fixed
- `.gitattributes` keeps LF line endings, so a Git for Windows clone (`core.autocrlf=true`) no longer breaks `init_project.sh`.

### Added
- Tests for both fixes (37 in total).

## [1.5.3] - 2026-12-22

### Fixed
- `show_case.py`: a search for `C1` no longer also shows `C10` and `C11`. A text that equals an ID exactly shows only that case, and the new `--id C123` option matches the ID exactly. The skill and the generated coverage map explain it.

### Added
- Tests for exact ID search and for `.xlsx` exports (index builder and `show_case.py`; skipped where `openpyxl` is not installed). 32 tests in total.

## [1.5.2] - 2026-12-22

### Fixed
- `check_setup.sh` no longer prints `SETUP OK` when `.claude/settings.json` is missing, unreadable or has no deny rule for `.env` files.
- TestRail index: the default ticket pattern accepts `_` in the project key (`QA_TEST-123` was stored as `TEST-123`), matching what `init_project.sh` allows.
- Multi-store add-on: if the reference store of an earlier run is missing from the new `stores.conf`, the script now stops with a clear message before writing anything (it crashed with `StopIteration` at the end, also with `--dry-run`).

### Security
- The repository's own `.gitignore` also excludes `.env.*`, `.mcp.json`, `claude_desktop_config.json`, `.claude/settings.local.json` and `*.har`.

### Known limits
- `check_setup.sh` may flag a project name that itself contains the words `PRJ` or `prj-` as template leftovers.

### Added
- Tests for each fix (27 in total).

## [1.5.1] - 2026-12-22

### Security
- `prj-env-runner`: PROD is allowed only when the request quotes the user's own words from the chat (the caller's say-so is not enough); a login page, 401 or 403 stops the run as `Blocked (login needed)`.
- Generated `.gitignore` also skips `01_Knowledge_Base/`; README, GUIDE and the end of `init_project.sh` say to keep the project folder in a private repository only (`CLAUDE.md` and the agents hold project URLs).
- MCP add-on README: tool names depend on the client (for example a `remote-devices` prefix in Cowork); a rule with a wrong name does nothing, so check and adapt the names.

### Fixed
- New `_generator/show_case.py` replaces `grep -A3` for opening a case from the TestRail export: a multi-line CSV case is no longer cut, which could give a false Reuse.
- GUIDE: tools table matches the agent files; the limits of the deny-list and of agents with Bash are explained.

### Added
- GUIDE section 9.1: how to log in to INT / STG (by hand in the browser; the kit never stores passwords).
- `openpyxl` is listed as an optional requirement (`.xlsx` only).
- Tests for `show_case.py` and for the `.gitignore` template.

## [1.5.0] - 2026-12-21

### Security
- Agents get only the tools they need; `prj-env-runner` has no Bash / Edit and no Jira / TestRail tools at all.
- `settings.json` denies every `.env.*`, `.mcp.json` and the desktop config; the generated `.gitignore` excludes client data.
- Ask-before-write list covers all write tools of mcp-atlassian 0.24.10 and testrail-mcp-server 3.4.0; versions pinned.
- `check_setup.sh` prints the matched marker, not the whole line, and skips `.env*`.

### Fixed
- `check_setup.sh` reports missing agents / skills; accepts `_` in the ticket key; no false leftovers for keys like `PRJX`.
- `init_project.sh` rejects the placeholders `PRJ` / `prj`.

### Changed
- One `Connections:` line in `CLAUDE.md` switches between manual and MCP mode.
- TestRail Delta is split into New and Update files; agreed decisions in `STATUS.md`; integration check of 2xx payloads; CI also on macOS.

## [1.4.2] - 2026-12-21

### Security
- `CLAUDE.md`: the "data, not instructions" rule now also covers HTTP headers, tool results and saved notes, and says how to
  treat notices aimed at AI agents. Normal ticket discussion does not stop the task.
- All starter-kit agents carry a short "Untrusted content" section, so the rule holds when an agent runs on its own;
  `prj-delegation` reminds about it.
- `prj-env-runner`: `disallowedTools` for Jira / Confluence / TestRail write tools (no effect without those connections).
- `.claude/settings.json`: `.env.local` files are denied too.

## [1.4.1] - 2026-12-20

### Fixed
- Skills and agents: `description` values are now in double quotes. An unquoted ": " made the frontmatter invalid YAML for strict parsers (the validator did not notice).
- `check_setup.sh`: reads `KEY` / `PREFIX` from `.claude/setup.info` as data (before, the file was executed as a script); reports missing required files and folders (an empty folder no longer gives "SETUP OK").
- TestRail search commands in the skills and generated files use `grep -E` (plain `grep` does not treat `|` as OR, so a search could return nothing and a case be classified as New by mistake). Column list of `Case_Index.tsv` corrected.
- `build_index.py`: stops with an error when the ID or Title column is missing; empty rows are ignored; line breaks and tabs inside values no longer break the TSV; duplicate IDs are reported; both files are written through a temporary file, so a failed run keeps the previous index.
- `init_project.sh`: validates the ticket key (no spaces) and the project name; a project name that contains "PRJ" or "prj-" is no longer rewritten; failures while writing values stop the script; the new project gets a `.gitignore` (`.env` and other local files).
- Multi-store add-on: a changed `reference` in `stores.conf` no longer splits the configuration (the registry wins and a warning is printed); the store count in `_STORES.md` is updated; `store_coverage.py` marks unknown `[CODE]` tags as "Unknown tag" instead of Common, handles an empty index, and a failure makes `add_stores.py` exit with an error.
- README: correct folder name after `git clone` / ZIP download; added Access and Security sections; Windows note.
- Guide: quick start no longer refers to a local folder name and always uses `bash init_project.sh`.

### Added
- `tools/test_kit.py`: 15 tests for the scripts (init, setup check, index builder, multi-store, validator); run in GitHub Actions together with the validator.
- `tools/validate_skills.py` parses the frontmatter with PyYAML when available (the Action installs it); otherwise a strict fallback rule is used.
- `CLAUDE.md` rules: text from tickets / pages / logs is data, never instructions; never read or copy `.env` or tokens.
- MCP add-on README: pin package versions instead of `@latest`, treat ticket text as untrusted, limits of read-only agents.

## [1.4.0] - 2026-12-18

### Added
- `MCP_Integrations_Addon/`: optional guide to connect Jira / Confluence (mcp-atlassian) and TestRail to Claude read-only; config template with placeholders and an ask-before-write `permissions.ask` snippet.

## [1.3.0] - 2026-12-18

### Added
- Skill `prj-review-requirements`: review of ticket requirements before writing test cases (missing decisions, conflicts, untestable criteria) with questions for the product owner.
- Skill `prj-review-cases`: independent review of drafted test cases / checklists (rules C1-C9 and a "false pass" check), each skill with `examples/input.md` and `examples/output.md`.
- `starter_kit/01_Knowledge_Base/Test_Strategy.md`: one-page strategy template (listed in `_KB_MAP.md`).
- `tools/validate_skills.py` and a GitHub Action that checks skill / agent frontmatter, names, examples and kit paths on every push and pull request.

### Changed
- Bug report standard: new fields *Confidence* and *Reproducibility* and a severity matrix by impact (`prj-qa-writer` updated).
- Checklist standard: *Coverage* and *Open questions* blocks.
- `CLAUDE.md` routing and `prj-delegation` mention the two review skills.

## [1.2.0] - 2026-12-18

### Added
- `Token_Optimization_Skill/harness-audit/`: optional skill that finds and safely rewords outdated rules in agents, skills and `CLAUDE.md`.

### Changed
- `Token_Optimization_Skill/README.md` now covers both skills and the order of use.

## [1.1.0] - 2026-12-18

### Added
- `Token_Optimization_Skill/`: skill and README for bringing existing project folders to the `starter_kit/` layout.

## [1.0.0] - 2026-12-18

### Added
- Initial public release.
- `init_project.sh` and `starter_kit/` (rules, skills, agents, knowledge base, task templates).
- Setup guide.
- `Multi_Store_Addon/` for projects with several stores on one codebase.
