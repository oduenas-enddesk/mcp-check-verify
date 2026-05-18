## Indexing general_ledger

**Step 1/3:** Fetching data from QuickBooks...
**Step 2/3:** Flattening for indexing...
Found 353 records.

**Step 3/3:** Writing to search index...

### Done
- **Index:** demo-general-ledger-ledgergpt-demo
- **Documents indexed:** 353

Use `qb_search` with dataset="general_ledger" to query.

---

**Cross-check:** `qb_report("GeneralLedger", date_macro="All Dates")` returns
353 detail rows (counted via `grep -c "^- "` on the saved report). ✅

`qb_search` against the new index confirms `1 of 353 total`.
