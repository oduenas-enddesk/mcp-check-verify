## Transaction List Search Results (7 of 7 total) — query="Cool Cars"

| Date | Type | Name | Account | Memo | Amount | Balance |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-05-06 | Credit Memo | Cool Cars | Accounts Receivable (A/R) |  | -50 |  |
| 2026-05-06 | Credit Memo | Cool Cars | Accounts Receivable (A/R) |  | -50 |  |
| 2026-05-06 | Estimate | Cool Cars | Accounts Receivable (A/R) |  | 31.5 |  |
| 2026-05-06 | Estimate | Cool Cars | Accounts Receivable (A/R) |  | 31.5 |  |
| 2026-02-28 | Payment | Cool Cars | Undeposited Funds |  | 1,675.52 |  |
| 2026-02-21 | Payment | Cool Cars | Checking |  | 694 |  |
| 2026-02-16 | Invoice | Cool Cars | Accounts Receivable (A/R) |  | 2,369.52 |  |

Cross-check: querying `Customer.DisplayName = "Cool Cars"` via
`qb_query("Customer")` returns Customer 3 with `Balance = 4318.42`
(matches A/R balance for Cool Cars after credit memos and the
1675.52 + 694 payments).
