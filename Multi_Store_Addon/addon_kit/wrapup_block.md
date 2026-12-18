## Multi-store
- Names with a store: `RUN_<ticket>_<ENV>_<STORE>_<DD-MM>.md`, store-specific bug `BUG_<ticket>_<STORE>_<Short_Title>.md`, QA comment per store when results differ `COMMENT_<ticket>_QA_<STORE>_<DD-MM>.md`.
- On close: update the Stores matrix in `STATUS.md` (every store x environment cell) and add `[stores: <codes>]` to the Name column of the `_TASKS_INDEX.md` line.
- New task: fill `Affected stores` in `INPUT_Jira.md` and `STATUS.md` (skill `{{PFX}}-stores`, section 1).
