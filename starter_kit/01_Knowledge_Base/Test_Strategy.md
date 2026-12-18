# Test strategy (short, keep it to one page)

@@FILL: fill the sections below with your project's real rules, or delete rows that do not apply, then delete this line@@

| Topic | Rule |
|---|---|
| Test levels | @@FILL: what is tested manually, what is automated, what is left to developers@@ |
| Environments | INT = first check of a build; STG = release candidate; PROD = smoke only, no test data. Details: `CLAUDE.md` section 5 |
| Test data | @@FILL: how test accounts / products / orders are created and cleaned up@@ |
| Entry criteria | Build deployed on the environment, acceptance criteria present, open Blocker questions answered |
| Exit criteria | See `QA_Standards/Definition_of_Done.md` |
| Priorities | Critical flows first (`CLAUDE.md` section 4), then acceptance criteria, then regression |
| Out of scope | @@FILL: what QA does not test (performance, security, devices, ...)@@ |
