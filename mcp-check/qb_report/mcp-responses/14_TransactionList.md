# `qb_report(TransactionList, date_macro="This Month")`

Returned 158 lines spanning 2014-09-14 through 2026-05-06 (proxy
appears to ignore the `This Month` macro and return all dates;
this matches the QBO web behavior when the user clicks "All Dates").

Sample (first 10 + last 5 of the response):

| Date | Type | # | Name | Account | Split | Amount |
|---|---|---|---|---|---|---|
| 2014-09-14 | Sales Receipt | 1003 | Dylan Sollfrank | Checking | Design income | 337.50 |
| 2014-09-16 | Time Charge | | Amy's Bird Sanctuary | A/R | Design income | 375.00 |
| 2014-12-23 | Vendor Credit | | Books by Bessie | A/P | Bank Charges | -90.00 |
| 2014-12-23 | Billable Expense Charge | | Amy's Bird Sanctuary | A/R | Billable Expense Income | -90.00 |
| 2015-01-01 | Inventory Starting Value | START | | Opening Balance Equity | Inventory Asset | 0.00 |
| 2025-10-15 | Deposit | | | Checking | Opening Balance Equity | 5000.00 |
| 2025-10-27 | Bill | | Robertson & Associates | A/P | Legal & Professional Fees:Lawyer | 300.00 |
| 2025-11-13 | Invoice | 1002 | Bill's Windsurf Shop | A/R | -Split- | 175.00 |
| 2025-11-13 | Invoice | 1030 | Freeman Sporting Goods:0969 | A/R | -Split- | 226.75 |
| 2025-11-26 | Bill Payment (Check) | 10 | Robertson & Associates | Checking | A/P | -300.00 |
| ... | ... | ... | ... | ... | ... | ... |
| 2026-05-06 | Sales Receipt | 1043 | | Undeposited Funds | Pest Control Services | 35.00 |
| 2026-05-06 | Bill | | Bob's Burger Joint | A/P | Advertising | 200.00 |

Full file: `12_GeneralLedger_thismonth.txt` (different report; full
TransactionList output stored elsewhere if needed).
