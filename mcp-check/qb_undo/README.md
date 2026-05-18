# `qb_undo` — design + coverage

Reverse a QuickBooks change made earlier through this MCP. QBO has no
native rollback endpoint, so `qb_undo` replays the appropriate reverse
action using a snapshot captured at write time.

## How it works

Every QBO-mutating tool (`qb_create`, `qb_update`, `qb_delete`,
`qb_batch`, `qb_set_tax_rate`) now goes through a small wrapper that:

1. Generates `change_id = randomUUID()`.
2. For updates and deletes, calls `readEntity` first to capture the
   full pre-image of the record.
3. Logs a `qb.snapshot.pre` record to the in-memory store, the local
   NDJSON file (`$SNAPSHOT_FILE`, default
   `/tmp/enddesk-qb-mcp-snapshots.ndjson`), and to Axiom (via the
   existing pino logger).
4. Executes the QBO write.
5. Logs a `qb.snapshot.post` record with the response (post-image).
6. Returns the response to the caller with `__change_id` + `__undo_hint`
   appended so the agent has a receipt it can hand back to `qb_undo`.

`qb_undo` then:

- Resolves the snapshot by `change_id` (preferred) or by
  `entity` + `entity_id` (most recent change to that record).
- Refuses unless `confirm: true`.
- Refuses if the snapshot is older than `UNDO_MAX_AGE_HOURS`
  (default 24) without `force: true`.
- Refuses if this change has already been undone, without `force: true`.
- For updates: re-reads the record to grab the current `SyncToken`
  AND to detect third-party drift on the originally-changed fields;
  refuses on conflict unless `force: true`.
- Picks a reverse strategy from the matrix below and applies it via
  the same verified MCP write paths (`createEntity` / `updateEntity` /
  `deleteEntity`), recording its own pre/post snapshot so the undo is
  itself undoable.
- Marks the original snapshot as undone with a link to the new
  `undo_change_id`.

## Coverage matrix

| Original tool | Entity class | Undo strategy | Result |
|---|---|---|---|
| `qb_create` | transactions in `DELETE_ENTITIES` (bill, timeactivity) | hard-delete via `qb_delete` | full reversal |
| `qb_create` | master records in {account, customer, term} | soft-delete via `qb_update Active=false` | record stays in DB but is hidden from active lists (QBO does not allow hard-delete of master records) |
| `qb_create` | class, department, employee, item, paymentmethod, vendor, taxagency | **manual_required** | no verified delete/update path on the proxy — clean up in QBO web UI |
| `qb_create` | creditmemo, deposit, estimate, invoice, journalentry, payment, purchase, purchaseorder, salesreceipt, transfer, vendorcredit | **manual_required** | proxy does not expose a verified delete path for these transactions — void/delete in QBO web UI |
| `qb_update` | account, bill, customer, salesreceipt, term, timeactivity | sparse field-scoped revert (default) | reverts only the fields the original change touched, leaves later independent edits alone, refuses on conflict unless `force: true` |
| `qb_update` (mode=`full_replace`) | account, bill, salesreceipt, term, timeactivity | full-replacement update with the pre-image | overwrites later third-party edits; **not** supported for customer (proxy rejects full update of customer) |
| `qb_delete` | bill, timeactivity | recreate via `qb_create` from the pre-image | **new record gets a NEW Id**; any other records that referenced the old Id (e.g. payments → bill) are now orphaned and need manual relink |
| `qb_delete` | billpayment | **manual_required** | proxy has no verified BillPayment create endpoint |
| `qb_batch` | mixed | per-item undo in REVERSE order | `qb_undo` refuses to mass-reverse a batch automatically (partial failures would leave the books partially reverted); use the per-item `change_id`s from `__items` on the original batch response |
| `qb_set_tax_rate` | TaxCode + TaxRate(s) | **manual_required** | neither in `DELETE_ENTITIES` nor `UPDATE_ENTITIES` — snapshot stored for forensic reference only |

## Example flow

```jsonc
// 1) Update Customer 62
qb_update({
  entity: "customer",
  sparse: true,
  payload: {
    Id: "62",
    SyncToken: "1",
    PrimaryPhone: { FreeFormNumber: "(555) 010-0000" },
    Notes: "Edited by the agent."
  }
})
// response (abridged):
// {
//   "Customer": { ... Id: 62, SyncToken: 2, PrimaryPhone: { FreeFormNumber: "(555) 010-0000" }, ... },
//   "time": "...",
//   "__change_id": "a4f2-...-9d3b",
//   "__undo_hint": "Call qb_undo with change_id=\"a4f2-...-9d3b\" (and confirm=true) to reverse this change."
// }

// 2) Realize the phone change was a mistake — undo it
qb_undo({
  change_id: "a4f2-...-9d3b",
  confirm: true
})
// response:
// {
//   "change_id": "a4f2-...-9d3b",
//   "undo_change_id": "7b1c-...-22a8",
//   "tool": "qb_update",
//   "kind": "update",
//   "entity": "Customer",
//   "entity_id": "62",
//   "status": "undone",
//   "strategy": "sparse_revert",
//   "details": "Reverted fields [PrimaryPhone, Notes] on Customer/62 to their pre-change values.",
//   "result": { "Customer": { ... PrimaryPhone: { FreeFormNumber: "(555) 010-9999" }, Notes: "Earlier text...", ... } }
// }
```

## Where the snapshots live

- **In-memory**: `Map<change_id, Snapshot>` in
  `src/services/snapshot-store.ts`. Hot path for lookups.
- **On disk**: append-only NDJSON at `$SNAPSHOT_FILE`. On startup the
  most recent `SNAPSHOT_MAX_REPLAY` entries (default 5000) are
  replayed into memory; older entries stay on disk + Axiom.
- **In Axiom**: every pre/post/undo is logged as
  `type: "qb.snapshot.pre"`, `type: "qb.snapshot.post"`, or
  `type: "qb.snapshot.undo"` via the existing pino logger. Query:

  ```apl
  ['<your-axiom-dataset>']
  | where type startswith "qb.snapshot."
  | where entity_id == "62"
  | sort by _time desc
  ```

## Safety rails

| Guard | Default | Override |
|---|---|---|
| `confirm: true` required | always required | none |
| Snapshot age | refuse if older than `UNDO_MAX_AGE_HOURS` (24h) | `force: true` |
| Field conflict on update | refuse if other fields moved since the original | `force: true` |
| Already-undone | refuse to re-undo the same change_id | `force: true` |
| Cascade detection | not implemented in v1 — caller responsible for upstream/downstream impact | n/a |

## Files

- `src/services/snapshot-store.ts` — store + Axiom mirror + NDJSON
  crash-recovery.
- `src/tools/entity-tools.ts` — `qb_create`, `qb_update`, `qb_delete`,
  `qb_batch`, `qb_set_tax_rate` wrapped with snapshot capture; all
  return `__change_id` to the agent.
- `src/tools/undo-tools.ts` — `qb_undo` registration + per-kind undo
  strategies.
- `src/types.ts` — `MASTER_ENTITIES_SOFT_DELETABLE`,
  `CREATE_UNDO_NOT_SUPPORTED` classification helpers.
- `src/config.ts` — `SNAPSHOT_FILE`, `UNDO_MAX_AGE_HOURS`,
  `SNAPSHOT_MAX_REPLAY`.
