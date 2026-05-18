# `qb_create` — MCP ↔ QBO web verification

Run on **2026-05-10**.

`qb_create` wraps `POST /api/{entity}/create` for the 18 entity types
that returned HTTP 200 in the original quick-check (Account, Bill,
Customer, Invoice, JournalEntry, Item, Vendor, … — see
`quickbooks-online-mcp/SUMMARY.md`).

We verified by creating one Customer end-to-end and seeing it appear
in the QBO web UI.

## Call

```jsonc
qb_create({
  "entity": "Customer",
  "payload": {
    "DisplayName":  "MCP Check Customer 20260510",
    "CompanyName":  "MCP Check Co.",
    "GivenName":    "MCP",
    "FamilyName":   "Check",
    "PrimaryPhone":     { "FreeFormNumber": "(555) 010-2026" },
    "PrimaryEmailAddr": { "Address": "mcp-check@example.com" },
    "BillAddr": {
      "Line1": "1 Verification Way",
      "City":  "Mountain View",
      "CountrySubDivisionCode": "CA",
      "PostalCode": "94043"
    },
    "Notes": "Created by qb_create on 2026-05-10 as part of MCP verification."
  }
})
```

## MCP response

The proxy returned a `Customer` envelope with:

| Field | Value |
|---|---|
| Id | **62** |
| SyncToken | 0 |
| DisplayName | MCP Check Customer 20260510 |
| CompanyName | MCP Check Co. |
| GivenName / FamilyName | MCP / Check |
| BillAddr | `1 Verification Way, Mountain View, CA 94043` (Id 113) |
| PrimaryPhone | (555) 010-2026 |
| PrimaryEmailAddr | mcp-check@example.com |
| Notes | "Created by qb_create on 2026-05-10 as part of MCP verification." |
| Balance | 0 |
| Active | true |
| Taxable | true |
| DefaultTaxCodeRef | 2 |
| MetaData.CreateTime | 2026-05-10T20:15:25-07:00 |

Full response: `mcp-responses/01_customer_create.json`.

## QBO web verification

URL: `https://sandbox.qbo.intuit.com/app/customerdetail?nameId=62`

Visible on the page:

| Field | UI value | MCP value | Match |
|---|---|---|---|
| Customer name (heading) | **MCP Check Customer 20260510** | MCP Check Customer 20260510 | yes |
| Company | **MCP Check Co.** | MCP Check Co. | yes |
| Billing address | **1 Verification Way, Mountain View, CA 94043** | same | yes |
| Notes | **"Created by qb_create on 2026-05-10 as part of MCP verification."** | same | yes |
| Open balance | **$0.00** | 0 | yes |
| Overdue payment | **$0.00** | (no transactions) | yes |
| "Recently viewed customers" rail | shows "MCP Check Customer 202… · $0.00" | — | yes |

Phone and email don't render on the summary card by default but are
saved on the record (visible if you click Edit).

![Customer 62 detail](screenshots/01_customer_62_in_qbo.png)

## Conclusion

`qb_create` round-trips identical data through to QBO. The new record
shows up immediately in the customer detail UI and on the customer
list (saved Id `62`). It will be reused by `qb_update` and finally
deactivated by `qb_delete` to demonstrate the full lifecycle.
