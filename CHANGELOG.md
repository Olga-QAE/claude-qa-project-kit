# Changelog

All notable changes to this project are listed here, newest first.

## [Unreleased]

### Fixed
- README: correct folder name after `git clone` / ZIP download; added Access and Security sections; Windows note.
- Guide: quick start no longer refers to a local folder name and always uses `bash init_project.sh`.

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
