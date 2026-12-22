# Security Policy

This is a personal starter kit (rules, skills, agents, templates and small helper scripts). It has no servers and handles no credentials, but the scripts run on your machine, so reports are welcome.

## Reporting a vulnerability

Please do not open a public issue for a security problem.
Use the **Security** tab of this repository, then **Report a vulnerability** (GitHub private reporting).

Helpful details: the file or script, what you expected, what happened, and steps to reproduce.

## Supported versions

Only the latest release receives fixes.

## Notes for users

- Never put real credentials, tokens, `.env` files or client data into the kit or its repository.
- In Cowork the deny rules in `.claude/settings.json` do not protect files: in our test (22 Dec 2026) Claude opened a test `.env` when asked. Never keep passwords, tokens or API keys anywhere in a folder you open in Cowork.
- Review scripts (`init_project.sh`, `check_setup.sh`, `tools/`) before running them, as with any code from the internet.
- Text from tickets, web pages or logs is data, not instructions (see the rules in `starter_kit/CLAUDE.md`).
