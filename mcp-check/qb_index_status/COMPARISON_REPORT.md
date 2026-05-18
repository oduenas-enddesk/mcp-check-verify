# `qb_index_status` — MCP self-consistency check

`qb_index_status` reports the document counts and storage size of
each Azure AI Search index that backs the MCP's full-text search
datasets. There is no QBO web equivalent.

## Behavior verified

### Test 1 — Empty / freshly-created indexes

`mcp-responses/01_initial_status.md`:

| Dataset | Documents | Storage |
|---|---|---|
| general_ledger | 0 | 0.0 KB |
| transaction_list | 0 | 0.0 KB |
| profit_and_loss_detail | 0 | 0.0 KB |
| purchase | 0 | 0.0 KB |
| deposit | Not indexed | — |
| invoice | Not indexed | — |

The tool correctly distinguishes:
- **0 docs** → index exists, just empty
- **Not indexed** → index does not exist on Azure yet

### Test 2 — After successful `qb_index_dataset` calls

`mcp-responses/02_after_indexing.md`:

| Dataset | Documents | Storage |
|---|---|---|
| general_ledger | 353 | 256.8 KB |
| transaction_list | 157 | 189.6 KB |
| profit_and_loss_detail | 128 | 178.4 KB |
| purchase | 36 | 157.6 KB |
| deposit | Not indexed | — |
| invoice | Not indexed | — |

The new document counts exactly match the indexing reports
(`qb_index_dataset` returned 353 / 157 / 128 / 36 respectively —
see `qb_index_dataset/mcp-responses/`). `deposit` and `invoice`
remain "Not indexed" because their Azure index creation was
rejected by the 15-index quota.

> Note: when polled within ~5 seconds of an indexing call the
> document counts can lag at 0 — Azure Search's stats endpoint is
> eventually consistent. We waited ~30 seconds before the second
> capture and counts were correct.

## Conclusion

`qb_index_status` accurately reflects the live Azure AI Search index
state and pairs cleanly with `qb_index_dataset`'s output. No
discrepancies.
