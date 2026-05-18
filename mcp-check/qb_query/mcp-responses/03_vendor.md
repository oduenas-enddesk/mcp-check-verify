# `qb_query(entity="Vendor", max_results=200, include_inactive=false)`

Run on 2026-05-10. Returned **28** active Vendor records.

| Id | DisplayName | CompanyName | Balance | Vendor1099 | Active | domain | sparse |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 56 | Bob's Burger Joint |  | 400 | false | true | QBO | false |
| 30 | Books by Bessie | Books by Bessie | -180 | false | true | QBO | false |
| 31 | Brosnahan Insurance Agency | Brosnahan Insurance Agency | 241.23 | true | true | QBO | false |
| 32 | Cal Telephone | Cal Telephone | 56.5 | false | true | QBO | false |
| 33 | Chin's Gas and Oil | Chin's Gas and Oil | 0 | false | true | QBO | false |
| 34 | Cigna Health Care | Cigna Health Care | 0 | false | true | QBO | false |
| 35 | Computers by Jenni | Computers by Jenni | 0 | false | true | QBO | false |
| 61 | Dianne's Auto Shop | Dianne's Auto Shop | 0 | false | true | QBO | false |
| 36 | Diego's Road Warrior Bodyshop | Diego's Road Warrior Bodyshop | 755 | false | true | QBO | false |
| 37 | EDD | EDD | 0 | false | true | QBO | false |
| 38 | Ellis Equipment Rental | Ellis Equipment Rental | 0 | false | true | QBO | false |
| 39 | Fidelity | Fidelity | 0 | false | true | QBO | false |
| 40 | Hall Properties | Hall Properties | 0 | false | true | QBO | false |
| 41 | Hicks Hardware | Hicks Hardware | 0 | false | true | QBO | false |
| 42 | Lee Advertising | Lee Advertising | 0 | false | true | QBO | false |
| 43 | Mahoney Mugs | Mahoney Mugs | 0 | false | true | QBO | false |
| 44 | Met Life Dental | Met Life Dental | 0 | false | true | QBO | false |
| 45 | National Eye Care | National Eye Care | 0 | false | true | QBO | false |
| 46 | Norton Lumber and Building Materials | Norton Lumber and Building Materials | 205 | false | true | QBO | false |
| 48 | PG&E | PG&E | 86.44 | false | true | QBO | false |
| 47 | Pam Seitz | Pam Seitz, CPA | 0 | false | true | QBO | false |
| 49 | Robertson & Associates | Robertson & Associates | 0 | false | true | QBO | false |
| 58 | Smallville Tools |  | 0 | false | true | QBO | false |
| 57 | Squeaky Kleen Car Wash |  | 0 | false | true | QBO | false |
| 50 | Tania's Nursery | Tania's Nursery | 0 | false | true | QBO | false |
| 51 | Tim Philip Masonry | Tim Philip Masonry | 0 | false | true | QBO | false |
| 52 | Tony Rondonuwu |  | 0 | false | true | QBO | false |
| 53 | United States Treasury |  | 0 | false | true | QBO | false |

Total open A/P (sum of `Balance` column): **1564.17** — matches `Account 33 (Accounts Payable) CurrentBalance = -1564.17` from `qb_query(Account)`.

## Cross-check vs QBO web

QBO web URL: `https://sandbox.qbo.intuit.com/expenses?tab=vendors`
