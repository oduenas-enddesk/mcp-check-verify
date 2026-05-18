## Purchases Search Results (5 of 5 total) — query="Hicks Hardware"

| Date | Vendor/Name | Account | Memo | Amount | Payment Type |
| --- | --- | --- | --- | --- | --- |
| 2026-03-06 | Hicks Hardware | Mastercard |  | 42.4 | CreditCard |
| 2026-02-28 | Hicks Hardware | Checking |  | 228.75 | Check |
| 2026-02-22 | Hicks Hardware | Checking |  | 215.66 | Cash |
| 2026-02-16 | Hicks Hardware | Mastercard |  | 88.09 | CreditCard |
| 2026-02-10 | Hicks Hardware | Checking |  | 24.36 | Cash |

**Sum = 42.40 + 228.75 + 215.66 + 88.09 + 24.36 = 599.26**

Cross-checked: `qb_query("Purchase")` filtered for `EntityRef = Hicks Hardware`
(Vendor 35) returns the same 5 rows summing to $599.26.
