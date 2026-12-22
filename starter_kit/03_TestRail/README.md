# TestRail baseline (offline, no MCP)

By default TestRail is not connected (see CLAUDE.md section 0). The baseline is the export downloaded from TestRail into `raw_export/`
(@@FILL: TestRail project, suite and export date@@). The live suite may be newer — re-export and rebuild from time to time.

| File | What it is |
|---|---|
| `raw_export/<file>.csv|xlsx` | The downloaded export. **Never read in full** (thousands of cases) |
| `Case_Index.tsv` | Slim index: Section, Title, Priority, Type, Tickets, ID — grep it |
| `Coverage_Map.md` | Sections → counts, tickets → sections. Start here when writing new cases |
| `_generator/build_index.py` | Rebuilds the two files above from the export |

## Rebuild after a new export
`cd 03_TestRail && python3 _generator/build_index.py raw_export/<file>.csv --ticket-regex "PRJ-\d+"`
(for .xlsx the `openpyxl` package is needed; or save the sheet as CSV UTF-8).

## Import column order (fill in ONCE, from a real export — Claude uses it for both CSV files)
Take the header row of your own export or of the TestRail import template and copy the columns you need, in the same order:

```
@@FILL: paste here the header row of your TestRail export / import template, in the order you want@@
```
Keep the exact spelling TestRail shows in the import mapping screen. A typical layout looks like
`Section, Title, Template, Type, Priority, Preconditions, Steps, Expected Result, References, Estimate`, but use YOUR headers.

## Conventions for new cases
- Section: `NN Top-level > NN. Sub-section` (use the existing top-level sections from `Coverage_Map.md`); avoid `>` inside a section name.
- Title: short, starts with the source ID in brackets (`[PRJ-123-01] ...`).
- Priority: Critical / High / Medium / Low. Preconditions state environment + user type + data. Steps are numbered. Expected Result is observable.
- References: the ticket key. Placeholders `{BASE_URL}`, `{ADMIN_URL}`; test email `@@TEST_EMAIL@@`; no credentials.
- New / Update files: UTF-8 **with BOM**, one row per case, multi-line cells in quotes.

## Manual import of the New file into TestRail (done by a human)
1. Open the project → suite → Test Cases tab → section where the cases belong (or the suite root) → **Import** (TestRail: "Import Cases" from the Test Cases tab).
2. Choose **CSV**, upload `PRJ-XXX_TestRail_New.csv` (never the Update file), tick "first row contains column headers", delimiter comma, encoding UTF-8.
3. Map each CSV column to a TestRail field (Section → Section / Section Hierarchy, Title, Type, Priority, Steps, Expected Result, References ...).
   Save the mapping as a template; the next import of the same layout reuses it.
4. Preview → import. Check 2–3 imported cases and the section tree. Then re-export the suite and rebuild the index (section above).
(Menu names differ slightly between TestRail versions — if a step does not match, use the on-screen import wizard.)
Updating existing cases: import creates new cases, it does not update old ones. For `Update` rows, edit the case in TestRail by hand
using the row of the Update file as the source text, or ask your TestRail admin about the update-by-ID import option.
