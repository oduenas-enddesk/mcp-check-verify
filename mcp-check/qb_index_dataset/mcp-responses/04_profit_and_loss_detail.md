## Indexing profit_and_loss_detail

**Step 1/3:** Fetching data from QuickBooks...
**Step 2/3:** Flattening for indexing...
Found 128 records.

**Step 3/3:** Writing to search index...

### Done
- **Index:** demo-profit-and-loss-detail-ledgergpt-demo
- **Documents indexed:** 128

Use `qb_search` with dataset="profit_and_loss_detail" to query.

---

**Cross-check:** `qb_search` against the new index confirms `1 of 128 total`.
Matches the row count reported by the indexer and the QBO
ProfitAndLossDetail report. ✅
