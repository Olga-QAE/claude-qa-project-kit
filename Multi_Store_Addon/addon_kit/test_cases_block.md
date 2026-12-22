## Stores (multi-store project)
- Classify every case as **Common** (one case, `{STORE}` in Test Data, plus a `Store variants` table) or **Store-specific** (separate case, `[<STORE>]` in the title). Add a `Store` column to the cases file; the New / Update files keep the tag.
- Check coverage by store too: `grep -i "\[<STORE>\]" 03_TestRail/Case_Index.tsv` and `03_TestRail/Store_Coverage.md`. A store-specific area without cases for a store is a gap (New).
- Procedure and the list of store-specific checks: skill `{{PFX}}-stores`.
