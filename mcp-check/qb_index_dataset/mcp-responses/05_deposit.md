## Indexing deposit

**Step 1/3:** Fetching data from QuickBooks...
**Step 2/3:** Flattening for indexing...
Found 7 records.

**Step 3/3:** Writing to search index...

### Done
- **Index:** demo-deposit-ledgergpt-demo
- **Documents indexed:** 7

Use `qb_search` with dataset="deposit" to query.

---

**Cross-check:** `qb_query("Deposit")` returns 7 rows; `qb_search` against
the new index reports `3 of 7 total`. ✅

(Previously blocked in the 2026-05-10 run by Azure's 15-index quota; the
operator dropped unused indexes before this re-run, so all six datasets
fit within the limit.)
