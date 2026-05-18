# `qb_batch` (with snapshot wrapper) — MCP ↔ QBO web verification

Run on **2026-05-16** against the LedgerGPT Demo sandbox after the
qb_undo / snapshot-store deploy.

This run validates:

1. `qb_batch` still packs N operations into one `/api/batch` round-trip
   (already verified in `mcp-check/qb_batch/`).
2. The new snapshot wrapper:
   - records a **parent** `qb.snapshot.pre` for the batch as a whole,
   - records a **per-item** `qb.snapshot.pre` (with `parent_change_id`
     linking back) for every mutating item — capturing pre-images for
     updates / deletes via `readEntity`,
   - returns `__change_id` (parent) + `__items` (per-item array of
     `change_id`s) + `__undo_hint` on the response.

## Call

A mixed batch: one Vendor create + one Customer query.

```jsonc
qb_batch({
  items: [
    {
      bId: "bid1",
      operation: "create",
      Vendor: {
        DisplayName:      "MCP-Changes Vendor 20260516",
        CompanyName:      "MCP-Changes Vendor Co.",
        PrimaryEmailAddr: { Address: "mcp-changes-vendor@example.com" }
      }
    },
    {
      bId:   "bid2",
      Query: "SELECT Id, DisplayName, Active FROM Customer WHERE Id = '63'"
    }
  ]
})
```

## MCP response

`mcp-responses/01_batch_create_vendor_query_customer.json`.

Top-level shape:

```
{
  "BatchItemResponse": [
    { "Vendor": { ..., "Id": "64", ... }, "bId": "bid1" },
    { "QueryResponse": {}, "bId": "bid2" }
  ],
  "time": "...",
  "__change_id": "d731e459-77c4-4f26-9392-2b006411be8b",   // parent
  "__items": [
    { "bId": "bid1", "kind": "create", "entity": "Vendor",
      "entity_route": "vendor",
      "change_id": "17074097-1fe9-4edc-84b1-fb1e291c150b" }, // per-item
    { "bId": "bid2", "kind": "query" }                       // no change_id
  ],
  "__undo_hint": "Call qb_undo with change_id=\"d731e459-...\" (confirm=true) to reverse all mutating items in reverse order, or pass the per-item change_id from __items to undo just one."
}
```

Notes on the query result: `QueryResponse: {}` (empty). The Customer 63
query was issued *after* Customer 63 had been soft-deleted earlier in
the session — QBO's batch query filters out inactive customers by
default. This is QBO behavior, not an MCP bug. The query returned 200
and an empty rowset, which is the documented contract.

## QBO web verification

URL: `/app/vendordetail?nameId=64`

| Field | UI value | MCP value | Match |
|---|---|---|---|
| Vendor name (heading) | **MCP-Changes Vendor 20260516** | MCP-Changes Vendor 20260516 | yes |
| Company | **MCP-Changes Vendor Co.** | MCP-Changes Vendor Co. | yes |
| Open balance | **$0.00** | 0 | yes |
| Email | mcp-changes-vendor@example.com | same | yes |
| Vendors list rail | shows "MCP-Changes Vendor 202… · $0.00" | — | yes |

![Vendor 64 detail](screenshots/01_vendor_64_in_qbo.png)

## Snapshot + undo verification

### Parent batch undo → refused (intentional)

```jsonc
qb_undo({ change_id: "d731e459-77c4-4f26-9392-2b006411be8b", confirm: true })
```

`mcp-responses/02_undo_batch_parent_refused.json`:

```
status:   manual_required
strategy: manual
details:  "Batch contained 2 item(s). qb_undo refuses to mass-reverse a batch
           automatically (per-item failures would leave the books partially
           reverted). Inspect the original qb_batch response's __items array and
           call qb_undo for each per-item change_id in REVERSE order."
```

Correct behavior — a mass-reverse with partial failures would be worse
than no reverse at all. The agent must drive each item's
`change_id` individually so it sees per-item success / failure.

### Per-item Vendor undo → refused with entity-specific reason

```jsonc
qb_undo({ change_id: "17074097-1fe9-4edc-84b1-fb1e291c150b", confirm: true })
```

`mcp-responses/03_undo_per_item_vendor_manual_required.json`:

```
tool:     qb_batch
kind:     create
entity:   Vendor
entity_id: 64
status:   manual_required
strategy: manual
details:  "Cannot reverse qb_create for Vendor/64 through this MCP. Vendor
           (master record, no hard-delete and no verified update path).
           You need to remediate this in the QuickBooks Online web UI."
```

Vendor is in `CREATE_ENTITIES` but is neither in `DELETE_ENTITIES` nor
in `MASTER_ENTITIES_SOFT_DELETABLE` (the verified MCP surface does not
include vendor updates). The snapshot lives in Axiom for forensic
audit, but reversal is honestly flagged as a manual cleanup. (Vendor 64
will remain in the QBO Vendors list until you mark it inactive in the
web UI.)

## Conclusion

`qb_batch` continues to forward mixed operations to `/api/batch` and
the new wrapper:

- snapshots the batch as a whole and per-item,
- returns a self-describing `__items` array so the agent can undo
  individual operations,
- intentionally refuses wholesale-reverse to keep the books from
  ending up in a half-reverted state.

For batches containing entities not in the undo-eligible set (vendor,
class, employee, etc.), the per-item undo path honestly returns
`manual_required` with the exact remediation step.
