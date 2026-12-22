## 7. Stores (multi-store project)

One codebase, stores: {{STORE_CODES}}. Reference store: **{{REF}}**. Registry: `01_Knowledge_Base/Stores/_STORES.md` (URLs, test e-mail, locale, currency, payment, delivery and design differences per store; admin URLs are shared).
Section 5 above describes the reference store only. The URL of any other store comes from the registry; never guess a URL.

- Every task has **Affected stores** (`INPUT_Jira.md`, `STATUS.md`). Not stated: ask once; until answered assume `{{REF}}` and say so.
- Depth: common logic = full on the reference store, smoke on the other affected stores. Store-specific areas (texts / language, currency / rounding / VAT, payment, delivery, design) = on **every** affected store. Procedure: skill `{{PFX}}-stores`.
- A result belongs to one store and one environment. Never copy a Pass from one store to another; a store that was not run is `Not run`.
- Names: `RUN_<TICKET>_<ENV>_<STORE>_<DD-MM>.md`; a store-specific bug title starts with `[<STORE>]`; a bug found on one store is checked on the others and the report says `Reproduces on:`.
- QA comment and Done / release decision are given per store.
- TestRail: a store-specific case has `[<STORE>]` in the title; no tag = Common. The New / Update files keep the tag. `03_TestRail/Store_Coverage.md` shows the split.

| Request type | Open / use | Model |
|---|---|---|
| Task touches several stores or store-specific behaviour | skill **`{{PFX}}-stores`** + `Stores/_STORES.md` (+ `Stores/<STORE>.md` only for the stores involved) | Sonnet |
