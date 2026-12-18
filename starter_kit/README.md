# PRJ_NAME — folder map

| Folder | Contents |
|---|---|
| `CLAUDE.md` | QA rules and routing for Claude (read first). `AGENTS.md` points other AI tools to it |
| `.claude/` | `agents/` (subagent role prompts with fixed models), `skills/` (procedures), `settings.json` |
| `00_Templates/` | `STATUS_template.md`, `INPUT_Jira_template.md` (layouts Claude fills itself; nobody copies them by hand) |
| `01_Knowledge_Base/` | Specs by topic, `_KB_MAP.md`, `Source_Index.md`, `Known_Conflicts.md`, `QA_Standards/` |
| `02_Tasks/PRJ-XXX_<Name>/` | Everything for one ticket (INPUT files, STATUS.md, checklist, bugs, comments, runs, screenshots). Index: `02_Tasks/_TASKS_INDEX.md` |
| `03_TestRail/` | Downloaded TestRail export (`raw_export/`), generated `Case_Index.tsv` + `Coverage_Map.md`, `README.md` (import column order) |
| `_Archive_old_versions/` | Superseded files (never read by agents) |

New files, new tasks, STATUS updates — skill `prj-task-wrapup`.
