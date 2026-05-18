# QuickBooks MCP capabilities
_Exported on 5/11/2026 at 18:54:55 EDT from Cursor (3.3.30)_

---

**User**

quickbooks mcp, please tell me your capabilities

---

**Cursor**

Here's what the QuickBooks MCP can do against the LedgerGPT Demo sandbox. Every capability below is backed by an EndDesk-proxy endpoint that returned HTTP 200 in verification.

## Reports — `qb_report`
Financial statements and lists, including:
- **P&L / Balance Sheet / Cash Flow / Trial Balance / Journal**
- **AR & AP**: `AgedReceivables`, `AgedReceivableDetail`, `AgedPayables`, `AgedPayableDetail` (plus `ARAgingSummary`/`APAgingSummary` aliases)
- **Customer**: `CustomerBalance`, `CustomerBalanceDetail`, `CustomerIncome`, `CustomerSales`
- **Vendor**: `VendorBalance`, `VendorBalanceDetail`, `VendorExpenses`
- **Sales rollups**: `ItemSales`, `ClassSales`, `DepartmentSales` (each has a `SalesBy…` alias)
- **Inventory**: `InventoryValuationSummary`, `InventoryValuationDetail`
- **Transaction lists**: `TransactionList`, `TransactionListByCustomer`, `TransactionListByVendor`, `TransactionListWithSplits`
- **Account list**: `AccountList` / `AccountListDetail`
- **Large reports** (`GeneralLedger`, `ProfitAndLossDetail`, `TransactionList`) → use `qb_index_dataset` + `qb_search`

## CRUD on entities
- **`qb_query`** (35+ entities): account, bill, billpayment, budget, class, companycurrency, companyinfo, creditcardpayment, creditmemo, customer, customertype, department, deposit, employee, estimate, invoice, item, journalentry, payment, paymentmethod, preferences, purchase, purchaseorder, recurringtransaction, refundreceipt, reimbursecharge, salesreceipt, taxagency, taxclassification, taxcode, taxrate, term, timeactivity, transfer, vendor, vendorcredit
- **`qb_read`** by ID (15 entities): account, bill, billpayment, customer, invoice, paymentmethod, preferences, recurringtransaction, salesreceipt, taxagency, taxclassification, taxcode, taxrate, term, vendor
- **`qb_create`** (23 entities): account, bill, class, creditmemo, customer, department, deposit, employee, estimate, invoice, item, journalentry, payment, paymentmethod, purchase, purchaseorder, salesreceipt, taxagency, term, timeactivity, transfer, vendor, vendorcredit (item create verified for Inventory/Service/NonInventory only)
- **`qb_update`**: account, bill, customer, salesreceipt, term, timeactivity (use `sparse: true` for partial updates, e.g. customer)
- **`qb_delete`**: bill, billpayment, timeactivity

## Special endpoints
- **`qb_company_info`** — company info, preferences, and configured currencies
- **`qb_change_data_capture`** — `/api/cdc` polling for entities changed since a timestamp
- **`qb_batch`** — bundle create/update/delete/query into a single round-trip
- **`qb_set_tax_rate`** — attach a `TaxRate` to a `TaxCode`

## Large-dataset search
- **`qb_index_dataset`** — sync one of `general_ledger`, `transaction_list`, `profit_and_loss_detail`, `purchase`, `deposit`, `invoice`
- **`qb_search`** — full-text + filtered search over an indexed dataset
- **`qb_index_status`** — document counts per index

Want me to run any of these (e.g., pull the latest P&L, list overdue invoices, or create a customer)?

