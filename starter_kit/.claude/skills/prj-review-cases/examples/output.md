# REVIEW PRJ-123 — Test cases (example)

## Verdict
**Rework**: 2 Blocker, 2 Major, 1 Minor.

## Findings

### F1 · C2 Observable result · Blocker
Where: PRJ-123-01, Expected
Problem: "The discount is displayed" has no value. The reviewer cannot say whether 10 or 0.10 or anything at all is correct.
False pass: the summary shows a "Discount" line of 0.00 and the case still passes.
Fix: Expected = exact discount line amount and new cart total for named test data (e.g. cart 50.00, code SAVE10, result 45.00), with the source of the rate.

### F2 · C6 Not just "record exists" · Blocker
Where: PRJ-123-03, Expected
Problem: "The order is created" checks only that a record exists. Criterion 3 (discount sent to ERP) is not verified.
False pass: the order is created in ERP with the full price and no discount line.
Fix: Add expected values for the order total, the discount line and the ERP document, or mark the ERP part as an open question if QA cannot see ERP.

### F3 · C1 Coverage · Major
Where: coverage table
Problem: criterion 3 has no case that checks ERP data. Repeated use of one code and a second code in one cart are not covered.
Fix: Add cases for ERP data, reuse of the same code and two codes (expected results depend on open questions R1 and R2 of the requirements review).

### F4 · C5 Negative and boundary · Major
Where: PRJ-123-02
Problem: only one invalid input. Missing: empty field, lower-case code (comment says case-insensitive), code with spaces.
Fix: Add a short data-driven case with these inputs and the exact error text.

### F5 · C9 TestRail · Minor
Where: New / Update files
Problem: all cases are New without a coverage check of existing promo cases.
Fix: Search `Case_Index.tsv` for "promo" / "coupon" and mark Reuse or Update where a case exists.

## Coverage table
| Criterion | Cases | Status |
|---|---|---|
| 1 | PRJ-123-01 | Partly (F1) |
| 2 | PRJ-123-02 | Partly (F4) |
| 3 | PRJ-123-03 | Missing (F2, F3) |

## Not reviewed
Ticket comments were not available, so C8 (traceability to comments) was checked against the criteria only.
