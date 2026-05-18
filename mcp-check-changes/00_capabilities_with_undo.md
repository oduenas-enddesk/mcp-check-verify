# `qb_capabilities` — full output after qb_undo deploy

Captured 2026-05-16 16:37 UTC against the deployed MCP at
`https://demo-quickbooks.ledgergpt.ai/mcp` after pushing the snapshot +
undo system. Confirms the new "Undo — `qb_undo`" section and coverage
matrix are live.

## Reports — `qb_report`

- **AccountList** — Chart of accounts with types, subtypes, and current balances
- **AccountListDetail** — Detailed account list (alias of AccountList)
- **AgedPayableDetail** — AP aging with individual open bills
- **AgedPayables** — AP aging summary by vendor (Current → 91+ days)
- **APAgingDetail** — Alias of AgedPayableDetail
- **APAgingSummary** — Alias of AgedPayables
- **AgedReceivableDetail** — AR aging with individual open invoices
- **AgedReceivables** — AR aging by customer (Current → 91+ days)
- **ARAgingDetail** — Alias of AgedReceivableDetail
- **ARAgingSummary** — Alias of AgedReceivables
- **BalanceSheet** — Assets, Liabilities, and Equity snapshot
- **CashFlow** — Operating, Investing, Financing activity
- **ClassSales** — Sales totalled by class/category
- **SalesByClassSummary** — Alias of ClassSales
- **CustomerBalance** — Outstanding balance per customer
- **CustomerBalanceDetail** — Open transactions per customer
- **CustomerIncome** — Income & expenses per customer with net income
- **CustomerSales** — Sales totalled per customer
- **SalesByCustomer** — Alias of CustomerSales
- **DepartmentSales** — Sales totalled by department/location
- **SalesByDepartment** — Alias of DepartmentSales
- **GeneralLedger** — Posting register grouped by account (LARGE — use qb_index_dataset + qb_search)
- **InventoryValuationDetail** — Per-transaction inventory valuation
- **InventoryValuationSummary** — Inventory value and avg. cost per item
- **ItemSales** — Sales by product/service with COGS and margin
- **SalesByProduct** — Alias of ItemSales
- **JournalReport** — All journal entries posted to the books
- **ProfitAndLoss** — Income statement: revenue / expenses / net income
- **ProfitAndLossDetail** — Detailed P&L (LARGE — use qb_index_dataset + qb_search)
- **TrialBalance** — Trial balance with debit and credit totals
- **TransactionList** — Complete transaction list (LARGE — use qb_index_dataset + qb_search)
- **TransactionListByCustomer** — Transactions grouped by customer
- **TransactionListByVendor** — Transactions grouped by vendor
- **TransactionListWithSplits** — Transactions with full split detail
- **VendorBalance** — Outstanding balance per vendor
- **VendorBalanceDetail** — Open transactions per vendor
- **VendorExpenses** — Total expenses per vendor

## Query — `qb_query`

| Entity | Postman name |
|---|---|
| account | Account |
| bill | Bill |
| billpayment | BillPayment |
| budget | Budget |
| class | Class |
| companycurrency | CompanyCurrency |
| companyinfo | CompanyInfo |
| creditcardpayment | CreditCardPayment |
| creditmemo | CreditMemo |
| customer | Customer |
| customertype | CustomerType |
| department | Department |
| deposit | Deposit |
| employee | Employee |
| estimate | Estimate |
| invoice | Invoice |
| item | Item |
| journalentry | JournalEntry |
| payment | Payment |
| paymentmethod | PaymentMethod |
| preferences | Preferences |
| purchase | Purchase |
| purchaseorder | PurchaseOrder |
| recurringtransaction | RecurringTransaction |
| refundreceipt | RefundReceipt |
| reimbursecharge | ReimburseCharge |
| salesreceipt | SalesReceipt |
| taxagency | TaxAgency |
| taxclassification | TaxClassification |
| taxcode | TaxCode |
| taxrate | TaxRate |
| term | Term |
| timeactivity | TimeActivity |
| transfer | Transfer |
| vendor | Vendor |
| vendorcredit | VendorCredit |

## Read by ID — `qb_read`

