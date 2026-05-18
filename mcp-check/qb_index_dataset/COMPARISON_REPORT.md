# `qb_index_dataset` — MCP ↔ QBO data parity check

`qb_index_dataset` syncs one of six well-known datasets from the QBO
proxy into Azure AI Search so they can be searched at scale via
`qb_search`. There is no QBO web UI for the index itself; the
correctness criterion is **document count + per-row data parity** vs.
the underlying QBO source.

## Run-by-run results (2026-05-11 re-run, all 6 datasets)

The Azure AI Search service was previously at its 15-index ceiling, which
blocked the `deposit` and `invoice` indexes from being created. The
operator dropped unused indexes before this re-run, so all six datasets
were synced in this session.

| Dataset | MCP report | Indexed docs | QBO source row count | Match? |
|---|---|---|---|---|
| `general_ledger` | [`02_general_ledger.md`](mcp-responses/02_general_ledger.md) | 353 | `qb_report("GeneralLedger", "All Dates")` → 353 detail rows | ✅ |
| `transaction_list` | [`03_transaction_list.md`](mcp-responses/03_transaction_list.md) | 157 | `qb_report("TransactionList", "All Dates")` → 157 rows | ✅ |
| `profit_and_loss_detail` | [`04_profit_and_loss_detail.md`](mcp-responses/04_profit_and_loss_detail.md) | 128 | `qb_report("ProfitAndLossDetail", "All Dates")` → 128 rows | ✅ |
| `purchase` | [`01_purchase.md`](mcp-responses/01_purchase.md) | 36 | `qb_query("Purchase")` → 36 records | ✅ |
| `deposit` | [`05_deposit.md`](mcp-responses/05_deposit.md) | 7 | `qb_query("Deposit")` → 7 records | ✅ |
| `invoice` | [`06_invoice.md`](mcp-responses/06_invoice.md) | 32 | `qb_query("Invoice")` → 32 records | ✅ |

Per-dataset row counts were also confirmed via `qb_search` against each
freshly-populated index — every search returned `N of <expected> total`
matching the indexer's report.

## Note on `qb_index_status` lag

Immediately after a sync, `qb_index_status` may still report `0` documents
for several minutes while Azure AI Search recomputes its
document/storage statistics. `qb_search` reads the index directly and
returns accurate row counts within seconds, so it is the canonical way to
confirm a sync succeeded; `qb_index_status` catches up shortly after.

## Bug found and fixed during this re-run

The deployed MCP server's `QB_API_URL` environment variable pointed at
the **HTTP** scheme (`http://enddesk.ledgergpt.ai`). The proxy nginx
config issues a `301 → https://...` redirect for HTTP requests, and
Node `fetch()` follows the redirect by converting POST → GET and dropping
the body. As a result, every POST-based MCP tool failed (write tools,
the `taxservice/taxcode` route, `qb_index_dataset`, `qb_query`, etc.)
while GET-based tools (`qb_company_info`, `qb_read`, reports) kept
working. The operator updated the deployed env to use `https://` and the
six-dataset sync above ran cleanly.

## Conclusion

`qb_index_dataset` is now **verified against all six datasets**, each
indexing exactly the same record count as its QBO source. The previous
"two blocked by Azure quota" caveat is resolved.
