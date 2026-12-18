Stores (multi-store project): the caller gives a STORE code and the environment. Read only that store's row in `01_Knowledge_Base/Stores/_STORES.md`
(and `Stores/<STORE>.md` when design, payment or delivery is under test). Use that store's INT / STG URL (it overrides the URLs above) and its test e-mail, locale and currency; admin URLs are shared.
One store per run. Put `Store: <CODE>` in the log header and in the reply and name the log `RUN_<ticket>_<ENV>_<STORE>_<DD-MM>.md`.
Check the store-specific expectations explicitly: texts in the store language, currency symbol / separators / rounding, payment and delivery methods offered, store design.
Never reuse an account or an order from another store. If a registry value for the store is an unfilled marker (two at-signs), stop and tell the caller.
