# PRJ-123 — drafted test cases (example, shortened)

Acceptance criteria (from INPUT_Jira.md):
1. A valid promo code reduces the cart total.
2. An invalid or expired promo code shows an error message.
3. The discount is sent to the ERP with the order.

| ID | Title | Steps | Expected |
|---|---|---|---|
| PRJ-123-01 | Apply a valid code | Add a product to the cart. Enter code SAVE10. Click Apply. | The discount is displayed. |
| PRJ-123-02 | Apply an expired code | Enter code OLD2020 in the cart. | An error message is shown. |
| PRJ-123-03 | Order with promo code | Complete checkout with SAVE10. | The order is created. |

Coverage note: all three cases marked New.
