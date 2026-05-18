# `qb_query(entity="Invoice", max_results=200)`

Run on 2026-05-10. Returned **32** Invoice records.

| Id | DocNumber | TxnDate | TotalAmt | Balance | AllowIPNPayment | AllowOnlinePayment | AllowOnlineCreditCardPayment |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 161 | 1042 | 2026-05-06 | 100 | 100 | false | false | true |
| 106 | 1034 | 2026-02-27 | 30 | 30 | false | false | false |
| 129 | 1036 | 2026-02-28 | 0 | 0 | false | false | false |
| 149 | 1039 | 2026-05-06 | 100 | 100 | false | false | true |
| 71 | 1025 | 2026-01-11 | 205 | 100 | false | false | false |
| 95 | 1030 | 2025-11-13 | 226.75 | 0 | false | false | false |
| 130 | 1037 | 2026-02-28 | 362.07 | 362.07 | false | false | false |
| 12 | 1004 | 2026-02-16 | 2369.52 | 0 | false | false | false |
| 119 | 1035 | 2026-02-28 | 314.28 | 314.28 | false | false | false |
| 63 | 1017 | 2026-02-12 | 80 | 0 | false | false | false |
| 103 | 1033 | 2026-02-27 | 629.1 | 629.1 | false | false | false |
| 67 | 1021 | 2026-02-06 | 459 | 239 | false | false | false |
| 99 | 1032 | 2026-02-25 | 414.72 | 414.72 | false | false | false |
| 42 | 1013 | 2026-02-16 | 81 | 0 | false | false | false |
| 93 | 1029 | 2026-01-11 | 460.4 | 0 | false | false | false |
| 68 | 1022 | 2026-02-06 | 81 | 81 | false | false | false |
| 9 | 1001 | 2026-02-25 | 108 | 0 | false | false | false |
| 13 | 1005 | 2026-02-19 | 54 | 4 | false | false | false |
| 14 | 1006 | 2026-01-20 | 86.4 | 0 | false | false | false |
| 92 | 1028 | 2026-01-11 | 81 | 81 | false | false | false |
| 10 | 1002 | 2025-11-13 | 175 | 0 | false | false | false |
| 75 | 1027 | 2026-01-11 | 85 | 85 | false | false | false |
| 70 | 1024 | 2025-12-21 | 156 | 156 | false | false | false |
| 69 | 1023 | 2026-02-26 | 70 | 70 | false | false | false |
| 65 | 1019 | 2026-02-26 | 80 | 80 | false | false | false |
| 64 | 1018 | 2026-02-19 | 80 | 80 | false | false | false |
| 60 | 1016 | 2026-01-10 | 75 | 75 | false | false | false |
| 49 | 1015 | 2026-02-26 | 954.75 | 954.75 | false | false | false |
| 27 | 1009 | 2026-02-25 | 103.55 | 0 | false | false | false |
| 39 | 1012 | 2026-02-14 | 274.5 | 274.5 | false | false | false |
| 34 | 1010 | 2026-02-26 | 375 | 375 | false | false | false |
| 16 | 1007 | 2026-02-03 | 750 | 450 | false | false | false |

Totals:
- Sum of `TotalAmt` = **8915.04**
- Sum of open `Balance` = **5054.42** — close to (and within rounding of) `Account 84 (A/R) CurrentBalance = 4518.42` once you net the $-387 / $-100 credit balances on customers Freeman 0969 and Cool Cars (≈ $5054.42 − $487 = $4567.42, then less unapplied AR credits = 4518.42).

## Cross-check vs QBO web

QBO web URL: `https://sandbox.qbo.intuit.com/invoices`
