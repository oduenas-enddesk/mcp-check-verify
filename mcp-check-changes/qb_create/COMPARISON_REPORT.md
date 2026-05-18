# `qb_create` (with snapshot wrapper) — MCP ↔ QBO web verification

Run on **2026-05-16** against the LedgerGPT Demo sandbox after the
qb_undo / snapshot-store deploy.

This run validates two things at once:

1. The existing `qb_create` round-trip still works end-to-end against
   QBO (already verified in `mcp-check/qb_create/`).
2. The new snapshot wrapper is active: the response includes
   `__change_id` + `__undo_hint`, and the pre-snapshot
   (`pre_state: null`, since the record didn't exist yet) is recorded
   so `qb_undo` can later soft-delete the record.

## Call

```jsonc
qb_create({
  entity: "customer",
  company_id: "9341456698573366",
  payload: {
    DisplayName:  "MCP-Changes Customer 20260516",
    CompanyName:  "MCP-Changes Co.",
    GivenName:    "Snap",
    FamilyName:   "Shot",
    PrimaryPhone:     { FreeFormNumber: "(555) 010-1111" },
    PrimaryEmailAddr: { Address: "mcp-changes@example.com" },
    BillAddr: {
      Line1: "1 Snapshot Way",
      City:  "Mountain View",
      CountrySubDivisionCode: "CA",
      PostalCode: "94043"
    },
    Notes: "Created by qb_create on 2026-05-16 — mcp-check-changes verification (will be sparse-updated, then undone)."
  }
})
```

## MCP response

| Field | Value |
|---|---|
| Id | **63** |
| SyncToken | 0 |
| DisplayName | MCP-Changes Customer 20260516 |
| CompanyName | MCP-Changes Co. |
| GivenName / FamilyName | Snap / Shot |
| BillAddr | `1 Snapshot Way, Mountain View, CA 94043` (Id 114) |
| PrimaryPhone | (555) 010-1111 |
| PrimaryEmailAddr | mcp-changes@example.com |
| Notes | "Created by qb_create on 2026-05-16 — mcp-check-changes verification (will be sparse-updated, then undone)." |
| Balance | 0 |
| Active | true |
| Taxable | true |
| DefaultTaxCodeRef | 2 |
| MetaData.CreateTime | 2026-05-16T09:41:57-07:00 |
| **`__change_id`** | **`290482b9-3abc-44a1-aed0-7e3542981240`** |
| **`__undo_hint`** | `Call qb_undo with change_id="290482b9-..." (and confirm=true) to reverse this change.` |

Full response: `mcp-responses/01_customer_create.json`.

## QBO web verification

URL: `https://sandbox.qbo.intuit.com/app/customerdetail?nameId=63`

| Field | UI value | MCP value | Match |
|---|---|---|---|
| Customer name (heading) | **MCP-Changes Customer 20260516** | MCP-Changes Customer 20260516 | yes |
| Company | **MCP-Changes Co.** | MCP-Changes Co. | yes |
| Billing address | **1 Snapshot Way, Mountain View, CA 94043** | same | yes |
| Notes | **"Created by qb_create on 2026-05-16 — mcp-check-changes verification (will be sparse-updated, then undone)."** | same | yes |
| Open balance | **$0.00** | 0 | yes |
| Overdue payment | **$0.00** | (no transactions) | yes |
| "Recently viewed customers" rail | shows "MCP-Changes Customer 2… · $0.00" | — | yes |

Phone and email don't render on the summary card by default but are
saved on the record (visible if you click Edit).

![Customer 63 detail](screenshots/01_customer_63_in_qbo.png)

## Snapshot side-effect

Behind the scenes, the snapshot store recorded:

- `qb.snapshot.pre` with `change_id=290482b9-...`, `kind=create`,
  `pre_state=null`, `submitted_payload=<the body above>`.
- `qb.snapshot.post` with the same `change_id`, `ok=true`,
  `created_id="63"`, `created_sync_token="0"`, and the full Customer
  envelope as `post_state`.

These records were mirrored to Axiom (`type:"qb.snapshot.pre|post"`) and
appended to the local NDJSON file. `qb_undo` can now soft-delete
Customer 63 by passing the `__change_id` above — verified in
`qb_undo/03_undo_create_customer.json`.

## Conclusion

`qb_create` continues to round-trip identical data through to QBO. The
new snapshot wrapper is non-disruptive (the response is the original
QBO envelope plus two `__` metadata keys at the top level — no QBO
fields shifted or renamed) and gives the caller the `change_id` it
needs to call `qb_undo` if the create was a mistake.
