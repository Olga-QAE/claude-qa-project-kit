---
name: harness-audit
description: "Use when auditing a project's CLAUDE.md, subagents, skills and settings for patterns that waste tokens (boosters, forced delegation, duplicated rules, small-context habits), then safely fixing wording."
---

# Harness audit

Goal: find instructions that were patches for gaps newer models no longer have, and remove their cost without breaking the project's workflow.

Talk to the user in their language. Write saved files in the project's file language.

Use it **after** `project-token-optimization` (same folder of this kit), not instead of it. Keep the kit's rules that cut real noise (do not load a full DOM, large JSON goes to a file, short chat summaries). Reword only the signals that make the model stop early or skip checks.

## Safety rules (strict)

- Never delete, rename or move files. Do not change agent logic, access rules, file formats or names.
- Integrations (Jira, Confluence, TestRail and similar) are read-only.
- Before any edit, back up `CLAUDE.md`, `.claude/` and any folder of agent / skill templates into the project's archive folder (for example `_Archive_old_versions/pre-audit_<DD-MM>/`).
- Edit by replacing an exact string that occurs exactly once (assert the count before replacing).
- If agents exist both in a template folder and in `.claude/agents`, edit the template and sync the copy.
- Do not touch skills stored in the user's account: propose changes instead.

## Step 1. Audit (change nothing)

Read `CLAUDE.md`, `.claude/agents/*`, `.claude/settings.json` and the project skills. Look for:

1. Boosters: IMPORTANT, MUST, mandatory, Non-negotiable, excess Never / Always. They act as an uncalibrated effort signal.
2. Budget signals: "token budget matters", "Token-saving rules". They can push the model to stop early.
3. Fixed subagent roles and forced delegation (a Model column, "hand this to agent X"). A specialist often repeats lookups the main session already did.
4. Redundant verification: the same evidence criterion in 3+ places, or a weaker-model auditor on top of a runner that already checks.
5. Small-context habits: hard-coded line numbers ("read lines 1-34"), grep-only rules for files under about 15 KB.
6. Rules duplicated across files.
7. Contradictory scope rules ("analyse beyond the task" vs "only acceptance criteria").
8. Copies that drift apart (template vs `.claude` vs account skills).
9. Boundaries protected only by prose where write-capable MCP tools exist.

Present a table: problem | where | proposal | risk of breaking. Then stop and ask which to apply.

## Step 2. Safe wording fixes (after the user agrees)

- Replace boosters with a short reason (what and why); keep the rule.
- Reword budget signals: completeness and evidence come first; details go to a file, a short summary to the chat.
- Make a model / role column a hint, not a rule to switch models mid-task; delegate only long or noisy work (browser runs, big logs).
- Replace hard-coded line numbers with "the top part of the file (about the first N lines)".
- Allow reading whole files up to about 15 KB.
- State scope once: main scope = acceptance criteria + ticket comments; risks and regression for touched flows go in a separate part.

## Step 3. Only with a separate yes per item

- In `.claude/settings.json` add `permissions.ask` (not `deny`) for write tools of external systems, written with every MCP prefix variant seen in the session; keep existing deny rules; then test on a harmless request that the confirmation appears.
- Replace an LLM check with a read-only script only after running the script on 3-4 real logs and comparing with the old result.

## Do not do without an explicit decision

Removing agents, deduplicating rules across files, changing index / status files, editing the knowledge base, changing account-level skills.

## Finish

Short summary: what changed, what was deliberately left alone, how to roll back from the backup. Suggest measuring 2-3 typical tasks before and after (tokens and result quality).
