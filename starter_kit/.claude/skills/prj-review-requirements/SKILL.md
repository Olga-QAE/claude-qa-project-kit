---
name: prj-review-requirements
description: "PRJ QA: use before writing test cases, when a new ticket text arrives or the user asks to check requirements — finds missing decisions, ambiguity, conflicts and untestable acceptance criteria and turns them into questions for the product owner."
---
# PRJ — requirements review (before test cases)

Goal: find what is unclear **before** testing starts, so questions reach the owner early. Read-only: the review is a local file, nothing is posted.

## Inputs
- `02_Tasks/PRJ-XXX_*/INPUT_Jira.md` (description, acceptance criteria, last comments) and any `INPUT_Confluence_*.md`.
- `01_Knowledge_Base/`: only the files for the area (`_KB_MAP.md`) and the matching section of `Known_Conflicts.md`.
- If the acceptance criteria are missing, stop and ask the user for them. Do not invent requirements.

## What to look for
| Type | Question to ask yourself |
|---|---|
| Missing decision | What happens when X fails, is empty, is repeated, is cancelled, arrives late? Who is the actor (guest / logged in / admin)? |
| Ambiguity | Words without a measure ("fast", "correct", "should", "etc."), undefined terms, two possible readings |
| Conflict | Ticket vs comments, ticket vs KB spec, ticket vs `Known_Conflicts.md`, one criterion vs another |
| Untestable criterion | No observable result, no data, no environment or build where it can be seen |
| Cross-system gap | Which system owns each value (CLAUDE.md section 1, point 4)? What must reach the downstream system and in what shape? |
| Scope gap | A flow touched by the change but not mentioned (critical flows from CLAUDE.md section 4) |

Do not review design, wording style or the solution. Review only what a tester needs in order to know the expected result.

## Output: `REVIEW_PRJ-XXX_Requirements.md` in the task folder
1. **Summary** — 2–3 lines: what the ticket changes, verdict: `Ready` / `Ready with questions` / `Not ready` (blocking questions exist).
2. **Findings** — one block per finding, ordered by severity:
   - `R1 · <type> · Blocker | Important | Minor`
   - `Source:` file + section + the exact short fragment (under ~25 words). No fragment = no finding.
   - `Why it matters:` which test or expected result cannot be written or can be written two ways.
   - `Question:` one question to the owner, answerable with a decision.
3. **Coverage map** — each acceptance criterion → `Clear` / `Needs question R#` / `Untestable`.
4. **Assumptions** — what you would assume if no answer comes (marked as assumption, never as fact).

Severity: **Blocker** = expected result cannot be defined; **Important** = two readings or a risky gap; **Minor** = polish.

## After the file
- Add the questions to `STATUS.md` → Open questions (targeted edit), with `Asked whom / when` empty until the user sends them.
- Print: verdict, number of findings per severity, the Blocker questions in a form the user can paste into Jira.
- Test cases written later must cite the answer or the assumption (skill `prj-test-cases`).
- Max 10 findings per review; merge duplicates; if more exist, list the rest as one line each under "Also noticed".

Example of input and result: `examples/input.md`, `examples/output.md`.
