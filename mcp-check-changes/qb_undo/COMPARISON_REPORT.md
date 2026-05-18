# `qb_undo` — end-to-end verification

Run on **2026-05-16** against the LedgerGPT Demo sandbox immediately
after a fresh deploy of the snapshot-store + qb_undo build.

`qb_undo` was exercised through all three of its successful undo
strategies (`sparse_revert`, `recreate`, `soft_delete`) plus the two
intentional `manual_required` paths (`vendor` create, `qb_set_tax_rate`).
Each undo case starts from a change captured live in this same session
(see `qb_create/`, `qb_update/`, `qb_delete/`, `qb_batch/`,
`qb_set_tax_rate/`).

## 1) `sparse_revert` — undo a Customer sparse update

Original change (`../qb_update/mcp-responses/01_customer_update.json`):
sparse update on Customer 63 → `Notes` + `PrimaryPhone` changed,
`__change_id="df3a273e-445e-4028-b620-d20dacddecd1"`,
SyncToken 0 → 1.

```jsonc
qb_undo({
  change_id: "df3a273e-445e-4028-b620-d20dacddecd1",
  confirm: true
})
```

Result (`mcp-responses/01_undo_update_customer.json`):

| Field | Value |
|---|---|
| status | `undone` |
| strategy | `sparse_revert` |
| details | "Reverted fields [PrimaryPhone, Notes] on Customer/63 to their pre-change values." |
| undo_change_id | `2a1f4750-d3e7-4be5-a5e6-4591139eb619` |
| result.Customer.SyncToken | **2** (the undo is itself a write) |
| result.Customer.Notes | back to "Created by qb_create on 2026-05-16 …" ✓ |
| result.Customer.PrimaryPhone.FreeFormNumber | back to "(555) 010-1111" ✓ |
| result.Customer.MetaData.LastUpdatedTime | 09:43:49 (bumped from 09:42:53) |

### QBO web verification

URL: `/app/customerdetail?nameId=63`. The Notes panel reads:

> **Created by qb_create on 2026-05-16 — mcp-check-changes verification (will be sparse-updated, then undone).**

(reverted from the UPDATED text).

![Customer 63 after undo update](screenshots/01_customer_63_after_undo_update.png)

The undo touched only the two fields the original update touched —
Company / Billing address / Email / Active / Balance / Taxable were
preserved. Conflict detection compares the recorded post-state against
a fresh read; since no third-party drift had happened in the 15s
between the update and the undo, no conflicts were surfaced.

## 2) `recreate` — undo a TimeActivity delete

Original change (`../qb_delete/mcp-responses/02_delete_timeactivity.json`):
hard-delete of TimeActivity 1073741827,
`__change_id="f256b39c-7e6e-49e4-92e8-5763c61e74ed"`.

```jsonc
qb_undo({
  change_id: "f256b39c-7e6e-49e4-92e8-5763c61e74ed",
  confirm: true
})
```

Result (`mcp-responses/02_undo_delete_timeactivity.json`):

| Field | Value |
|---|---|
| status | `undone` |
| strategy | `recreate` |
| details | "Recreated TimeActivity. NOTE: QBO does not expose a true \"restore\" API, so the new record has a fresh Id (1073741828) — the old Id (1073741827) is permanently gone. Any other records that linked to the old Id (e.g. payments → bill) are now orphaned and must be relinked manually." |
| undo_change_id | `381af086-269f-476d-bd31-197db723b667` |
| result.TimeActivity.Id | **1073741828** (NEW Id) |
| result.TimeActivity.Hours / Minutes | 2 / 30 (preserved) |
| result.TimeActivity.Description | "Created by qb_create on 2026-05-16 — …" (preserved) |
| result.TimeActivity.EmployeeRef | { value: "55", name: "Emily Platt" } (preserved) |

Follow-up `qb_query` on Id `1073741828` returned the recreated record.
QBO web has no TimeActivity list page on this sandbox (verified in
`mcp-check/qb_delete/`); the recreate is therefore confirmed via the API.

## 3) `soft_delete` — undo the original Customer create

Original change (`../qb_create/mcp-responses/01_customer_create.json`):
create of Customer 63,
`__change_id="290482b9-3abc-44a1-aed0-7e3542981240"`.

By this point the record had already been sparse-updated and the update
had been undone (SyncToken=2). `qb_undo` does a fresh read to pick up
the current SyncToken, then issues the soft-delete with Active=false:

```jsonc
qb_undo({
  change_id: "290482b9-3abc-44a1-aed0-7e3542981240",
  confirm: true
})
```

Result (`mcp-responses/03_undo_create_customer.json`):

