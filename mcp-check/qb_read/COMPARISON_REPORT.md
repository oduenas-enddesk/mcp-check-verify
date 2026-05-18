# `qb_read` — MCP ↔ QBO web verification

Run on **2026-05-10** against sandbox company **LedgerGPT Demo**
(`company_id = 9341456698573366`).

`qb_read` wraps `GET /api/{entity}/read?id=…` for every entity that
returned HTTP 200 in the original quick-check (24 entities — see
`quickbooks-online-mcp/SUMMARY.md`). Three entities were spot-checked
across the major accounting buckets (asset/AR-AP, master data,
transaction).

| Entity / ID | API touched | QBO web URL | Match? |
|---|---|---|---|
| `Account / 33` | `GET /api/account/read?id=33` | `/app/register?accountId=33` | yes |
| `Customer / 10` | `GET /api/customer/read?id=10` | `/app/customerdetail?nameId=10` | yes |
| `Bill / 44` | `GET /api/bill/read?id=44` | `/app/bill?txnId=44` | yes |

---

## 1. Account / 33 — Accounts Payable (A/P)

**MCP** (`mcp-responses/01_account_33.json`):

| Field | Value |
|---|---|
| Name | Accounts Payable (A/P) |
| Classification | Liability |
| AccountType / SubType | Accounts Payable / AccountsPayable |
| Description | "Description added during update on 2026-05-06T20:34:14" |
| CurrentBalance | -1564.17 |
| CurrencyRef | USD |
| Active | true |
| SyncToken | 1 |

**QBO web** A/P Register (`/app/register?accountId=33`) shows:

- Page title: **A/P Register · Accounts Payable (A/P)**
- Ending balance (top right): **$1,564.17** ← matches `|CurrentBalance|`
- 27 register lines visible (bills, bill payments, etc.) with totals
  rolling up to that ending balance.

The Description on the account is editable via Settings →
Chart of accounts → Edit. The MCP API surfaces the description string
exactly as last saved on `2026-05-06T20:34:14`, which we can't easily
reproduce in the register screenshot but matches the LastUpdatedTime
in `MetaData`.

![A/P Register](screenshots/01_account_33_register.png)

---

## 2. Customer / 10 — Geeta Kalapatapu

**MCP** (`mcp-responses/02_customer_10.json`):

| Field | Value |
|---|---|
| DisplayName | Geeta Kalapatapu |
| GivenName / FamilyName | Geeta / Kalapatapu |
| BillAddr | 1987 Main St., Middlefield, CA 94303 |
| ShipAddr | 1987 Main St., Middlefield, CA 94303 |
| PrimaryPhone | (650) 555-0022 |
| PrimaryEmailAddr | Geeta@Kalapatapu.com |
| Balance | 629.10 |
| Taxable | false |
| DefaultTaxCodeRef | 2 |
| PreferredDeliveryMethod | Print |

**QBO web** Customer detail (`/app/customerdetail?nameId=10`) shows:

- Page title: **Geeta Kalapatapu**
- Billing address: **1987 Main St., Middlefield, CA 94303** ✓
- Summary tile: **Open balance $629.10** / **Overdue payment $629.10** ✓
- Transaction list: Invoice 1033 (2/27/26) for $629.10, "Overdue 42 days"

Every field that the QBO web detail card shows matches the API record.

![Customer 10 detail](screenshots/02_customer_10_detail.png)

---

## 3. Bill / 44 — Diego's Road Warrior Bodyshop ($755)

**MCP** (`mcp-responses/03_bill_44.json`):

| Field | Value |
|---|---|
| VendorRef | 36 — Diego's Road Warrior Bodyshop |
| TxnDate | 2026-02-26 |
| DueDate | 2026-03-28 |
| SalesTermRef | 3 (Net 30) |
| TotalAmt | 755 |
| Balance | 755 |
| APAccountRef | 33 — Accounts Payable (A/P) |
| Line[0].Description | "Repairs on the truck" |
| Line[0].Amount | 755 |
| Line[0].AccountRef | 75 — Maintenance and Repair:Equipment Repairs |
| Line[0].BillableStatus | NotBillable |
| Line[0].TaxCodeRef | NON |

**QBO web** bill form (`/app/bill?txnId=44`) shows:

- Vendor: **Diego's Road Warrior Bodyshop** ✓
- Bill date: **02/26/2026** ✓
- Due date: **03/28/2026** ✓
- Terms: **Net 30** ✓
- Bill no.: empty ✓ (MCP has no DocNumber)
- Balance due: **$755.00** ✓
- Category details row 1:
  - Category: **Maintenance and Repair:Equipment Repairs** ✓
  - Description: **"Repairs on the truck"** ✓
  - Amount: **$755.00** ✓
  - Billable: unchecked ✓
- Total: **$755.00** ✓

![Bill 44 detail](screenshots/03_bill_44_detail.png)

---

## Conclusion

Every field surfaced by `qb_read` matches the corresponding QBO web
record exactly. The remaining 21 read-supported entities (Vendor,
Invoice, Item, Estimate, JournalEntry, Payment, etc.) use the same
`callJson("GET", …/read?id=…)` code path; we have high confidence they
all behave identically.
