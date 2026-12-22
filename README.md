# Claude QA Project Setup Kit

A ready-made folder structure, rules, skills and helper agents for running a **QA project with Claude** (Claude desktop app, Cowork or Claude Code) when you do **not** have Jira / Confluence / TestRail connections. You paste ticket text into the chat; Claude keeps the project memory in files.

## What is inside

| Path | Purpose |
|---|---|
| `init_project.sh` | Creates a new project folder from the starter kit in one command |
| `starter_kit/` | The template: `CLAUDE.md` rules, skills, agents, knowledge base, task folders, TestRail index generator |
| `GUIDE_Setting_Up_a_QA_Claude_Project.md` | Full guide: the idea, setup, daily workflow, checks |
| `Multi_Store_Addon/` | Optional add-on for projects with several stores / sites on one codebase |
| `tools/validate_skills.py`, `tools/test_kit.py` | Check skills, agents (incl. real YAML parsing) and paths, and test the scripts: init, setup check, TestRail index, multi-store (run in GitHub Actions; before every release run `python3 -I tools/validate_skills.py` and `python3 -I tools/test_kit.py`) |
| `MCP_Integrations_Addon/` | Optional: connect Jira / Confluence (mcp-atlassian) and TestRail to Claude **read-only**, with ask-before-write rules and a config template (placeholders only) |
| `Token_Optimization_Skill/` | Two optional skills for **existing** projects: `project-token-optimization` (bring a folder to the kit layout) and `harness-audit` (fine-tune old rules). See its README |

## Quick start

1. Get the repository: **Code → Download ZIP** and unzip, or clone it:
   ```bash
   git clone https://github.com/Olga-QAE/claude-qa-project-kit.git
   cd claude-qa-project-kit
   ```
   (After a ZIP download the folder is called `claude-qa-project-kit-main`.)
2. Create your project (run `bash init_project.sh` without arguments to see usage):
   ```bash
   bash init_project.sh ~/Documents/Claude/ACME ACME acme "Acme Shop"
   ```
   Answer the questions with short one-line values (press Enter to skip any).
3. Check the result until it reports `SETUP OK`:
   ```bash
   cd ~/Documents/Claude/ACME && bash check_setup.sh
   ```
4. Open the new project folder in Claude and follow section 4 onward of the guide.

## Knowledge base: the agent does not work from tickets alone

The kit includes a project knowledge base (`starter_kit/01_Knowledge_Base/`) that Claude reads together with the ticket:

| File | What it holds |
|---|---|
| `_KB_MAP.md` | Map "topic -> file", so Claude opens only what the task needs |
| `Source_Index.md` | Index of your specifications and their local copies |
| `QA_Standards/` | Test case, bug report and comment formats, Definition of Done |
| `Known_Conflicts.md` | Known contradictions between specifications |
| `Test_Strategy.md` | One-page test strategy template |

For every task the ticket text goes into `INPUT_Jira.md`, and the agents `prj-spec-reader` and `prj-risk-analyst` compare it with the relevant knowledge base files. They list differences and open questions instead of guessing. You fill the knowledge base with your own specifications; nothing is imported automatically (Jira and Confluence can be connected read-only through `MCP_Integrations_Addon/`). Details: the `01_Knowledge_Base` chapter of the guide.

## Multi-store add-on (optional)

See `Multi_Store_Addon/README.md`. Copy `stores.conf.example` to `stores.conf`, fill it in, run `add_stores.py` with `--dry-run` first.

## Jira / TestRail connection (optional)

See `MCP_Integrations_Addon/README.md`: step-by-step setup of read-only access, where the tokens must live (never in the repository) and how to test it.

## Existing projects (optional)

See `Token_Optimization_Skill/README.md`: skills that audit an older project folder, move it to the layout of `starter_kit/`, and fine-tune old rules.

## Requirements

- macOS or Linux with `bash` and `python3`. Windows: not tested, use WSL.
- Windows line endings: the repository is checked out with LF (`.gitattributes`). If you cloned it earlier and see
  `set: pipefail: invalid option name`, delete the folder and clone it again.
- Claude desktop app, Cowork or Claude Code.
- A way to download the repository (ZIP or `git clone`).
- Optional: `pip3 install openpyxl`. It is needed only for `.xlsx` files: reading a TestRail export saved as `.xlsx` and writing the `*_Test_Cases.xlsx` files. If it is not installed, use a CSV export and ask Claude for CSV / Markdown cases.

## About this kit

A personal attempt to make manual testing with Claude a bit easier, based on my own experience as a QA lead. It is **not** a silver bullet and not a ready-made standard: it may not fit your process and will need adapting. Use it freely (MIT license).

Feedback is welcome: open an issue and tell me what works and what does not.

## Security: what this repository contains and what must never be added

It contains only a **template**: rules, skills, agents and empty examples. It has no project data, no real URLs and no credentials.

Your real project folder (created by `init_project.sh`) will hold client specs, TestRail exports and test accounts. Do **not** commit it here or to any shared repository. If you keep the project folder in git at all, use a **private** repository: the generated `.gitignore` skips client data (specs, tasks, TestRail exports), but `CLAUDE.md` and the agents contain your environment URLs and project details.

Never put into this repository, the chat with Claude or any project file: passwords, tokens, API keys, `.env` files, MCP client config files, real customer data, real store URLs (`stores.conf` is ignored by `.gitignore`). Keep test credentials in a password manager or outside the project folder, not in a `.env` inside it.

**Warning:** In Cowork the deny rules in `.claude/settings.json` do not protect files: in our test (22 Dec 2026) Claude opened a test `.env` when asked. Never keep passwords, tokens or API keys anywhere in a folder you open in Cowork.

Before you publish an update, run `python3 -I tools/validate_skills.py` and `python3 -I tools/test_kit.py`, and search your changes for names of clients, e-mails and URLs.

## Updates

See [CHANGELOG.md](CHANGELOG.md).

## License

MIT, see [LICENSE](LICENSE).
