# `qb_report(AccountList)`

87 accounts (full chart). Sample (with current balance) below.

| Account | Type | Detail Type | Balance |
|---|---|---|---|
| Checking | Bank | Checking | 1208.50 |
| Savings | Bank | Savings | 920.00 |
| Accounts Receivable (A/R) | Accounts receivable (A/R) | A/R | 4518.42 |
| MyJobs_test_4006 | Accounts receivable (A/R) | A/R | 0.00 |
| Inventory Asset | Other Current Assets | Inventory | 731.25 |
| Undeposited Funds | Other Current Assets | Undeposited Funds | 2182.52 |
| Truck | Fixed Assets | Vehicles | 13595.00 |
| Truck:Depreciation | Fixed Assets | Accumulated Depreciation | 100.00 |
| Truck:Original Cost | Fixed Assets | Vehicles | 13495.00 |
| Accounts Payable (A/P) | A/P | A/P | -1564.17 |
| Mastercard | Credit Card | Credit Card | -101.22 |
| Visa | Credit Card | Credit Card | -10.00 |
| Loan Payable | Other Current Liabilities | Other Current Liabilities | -4000.00 |
| Notes Payable | Long Term Liabilities | Other LT Liabilities | -25100.00 |
| Opening Balance Equity | Equity | Opening Balance Equity | 9337.50 |
| Retained Earnings | Equity | Retained Earnings | 0.00 |
| Design income | Income | Other Primary Income | (P&L) |
| Discounts given | Income | Discounts/Refunds Given | (P&L) |
| Landscaping Services + sub-accounts | Income | Other Primary Income | (P&L) |
| Pest Control Services | Income | Other Primary Income | (P&L) |
| Sales of Product Income | Income | Sales of Product Income | (P&L) |
| Services | Income | Service/Fee Income | (P&L) |
| Cost of Goods Sold | COGS | Supplies & Materials – COGS | (P&L) |
| Advertising / Automobile / Bank Charges / etc. | Expenses | various | (P&L) |
| Depreciation | Other Expense | Depreciation | (P&L) |

Same data as `qb_query("Account", include_inactive=true)` (92 records;
the report version drops 5 inactive accounts).
