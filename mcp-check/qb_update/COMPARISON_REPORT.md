# `qb_update` — MCP ↔ QBO web verification

Run on **2026-05-10**.

`qb_update` wraps `POST /api/{entity}/update` for the 12 entity types
that returned HTTP 200 in the original quick-check. It supports a
`sparse` flag — when `sparse=true` the proxy sends a sparse update
(QBO API: `?operation=update&sparse=true`) so only the fields you pass
are changed, and every other field on the record is preserved.

## Call

```jsonc
qb_update({
  "entity": "Customer",
  "sparse": true,
  "payload": {
    "Id":         "62",
    "SyncToken":  "0",
    "Notes":      "UPDATED via qb_update on 2026-05-10 — sparse update test.",
    "PrimaryPhone": { "FreeFormNumber": "(555) 010-9999" }
  }
})
```

This sends only `Notes` + `PrimaryPhone` (plus the required
`Id`/`SyncToken`); `CompanyName`, `GivenName`, `FamilyName`,
`BillAddr`, `PrimaryEmailAddr`, `Active`, `Taxable`, etc. should
all remain unchanged.

## MCP response

| Field | Before (qb_create) | After (qb_update) | Behaviour |
|---|---|---|---|
| Id | 62 | 62 | unchanged |
| SyncToken | "0" | **"1"** | bumped (expected) |
| Notes | "Created by qb_create on 2026-05-10 …" | **"UPDATED via qb_update on 2026-05-10 — sparse update test."** | changed |
| PrimaryPhone.FreeFormNumber | (555) 010-2026 | **(555) 010-9999** | changed |
| CompanyName | MCP Check Co. | MCP Check Co. | preserved |
| GivenName | MCP | MCP | preserved |
| FamilyName | Check | Check | preserved |
| DisplayName | MCP Check Customer 20260510 | MCP Check Customer 20260510 | preserved |
| BillAddr | 1 Verification Way, Mountain View, CA 94043 | 1 Verification Way, Mountain View, CA 94043 | preserved |
| PrimaryEmailAddr | mcp-check@example.com | mcp-check@example.com | preserved |
| Active | true | true | preserved |
| Balance | 0 | 0 | preserved |
| Taxable | true | true | preserved |
| MetaData.LastUpdatedTime | 20:15:25 | **20:18:47** | bumped |

Full response: `mcp-responses/01_customer_update.json`.

## QBO web verification

URL: `/app/customerdetail?nameId=62`

The Notes panel on the customer detail page now reads:

> **UPDATED via qb_update on 2026-05-10 — sparse update test.**

(was previously "Created by qb_create on 2026-05-10 …").

All other fields are unchanged in the UI:

- Customer name (heading): **MCP Check Customer 20260510** ✓
- Company: **MCP Check Co.** ✓
- Billing address: **1 Verification Way, Mountain View, CA 94043** ✓
- Open balance: **$0.00** ✓

The phone number (`(555) 010-9999`) doesn't render on the summary
card by default — you'd see it via Edit → Contact info — but it
is persisted in the API record (verified in the MCP response above).

![Customer 62 after update](screenshots/01_customer_62_after_update.png)

## Conclusion

`qb_update` with `sparse=true` correctly:

1. Replaces only the fields you pass (Notes, Phone).
2. Leaves all other fields untouched (Company, Address, Email,
   etc.).
3. Bumps `SyncToken` and `LastUpdatedTime` as required by the QBO API
   for optimistic-concurrency.

Behavior matches the QBO API spec and is reflected immediately in the
QBO web UI.