| Field | Value |
|---|---|
| status | `undone` |
| strategy | `soft_delete` |
| details | "Soft-deleted Customer/63 (Active=false). QBO does not allow hard-delete of master records — the record remains in the database, hidden from active lists." |
| undo_change_id | `ba36c78f-3a82-492f-a098-5c1bfe167f0e` |
| result.Customer.Active | **false** |
| result.Customer.DisplayName | "MCP-Changes Customer 20260516 **(deleted)**" (QBO auto-suffix) |
| result.Customer.SyncToken | 3 |

### QBO web verification

URL: `/app/customers`. The Customer Hub list (Active customers) no
longer shows "MCP-Changes Customer 20260516" anywhere in the visible
rows (Amy's Bird Sanctuary, Bill's Windsurf Shop, Cool Cars, …).

![Customers list after soft delete](screenshots/03_customers_list_after_soft_delete.png)

A follow-up `qb_read` on Customer/63 still returns the record with
`Active: false` and `DisplayName: "MCP-Changes Customer 20260516 (deleted)"`
(`mcp-responses/03b_read_customer_63_after_soft_delete.json`),
confirming QBO's documented soft-delete behavior for master records.

## 4) `manual_required` — undo a Vendor create (per-item from qb_batch)

Original change (`../qb_batch/mcp-responses/01_batch_create_vendor_query_customer.json`):
the Vendor item inside the batch,
per-item `change_id="17074097-1fe9-4edc-84b1-fb1e291c150b"`.

```jsonc
qb_undo({ change_id: "17074097-1fe9-4edc-84b1-fb1e291c150b", confirm: true })
```

Result (`../qb_batch/mcp-responses/03_undo_per_item_vendor_manual_required.json`):

| Field | Value |
|---|---|
| status | `manual_required` |
| strategy | `manual` |
| details | "Cannot reverse qb_create for Vendor/64 through this MCP. Vendor (master record, no hard-delete and no verified update path). You need to remediate this in the QuickBooks Online web UI." |

This is the correct, honest behavior: Vendor is in `CREATE_ENTITIES`
but neither in `DELETE_ENTITIES` nor in `MASTER_ENTITIES_SOFT_DELETABLE`
(the proxy has no verified Vendor update path on this MCP). The
snapshot still exists in the store + Axiom for forensic reference, but
the agent is told to clean up in the QBO web UI.

## 5) `manual_required` (batch parent) — undo a qb_batch wholesale

```jsonc
qb_undo({ change_id: "d731e459-77c4-4f26-9392-2b006411be8b", confirm: true })
```

Result (`../qb_batch/mcp-responses/02_undo_batch_parent_refused.json`):

| Field | Value |
|---|---|
| status | `manual_required` |
| strategy | `manual` |
| details | "Batch contained 2 item(s). qb_undo refuses to mass-reverse a batch automatically (per-item failures would leave the books partially reverted). Inspect the original qb_batch response's __items array and call qb_undo for each per-item change_id in REVERSE order. …" |

Intentional safety rail — preventing the agent from leaving the books
in a half-reverted state. The `__items` array on the original batch
response carries every per-item `change_id` for the caller to drive
through one at a time.

## Safety-rail spot-check

Not exercised live in this round (would have required either staling
the local clock, or making a competing edit between the original write
and the undo), but the code paths are present and unit-walkable:

- **`confirm: false`** → early-return error
  ("qb_undo requires confirm=true. Re-call with confirm=true …").
- **Age cap** → snapshot older than `UNDO_MAX_AGE_HOURS` (24h default)
  refused unless `force: true`.
- **Conflict detection** → for sparse_revert, any field outside the
  original delta whose current value differs from the recorded
  post-state triggers a refusal with the conflict diff; `force: true`
  bypasses.
- **Already-undone** → the snapshot's `undone` field is checked; second
  undo on the same `change_id` refused unless `force: true`.

## Conclusion

`qb_undo` works exactly as designed across all five paths covered by
the implementation matrix:

| Strategy | Tested | Result |
|---|---|---|
| `sparse_revert` (Customer update) | ✅ | undone, fields bounced back, verified in QBO UI |
| `recreate` (TimeActivity delete) | ✅ | undone, NEW Id, all fields preserved, verified via qb_query |
| `soft_delete` (Customer create) | ✅ | undone, Active=false, removed from active list, verified in QBO UI |
| `manual_required` (Vendor) | ✅ | refused with entity-specific message |
| `manual_required` (batch parent) | ✅ | refused with per-item guidance |
| `manual_required` (TaxService) | ✅ (see `../qb_set_tax_rate/`) | refused with manual remediation checklist |

Every undo is itself snapshotted (`undo_change_id`), so the agent can
inspect the full chain in Axiom and even undo an undo.
