## Indexing invoice

**Step 1/3:** Fetching data from QuickBooks...
**Step 2/3:** Flattening for indexing...
Found 32 records.

**Step 3/3:** Writing to search index...

### Done
- **Index:** demo-invoice-ledgergpt-demo
- **Documents indexed:** 32

Use `qb_search` with dataset="invoice" to query.

---

**Cross-check:** `qb_query("Invoice")` returns 32 rows; `qb_search` against
the new index reports `3 of 32 total`. ✅

(Previously blocked in the 2026-05-10 run by Azure's 15-index quota; the
operator dropped unused indexes before this re-run, so all six datasets
fit within the limit.)
