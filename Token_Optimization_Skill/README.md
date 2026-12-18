# Optimization Skills (for existing projects)

Two optional skills for project folders that were **not** created with this kit, or were created with an older version. For a **new** project you do not need them: `init_project.sh` already creates the optimized layout.

| Skill | What it does | When |
|---|---|---|
| `project-token-optimization/` | Audits `CLAUDE.md`, skills, agents and the MCP setup; slims `CLAUDE.md` to the always-needed part; moves long procedures into skills; adds a browser-run subagent | First. Brings a project to the layout of `starter_kit/` |
| `harness-audit/` | Finds instructions that were patches for older models (boosters, forced delegation, duplicate checks, hard-coded line numbers) and rewords them safely | Second, as fine-tuning. Optional |

## Order of use

1. Run `project-token-optimization` on the project.
2. Work for a while, then, if results or cost look off, run `harness-audit`.
3. Keep the kit's rules that cut real noise (no full DOM, big JSON to a file, short chat summaries). `harness-audit` should reword only signals that make the model stop early or skip checks.

## How to install

Pick one:

1. **Claude Code or any project folder:** copy the folder of the skill (for example `project-token-optimization/`) into `.claude/skills/` of the project, or into `~/.claude/skills/` to have it in all projects.
2. **Claude desktop app:** zip the skill folder (the zip must contain `SKILL.md` at its top level or inside that one folder) and add it in Settings -> Capabilities -> Skills, if your organization allows custom skills.

## How to use

1. Open the project folder you want to tidy in Claude.
2. Write: `Use the project-token-optimization skill on this project.` (or `harness-audit`).
3. Claude audits the folder and shows a table of results. **Nothing is changed until you approve a concrete list.**
4. Old files are backed up or moved to the archive folder with a date, never deleted.
5. After the next working session run `explain-usage` and compare the shares of "instructions" and "browser".

## Safety

Both skills treat integrations as read-only, never open MCP client config files (they hold access tokens), and never edit the knowledge base or MCP configuration without a separate confirmation.
