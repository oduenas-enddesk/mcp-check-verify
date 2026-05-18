# `qb_query("TimeActivity")` — after delete

Run on 2026-05-10 right after `qb_delete(TimeActivity, 1073741826)`.

The new TimeActivity (Id `1073741826`, dated 2026-05-10) created in
step 01 is **not present** in the result set. Only the 6 original
TimeActivity records exist:

| TxnDate | NameOf | BillableStatus | Taxable | HourlyRate | CostRate | StartTime | EndTime |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2021-02-02 | Employee | NotBillable | false | 0 | 0 | 2021-02-02T08:00:00-08:00 | 2021-02-02T17:00:00-08:00 |
| 2021-02-02 | Employee | NotBillable | false | 0 | 0 | 2021-02-02T08:00:00-08:00 | 2021-02-02T17:00:00-08:00 |
| 2026-02-26 | Employee | HasBeenBilled | false | 15 | 0 |  |  |
| 2014-09-16 | Employee | Billable | false | 75 | 0 |  |  |
| 2026-02-26 | Employee | NotBillable | false | 0 | 0 |  |  |
| 2026-02-21 | Employee | NotBillable | false | 0 | 0 |  |  |
