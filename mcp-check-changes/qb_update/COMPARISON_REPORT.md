# `qb_update` (with snapshot wrapper) — MCP ↔ QBO web verification

Run on **2026-05-16** against the LedgerGPT Demo sandbox after the
qb_undo / snapshot-store deploy.

This run validates two things at once:

1. The existing sparse-update behavior of `qb_update` still works
   (already verified in `mcp-check/qb_update/`).
2. The new snapshot wrapper:
   - calls `readEntity` first to capture the **full pre-image** of the
     record so `qb_undo` can revert sparse changes,
   - records a `qb.snapshot.pre` with `pre_state` = the full Customer
     record, `delta_fields` = `["PrimaryPhone", "Notes"]`, `sparse: true`,
   - executes the QBO sparse update,
   - records a `qb.snapshot.post` with the new SyncToken + the response,
   - returns `__change_id` + `__undo_hint` on the response.

## Call

```jsonc
qb_update({
  entity:  "customer",
  sparse:  true,
  payload: {
    Id:         "63",
    SyncToken:  "0",
    PrimaryPhone: { FreeFormNumber: "(555) 010-9999" },
    Notes:      "UPDATED via qb_update on 2026-05-16 — will be reverted by qb_undo."
  }
})
```

## MCP response — before / after

| Field | Before (`qb_create`) | After (`qb_update` sparse) | Behaviour |
|---|---|---|---|
| Id | 63 | 63 | unchanged |
| SyncToken | "0" | **"1"** | bumped |
| Notes | "Created by qb_create on 2026-05-16 …" | **"UPDATED via qb_update on 2026-05-16 — will be reverted by qb_undo."** | changed |
| PrimaryPhone.FreeFormNumber | (555) 010-1111 | **(555) 010-9999** | changed |
| CompanyName | MCP-Changes Co. | MCP-Changes Co. | preserved |
| GivenName / FamilyName | Snap / Shot | Snap / Shot | preserved |
| DisplayName | MCP-Changes Customer 20260516 | MCP-Changes Customer 20260516 | preserved |
| BillAddr | 1 Snapshot Way, Mountain View, CA 94043 | 1 Snapshot Way, Mountain View, CA 94043 | preserved |
| PrimaryEmailAddr | mcp-changes@example.com | mcp-changes@example.com | preserved |
| Active | true | true | preserved |
| Balance | 0 | 0 | preserved |
| Taxable | true | true | preserved |
| MetaData.LastUpdatedTime | 09:41:57 | **09:42:53** | bumped |
| **`__change_id`** | `290482b9-...` (the create) | **`df3a273e-445e-4028-b620-d20dacddecd1`** | NEW for the update |

Full response: `mcp-responses/01_customer_update.json`.

## QBO web verification

URL: `/app/customerdetail?nameId=63`

The Notes panel on the customer detail page now reads:

> **UPDATED via qb_update on 2026-05-16 — will be reverted by qb_undo.**

(was previously "Created by qb_create on 2026-05-16 …".)

All other fields are unchanged in the UI:

- Customer name (heading): **MCP-Changes Customer 20260516** ✓
- Company: **MCP-Changes Co.** ✓
- Billing address: **1 Snapshot Way, Mountain View, CA 94043** ✓
- Open balance: **$0.00** ✓

![Customer 63 after update](screenshots/01_customer_63_after_update.png)

## Snapshot side-effect

Behind the scenes:

- `qb.snapshot.pre` recorded with `change_id=df3a273e-...`, `kind=update`,
  `entity=Customer`, `entity_id="63"`, `sync_token="0"`,
  `delta_fields=["PrimaryPhone","Notes"]`, `sparse=true`, and
  `pre_state` = the **full** Customer record from a pre-write
  `readEntity` (so the original phone `(555) 010-1111` and original
  Notes are captured for undo).
- `qb.snapshot.post` recorded with `created_id="63"`,
  `created_sync_token="1"`, and the post-update envelope as
  `post_state` (used by `qb_undo` to detect third-party drift).

These records were mirrored to Axiom. `qb_undo` is now armed to revert
this change — verified in `qb_undo/01_undo_update_customer.json`.

## Conclusion

`qb_update sparse:true` continues to round-trip identical data through
to QBO and the new snapshot wrapper does not perturb the contract — the
response is the original QBO envelope plus `__change_id` + `__undo_hint`
at the top level. The mandatory pre-read costs one extra GET per update
but is the only way to make sparse-only entities (Customer) reversible.
