# REVIEW PRJ-123 — Requirements (example)

## Summary
Promo code in the cart with discount shown in the summary and sent to the ERP. Verdict: **Ready with questions** (1 Blocker, 2 Important, 1 Minor).

## Findings

### R1 · Missing decision · Blocker
Source: `INPUT_Jira.md`, Acceptance criteria 1 — "reduces the cart total"
Why it matters: no rule for percent vs fixed amount, rounding, or whether shipping and tax are included in the base. The expected total cannot be calculated.
Question: What is the discount base (items only, items + shipping) and how is the result rounded?

### R2 · Missing decision · Important
Source: Acceptance criteria 1–2 — no mention of several codes or repeated use
Why it matters: tests for "apply a second code" and "use the same code twice" have no expected result.
Question: Can more than one code be applied to one cart, and can one customer reuse a code?

### R3 · Untestable criterion · Important
Source: Acceptance criteria 3 — "visible in the ERP order"
Why it matters: QA has no ERP access in this project (text only); the field, line and amount that must appear are not named.
Question: Which ERP field or order line carries the discount, and who can show us an example order?

### R4 · Ambiguity · Minor
Source: Acceptance criteria 4 — "should work fast"
Why it matters: no threshold, so it cannot be a Pass/Fail check.
Question: Is there a response-time target? If not, the criterion will be treated as out of scope.

## Coverage map
| Criterion | Status |
|---|---|
| 1 | Needs question R1, R2 |
| 2 | Clear (message text still unknown, ask with R2) |
| 3 | Needs question R3 |
| 4 | Untestable (R4) |

## Assumptions
- Codes are case-insensitive (comment 1). Free-shipping codes are not tested (comment 2).
- If R1 gets no answer: percent discount on items only, rounded to 2 decimals. Marked as assumption in the test cases.
