# `qb_delete` (with snapshot wrapper) — MCP ↔ QBO web verification

Run on **2026-05-16** against the LedgerGPT Demo sandbox after the
qb_undo / snapshot-store deploy.

This run validates two things at once:

1. The existing hard-delete behavior of `qb_delete` still works
   (already verified in `mcp-check/qb_delete/`).
2. The new snapshot wrapper:
   - calls `readEntity` (or query fallback for entities without a
     single-read endpoint) first to capture the **full pre-image** of
     the record so `qb_undo` can recreate it,
   - records `qb.snapshot.pre` with `kind=delete`, `pre_state=<full
     TimeActivity>`,
   - executes the QBO hard-delete,
   - records `qb.snapshot.post`,
   - returns `__change_id` + `__undo_hint` on the response.

We chose **TimeActivity** for this end-to-end test (same as
`mcp-check/`) because it has zero financial side-effects on AR/AP/GL.

## Step 1 — Create a TimeActivity

```jsonc
qb_create({
  entity: "timeactivity",
  payload: {
    TxnDate:        "2026-05-16",
    NameOf:         "Employee",
    EmployeeRef:    { value: "55" },     // Emily Platt
    ItemRef:        { value: "2" },      // Hours
    BillableStatus: "NotBillable",
    Hours: 2, Minutes: 30,
    Description: "Created by qb_create on 2026-05-16 — mcp-check-changes delete+undo round-trip."
  }
})
```

→ created **Id `1073741827`**, SyncToken=0,
`__change_id="a0c91079-ead4-4e50-afb6-0992b319c55b"`.

Full response: `mcp-responses/01_create_timeactivity.json`.

## Step 2 — Delete it

```jsonc
qb_delete({
  entity:     "timeactivity",
  id:         "1073741827",
  sync_token: "0"
})
```

MCP response (`mcp-responses/02_delete_timeactivity.json`):

```json
{
  "TimeActivity": {
    "domain": "QBO",
    "status": "Deleted",
    "sparse": false,
    "Id": "1073741827"
  },
  "time": "2026-05-16T09:44:39.075-07:00",
  "__change_id": "f256b39c-7e6e-49e4-92e8-5763c61e74ed",
  "__undo_hint": "Call qb_undo with change_id=\"f256b39c-...\" (and confirm=true) to reverse this change."
}
```

QBO returns `status: "Deleted"` — documented success contract.

## Step 3 — Verify it's gone

`qb_query("timeactivity", "SELECT * FROM TimeActivity WHERE Id = '1073741827'")`
returns `No TimeActivity records found.`
(`mcp-responses/03_query_after_delete.md`)

## Step 4 — `qb_undo` the delete

```jsonc
qb_undo({
  change_id: "f256b39c-7e6e-49e4-92e8-5763c61e74ed",
  confirm:   true
})
```

→ `status: "undone"`, `strategy: "recreate"`, **new Id 1073741828**,
SyncToken=0. Hours/Minutes/Description/EmployeeRef/ItemRef all
preserved from the pre-image. See
`../qb_undo/mcp-responses/02_undo_delete_timeactivity.json`.

Follow-up `qb_query` returns the recreated row:

```
# TimeActivity (1 records)

| TxnDate | NameOf | BillableStatus | Taxable | HourlyRate | CostRate | Hours | Minutes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-05-16 | Employee | NotBillable | false | 0 | 0 | 2 | 30 |
```

## QBO web verification

QBO Online sandbox does not expose a TimeActivity list page in the web
UI for this company file (`/app/timeactivities` and
`/app/weeklytimesheet` both return "We're sorry, we can't find the
page you requested" — the same finding as `mcp-check/qb_delete/`). The
delete and the undo are therefore verified through:

1. `qb_delete` returned `{ status: "Deleted", Id: "1073741827" }`.
2. Post-delete `qb_query` returned 0 rows for Id 1073741827.
3. `qb_undo` returned `status: "undone", strategy: "recreate"` with
   new Id 1073741828.
4. Post-undo `qb_query` returned the recreated record.

## Conclusion

`qb_delete` continues to hard-delete via the proxy and the
acknowledgement is mirrored in subsequent queries. The new snapshot
wrapper makes the delete reversible:

- `qb_undo` recreated the record from the captured pre-image.
- The recreate produced a **new Id** (`1073741828`), as warned in the
  `details` field — QBO has no true restore API, so any inbound links
  pointing at the old Id would be orphaned. For TimeActivity that's
  generally fine; for Bill it requires manual relinking of BillPayments.
- For entities the proxy can't recreate (`billpayment`), the original
  `qb_delete` response includes `__undo_warning` flagging that fact at
  delete time so the agent never gives the user a false sense of
  reversibility.
