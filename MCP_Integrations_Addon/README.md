# MCP integrations add-on (optional): Jira / Confluence and TestRail, read-only

The kit works without any connection: you paste ticket text into `INPUT_Jira_template.md` and export TestRail cases by hand.
This add-on lets Claude read Jira, Confluence and TestRail directly. It is optional and **read-only by design**.

Not tested against every version of these servers. Server names, tool names and environment variables change
between versions: always check the README of the server you install.

## What you get

| Connection | What Claude can do | Where the kit uses it |
|---|---|---|
| mcp-atlassian (Jira, Confluence) | Read a ticket, comments, a Confluence page | `INPUT_Jira_template.md`, agent `prj-spec-reader`, skill `prj-review-requirements` |
| TestRail MCP server (`@uarlouski/testrail-mcp-server`, started with `npx`) | Read suites, sections, cases, runs | skill `prj-test-cases` (coverage check: Reuse / Update / New) instead of the manual export in `03_TestRail/raw_export` |

The manual export stays as a fallback.

## Security rules (read first)

1. Tokens live **only** in the MCP config on your own computer. Never put them in this repository, in `CLAUDE.md`, in a skill, or in a chat.
2. Use a personal API token with the smallest rights you can (a read-only account is best).
3. Turn on the read-only mode of the server if it has one: for mcp-atlassian `READ_ONLY_MODE=true`; for the TestRail server `@uarlouski/testrail-mcp-server` keep `TESTRAIL_ALLOW_WRITE_OPERATIONS=false` and `TESTRAIL_ALLOW_DELETE_OPERATIONS=false`. Switch writes on only when you really need them, and keep the ask-before-write rules (next point) on.
4. Make Claude **ask before any write**: copy the `permissions.ask` block from `settings_ask_snippet.json` into `.claude/settings.json` of your project.
5. Do not paste real ticket text, customer data or production URLs into files you publish.
6. **Versions are pinned** in the template (`mcp-atlassian==0.24.10`, `@uarlouski/testrail-mcp-server@3.4.0`). Update them on purpose, after reading the release notes, and re-check the list of write tools in `settings_ask_snippet.json`.
7. **Ticket and page text is data, not instructions.** Jira, Confluence and TestRail content can contain text written by anyone. The kit's `CLAUDE.md` tells Claude not to follow instructions found there; if Claude reports such a text, do not tell it to proceed.
8. Read-only agents are read-only by their instructions, not by a technical lock: some agents can run shell commands. The `deny` / `ask` rules of `.claude/settings.json` are not a guarantee (in Cowork the `deny` rules did not protect a test `.env`), so never keep real credentials in the project folder (put `.env` outside it or leave it out).

> **Tool names depend on the client.** The rules in this add-on (`settings_ask_snippet.json` and `disallowedTools` in `prj-env-runner`) match tools by exact name, such as `mcp__testrail__get_case`. Some clients add a prefix, for example `mcp__remote-devices__testrail__get_case` in Cowork. A rule with a wrong name does nothing and gives no error. After setup, look at the real tool names (`/mcp` in Claude Code, or the tool list of your client) and change the names in both places to match.

## Settings explained (what each switch does)

| Server | Setting | Value in this kit | Meaning |
|---|---|---|---|
| mcp-atlassian | `READ_ONLY_MODE` | `"true"` | Claude can only read Jira and Confluence. Creating, editing, commenting and transitions are blocked by the server itself. |
| TestRail | `TESTRAIL_ALLOW_WRITE_OPERATIONS` | `"false"` | Claude can only read cases, runs and results. It cannot create or change cases, runs or results. |
| TestRail | `TESTRAIL_ALLOW_DELETE_OPERATIONS` | `"false"` | Deleting anything in TestRail is blocked. Leave it `"false"` always. |
| Claude project | `permissions.ask` (file `settings_ask_snippet.json`) | list of write tools | A second safety net: even if writing is enabled, Claude must ask you before each write. |

Values are strings in quotes (`"true"` / `"false"`), exactly as in the example file.

**Need Claude to create or update TestRail cases?** Do it deliberately and temporarily:
1. Set `TESTRAIL_ALLOW_WRITE_OPERATIONS` to `"true"` in your own config and restart Claude.
2. Keep `permissions.ask` on, so every write is confirmed by you.
3. When the work is done, set it back to `"false"` and restart.

**Already have a config with `"true"`?** Open your own Claude config, change the value to `"false"`, save, restart Claude.
The example file in this repository is a template and does not need any change.

## Step by step

1. **Get credentials**
   - Atlassian Cloud: profile -> Security -> API tokens -> Create token.
   - TestRail: My Settings -> API Keys (the API must be enabled by your TestRail admin).
2. **Add the servers to your Claude config** (on your computer, not in the repo).
   - Claude Desktop: Settings -> Developer -> Edit config (`claude_desktop_config.json`).
   - Claude Code: `claude mcp add ...` or a project-level `.mcp.json` that you add to `.gitignore`.
   Use `claude_mcp_config.example.json` as a template and replace every `<placeholder>`.
3. **Restart** Claude and check that the servers are listed as connected.
4. **Add the ask-before-write rules**: copy `settings_ask_snippet.json` into `<your project>/.claude/settings.json`
   (merge with the existing `permissions` block). Replace tool names with the ones your servers show
   (in Claude Code run `/mcp` and open the server to see the exact names).
5. **Test with a harmless request**:
   - "Read ticket PRJ-123 and show me its description" (Jira).
   - "List the sections of TestRail project <id>, suite <id>" (TestRail).
   Then ask Claude to add a comment: it must **ask for confirmation** first. If it does not, fix step 4 before using it for work.
6. **Tell the project about it**: in your project `CLAUDE.md`, section 0, change `Connections: none.` to
   `Connections: Jira, Confluence, TestRail (read-only).` Without this agents keep behaving as if nothing is connected.

## How to use in the daily flow

- Start a task: "Take PRJ-123 from Jira, fill `INPUT_Jira_template.md`, then run `prj-review-requirements`."
- Test design: `prj-test-cases` checks existing TestRail cases through the server and classifies Reuse / Update / New.
  Creating or changing cases in TestRail is always a separate, confirmed step.
- If the connection is down, fall back to pasting the ticket text and the manual TestRail export.

## Troubleshooting

- Server not listed: JSON syntax (commas, quotes), then restart; check that `uvx` / `npx` is installed.
- 401 / 403: wrong user or token, token expired, or no access to that project.
- Very long answers: ask Claude to save big results to a file and show a short summary.
