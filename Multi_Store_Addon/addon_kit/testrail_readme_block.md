## Stores (multi-store project)
- Store-specific case: `[<STORE>]` in the title (for example `[{{KEY}}-123-01][{{REF}}] ...`). No store tag = Common (valid for all stores).
- The New / Update files keep the tag, so the import and the next export carry it. Store codes are the ones in `01_Knowledge_Base/Stores/_STORES.md`.
- After every `build_index.py` run: `python3 _generator/store_coverage.py` writes `Store_Coverage.md` (cases per store and per section).
