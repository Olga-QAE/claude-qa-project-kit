---
name: {{PFX}}-stores
description: "{{KEY}} QA: use when a task touches more than one store or store-specific behaviour (language, currency, payment, delivery, design) — decide Affected stores, test depth per store, store x environment runs and per-store reporting."
---
# {{KEY}} — working with several stores

One codebase, several stores. The registry `01_Knowledge_Base/Stores/_STORES.md` is the only source for store URLs, e-mails, locale, currency, payment, delivery and design differences.
Open `Stores/<STORE>.md` only for the stores involved. All files in English. Never ask the user for a URL or e-mail that is already in the registry.
If a registry value is an unfilled marker (two at-signs), stop and tell the user which value is missing.

## 1. Decide the affected stores (the user does not have to say it)
1. Read the Jira text. Store names, domains, languages, currencies, payment or delivery methods mentioned there point to stores.
2. Nothing mentioned and the change is in shared code (cart, checkout flow, account, search, admin logic) = **all stores affected**, tested by the depth table below.
3. Write the decision as one line in `INPUT_Jira.md` / `STATUS.md` (`Affected stores: ...`) with the reason. If it is a guess, say so and ask once.

## 2. Test depth
| Change | Reference store | Other affected stores |
|---|---|---|
| Common logic (shared code) | Full checklist | Smoke + one store-specific sanity check (language, currency, payment, delivery) |
| Store-specific area changed for store X | Full on X | Smoke only if shared code is also touched |
| Admin / config change (scope) | Check the value in the correct scope (default vs store view) | Same check per store |
| Layout / design change | Full, all breakpoints in the task | Every store that has a design difference in its `Stores/<STORE>.md` |
Regression of critical flows: smoke on every store before a release.

## 3. Store-specific checks (use as a list, add to the cases)
- **Language:** all texts translated, no raw translation keys, no mixed languages, special characters, e-mails and error messages in the store language.
- **Currency:** symbol and position, decimal and thousands separator, rounding, totals, VAT included / excluded, shipping and discount amounts, downstream documents (invoice, e-mail).
- **Payment:** methods offered for this store only, test mode, return from provider, cancel / failed payment, order status after payment.
- **Delivery:** methods, prices, free-shipping threshold, pickup points, delivery dates and their texts.
- **Design:** only the differences listed in `Stores/<STORE>.md` (banners, logo, footer, legal links, cookie banner), each breakpoint of the task.

## 4. Writing cases
- Common logic: one case with `{STORE}` in Test Data; a short `Store variants` table (Store | Test Data | Expected difference) for what differs.
- Store-specific behaviour: a separate case with `[<STORE>]` in the title. No tag = Common.
- Test cases file gets a `Store` column (Common or a store code); the New / Update files keep the tag in the title.

## 5. Running
- One `env-runner` call per store x environment (skill `{{PFX}}-delegation`). Reference store first.
- Reference smoke fails: stop, do not start other stores (shared logic is suspect).
- Smoke fails on another store: that store is `Blocked`, the other stores continue (they are independent).
- Pass counts only with evidence from that store (value, currency, language text, order number). Test accounts and orders are never shared between stores.

## 6. Reporting
- `STATUS.md` has a Stores matrix (store x INT / STG). Fill every cell: Pass / Fail / Blocked / Not run / N/A (not affected).
- Bug: title `[<STORE>]` if only one store, otherwise `[ALL]`. After a bug on one store check the others (smoke path) and write `Reproduces on: ...`.
- QA comment: one result block per store; a different result per store is stated explicitly.
- Done / release decision: PASS / FAIL / CONDITIONAL PASS **per store**; one store failing does not downgrade the others.
