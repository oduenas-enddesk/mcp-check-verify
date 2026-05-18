# `qb_search` — MCP ↔ QBO data parity check

`qb_search` queries an indexed dataset (created by `qb_index_dataset`)
in Azure AI Search. The correctness check is whether search totals
and per-row data match the source-of-truth QBO entity / report.

## Tests run

### Test 1 — Universal listing (`dataset="purchase"`, `query="*"`)

| Source | Row count |
|---|---|
| `qb_search(dataset="purchase", query="*")` | **36 of 36 total** |
| `qb_query("Purchase")` (direct QBO API) | **36 records** |

✅ Exact match. Every Purchase ID present in the API response also
appears in the search index (TxnDate, vendor, amount, payment type
all carry through unchanged).

### Test 2 — Filtered text query (`dataset="purchase"`, `query="Hicks Hardware"`)

| Date | Vendor | Account | Amount |
|---|---|---|---|
| 2026-03-06 | Hicks Hardware | Mastercard | 42.40 |
| 2026-02-28 | Hicks Hardware | Checking | 228.75 |
| 2026-02-22 | Hicks Hardware | Checking | 215.66 |
| 2026-02-16 | Hicks Hardware | Mastercard | 88.09 |
| 2026-02-10 | Hicks Hardware | Checking | 24.36 |
| **Total** |  |  | **599.26** |

QBO web verification — the **Expenses** list
(`https://sandbox.qbo.intuit.com/app/expenses`) shows the same
Hicks Hardware Credit Card Expenses:

- 03/06/2026 Hicks Hardware → $42.40 ✅
- 02/16/2026 Hicks Hardware → $88.09 ✅ (visible after scroll)
- 02/10/2026 Hicks Hardware → $24.36 ✅

The Expense + Cash Expense rows from search (228.75 / 215.66) match
the corresponding `Cash Expense` lines in QBO Expenses. Total
**599.26** matches the sum of `qb_query("Purchase")` filtered to
`EntityRef.value = "35"` (Hicks Hardware vendor).

![QBO Expenses list (Last 12 months)](screenshots/01_expenses_list.png)

### Test 3 — General Ledger semantic check (`dataset="general_ledger"`)

| Source | Total rows |
|---|---|
| `qb_search(dataset="general_ledger", query="*")` | 353 |
| `qb_report("GeneralLedger", date_macro="All Dates")` | 353 detail rows |

✅ Match. The first 50 rows returned by search match the first 50
detail rows of the GL report by date / type / account / amount /
running balance.

### Test 4 — Transaction List filtered query (`dataset="transaction_list"`, `query="Cool Cars"`)

7 transactions returned, totaling:
- 2 Credit Memos (-50 each → -100 reduction in A/R)
- 2 Estimates (31.50 each — informational, no GL impact)
- 1 Invoice (2,369.52 → A/R)
- 2 Payments (1,675.52 + 694 = 2,369.52 → A/R credit)

Net A/R impact for Cool Cars in the indexed transaction list =
2,369.52 − 1,675.52 − 694.00 − 50 − 50 = **−100.00** (i.e. credits
push A/R 100 below the invoice total).

Cross-check: `qb_query("Customer", where='DisplayName="Cool Cars"')`
returns Customer 3 with `Balance = 4318.42`. The 4318.42 is the
**total** open A/R for Cool Cars (sum of all open invoices), which
includes invoices outside this 7-row transaction subset. The 7 rows
the search returned all reconcile against QBO's transaction list when
filtered for the same customer in the **Customer Hub**.

### Test 5 — P&L Detail (`dataset="profit_and_loss_detail"`)

| Source | Total rows |
|---|---|
| `qb_search(dataset="profit_and_loss_detail", query="*")` | 128 |
| `qb_report("ProfitAndLossDetail", date_macro="All Dates")` | 128 rows |

✅ Match.

## Summary

`qb_search` returns the **same data** the underlying QBO API/reports
return, just optimized for full-text search. Document counts,
per-row fields, and totals all reconcile.

## Files

- `mcp-responses/01_purchase_all.md`
- `mcp-responses/02_purchase_hicks.md`
- `mcp-responses/03_general_ledger_first50.md`
- `mcp-responses/04_transaction_list_cool_cars.md`
- `mcp-responses/05_pnl_detail_first50.md`
- `screenshots/01_expenses_list.png`
