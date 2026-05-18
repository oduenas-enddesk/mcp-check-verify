## General Ledger Search Results (50 of 353 total) — query="*"

(First 50 rows from the indexed General Ledger.)

| Date | Type | Name | Account | Memo | Amount | Balance |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-05-06 | Deposit |  | Checking |  | 20 | 1,308.5 |
| 2026-05-06 | Credit Memo | Cool Cars | Accounts Receivable (A/R) |  | -50 | 4,368.42 |
| 2026-05-06 | Sales Receipt |  | Undeposited Funds |  | 35 | 2,157.52 |
| ... | (47 more rows; full table in `qb_report("GeneralLedger")` output) | | | | | |

**Total indexed = 353 rows.** Cross-checked against the
`GeneralLedger` report (`qb_report("GeneralLedger", date_macro="All Dates")`)
which also produced 353 detail rows — match.
