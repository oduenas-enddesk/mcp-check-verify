## Indexing transaction_list

**Step 1/3:** Fetching data from QuickBooks...
**Step 2/3:** Flattening for indexing...
Found 157 records.

**Step 3/3:** Writing to search index...

### Done
- **Index:** demo-transaction-list-ledgergpt-demo
- **Documents indexed:** 157

Use `qb_search` with dataset="transaction_list" to query.

---

**Cross-check:** `qb_search` against the new index confirms `1 of 157 total`.
The same row count was reported by the indexer in step 2/3, matching the
QBO TransactionList report. ✅