| Entity | Postman name |
|---|---|
| account | Account |
| bill | Bill |
| billpayment | BillPayment |
| customer | Customer |
| invoice | Invoice |
| paymentmethod | PaymentMethod |
| preferences | Preferences |
| recurringtransaction | RecurringTransaction |
| salesreceipt | SalesReceipt |
| taxagency | TaxAgency |
| taxclassification | TaxClassification |
| taxcode | TaxCode |
| taxrate | TaxRate |
| term | Term |
| vendor | Vendor |

## Create — `qb_create`

> `item` create is verified for Type=Inventory|Service|NonInventory only — Category creation failed in the sandbox.

| Entity | Postman name |
|---|---|
| account | Account |
| bill | Bill |
| class | Class |
| creditmemo | CreditMemo |
| customer | Customer |
| department | Department |
| deposit | Deposit |
| employee | Employee |
| estimate | Estimate |
| invoice | Invoice |
| item | Item |
| journalentry | JournalEntry |
| payment | Payment |
| paymentmethod | PaymentMethod |
| purchase | Purchase |
| purchaseorder | PurchaseOrder |
| salesreceipt | SalesReceipt |
| taxagency | TaxAgency |
| term | Term |
| timeactivity | TimeActivity |
| transfer | Transfer |
| vendor | Vendor |
| vendorcredit | VendorCredit |

## Update — `qb_update`

> Use `sparse: true` for partial updates (verified for `customer`); omit it for full-replacement updates (verified for `account`, `bill`, `salesreceipt`, `term`, `timeactivity`).

| Entity | Postman name |
|---|---|
| account | Account |
| bill | Bill |
| customer | Customer |
| salesreceipt | SalesReceipt |
| term | Term |
| timeactivity | TimeActivity |

## Delete — `qb_delete`

| Entity | Postman name |
|---|---|
| bill | Bill |
| billpayment | BillPayment |
| timeactivity | TimeActivity |

## Special endpoints

- **`qb_company_info`** — `/api/companyinfo`, `/api/preferences`, `/api/companycurrency/query`
- **`qb_change_data_capture`** — `/api/cdc?company_id=&entities=&changedSince=`
- **`qb_batch`** — `/api/batch` (run create/update/delete/query in one round-trip)
- **`qb_set_tax_rate`** — `/api/taxservice/taxcode` (attach a TaxRate to a TaxCode)

## Undo — `qb_undo`

Every QBO-mutating tool (qb_create, qb_update, qb_delete, qb_batch, qb_set_tax_rate) records a snapshot before the write and returns a `__change_id` in the response. Pass that change_id to `qb_undo` (with `confirm: true`) to reverse the change. QBO has no native rollback, so qb_undo replays the appropriate reverse action via the verified API surface. Coverage matrix:

| Original tool | Entity class | Undo strategy | Notes |
|---|---|---|---|
| qb_create | transactions in DELETE_ENTITIES (bill, timeactivity) | hard-delete | Full reversal. |
| qb_create | master records in {account, customer, term} | soft-delete (Active=false) | QBO does not allow hard-delete of master records. |
| qb_create | every other entity (class, department, employee, item, paymentmethod, vendor, taxagency, creditmemo, deposit, estimate, invoice, journalentry, payment, purchase, purchaseorder, salesreceipt, transfer, vendorcredit) | manual_required | No verified delete/update path — remediate in QBO web UI. |
| qb_update | account, bill, customer, salesreceipt, term, timeactivity | sparse field-scoped revert (default) or full_replace | customer is sparse-only. Conflict detection refuses if other fields moved on since (force=true bypasses). |
| qb_delete | bill, timeactivity | recreate via qb_create | New record gets a NEW Id; linked records (e.g. payments) are orphaned. |
| qb_delete | billpayment | manual_required | No verified BillPayment create on the proxy. |
| qb_batch | (mixed) | per-item undo in REVERSE order | qb_undo refuses to mass-reverse a batch — undo each per-item change_id manually. |
| qb_set_tax_rate | TaxCode + TaxRate(s) | manual_required | Neither in DELETE_ENTITIES nor UPDATE_ENTITIES — snapshot stored for forensic reference only. |

Safety rails: `confirm: true` is required; snapshots older than UNDO_MAX_AGE_HOURS (default 24) need `force: true`; already-undone changes need `force: true`. Every undo is itself snapshotted (so you can undo an undo).

## Large-dataset search

- **`qb_index_dataset`** — sync one of: general_ledger, transaction_list, profit_and_loss_detail, purchase, deposit, invoice
- **`qb_search`** — query an indexed dataset with full-text + filters
- **`qb_index_status`** — show document counts per index
