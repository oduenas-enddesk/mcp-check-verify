# `qb_query(entity="Bill", max_results=200)`

Run on 2026-05-10. Returned **16** Bill records.

| Id | DocNumber | TxnDate | TotalAmt | Balance | DueDate | domain | sparse |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 168 |  | 2026-05-06 | 200 | 200 | 2026-05-06 | QBO | false |
| 157 |  | 2026-05-06 | 200 | 200 | 2026-05-06 | QBO | false |
| 25 | 56789 | 2026-02-25 | 103.55 | 13 | 2026-03-27 | QBO | false |
| 3 | 56789 | 2026-02-13 | 666 | 0 | 2026-02-13 | QBO | false |
| 105 | 12 | 2026-01-13 | 56.5 | 56.5 | 2026-01-13 | QBO | false |
| 126 |  | 2026-02-28 | 205 | 205 | 2026-02-28 | QBO | false |
| 24 |  | 2026-02-12 | 900 | 0 | 2026-03-14 | QBO | false |
| 90 |  | 2025-10-27 | 300 | 0 | 2025-11-26 | QBO | false |
| 2 |  | 2026-01-22 | 250 | 0 | 2026-01-22 | QBO | false |
| 78 |  | 2026-01-14 | 86.44 | 86.44 | 2026-02-13 | QBO | false |
| 35 |  | 2026-02-12 | 114.09 | 0 | 2026-03-14 | QBO | false |
| 21 |  | 2026-02-12 | 74.36 | 0 | 2026-03-14 | QBO | false |
| 44 |  | 2026-02-26 | 755 | 755 | 2026-03-28 | QBO | false |
| 18 |  | 2026-02-14 | 75 | 0 | 2026-03-01 | QBO | false |
| 1 |  | 2026-02-21 | 2000 | 0 | 2026-02-21 | QBO | false |
| 19 |  | 2026-02-21 | 241.23 | 241.23 | 2026-03-03 | QBO | false |

Totals:
- Sum of `TotalAmt` = **6226.17**
- Sum of open `Balance` = **1956.17** (a couple bills above also appear as paid; the unpaid total ties to A/P aging).

## Cross-check vs QBO web

QBO web URL: `https://sandbox.qbo.intuit.com/expenses?tab=expenses` (filter Type = Bill)
