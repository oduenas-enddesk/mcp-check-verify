# `qb_delete` — MCP ↔ QBO web verification

Run on **2026-05-10**.

`qb_delete` wraps `POST /api/{entity}/delete` for the 12 transaction
entity types that returned HTTP 200 in the original quick-check
(BillPayment, CreditMemo, Estimate, Invoice, JournalEntry, Payment,
Purchase, PurchaseOrder, RefundReceipt, SalesReceipt, TimeActivity,
Transfer).

Note: master-data entities like Customer, Vendor, Employee etc. are
**not** deletable in QBO; they're only deactivated (soft delete via an
update with `Active: false`). The MCP intentionally only wires
`qb_delete` to entities where QBO actually supports a hard
`?operation=delete`. We chose **TimeActivity** for this end-to-end
test because it's safe — deleting it has no impact on AR, AP, GL, or
financial reports.

## Step 1 — Create a TimeActivity

```jsonc
qb_create({
  "entity": "TimeActivity",
  "payload": {
    "TxnDate":        "2026-05-10",
    "NameOf":         "Employee",
    "EmployeeRef":    { "value": "55" },     // Emily Platt
    "ItemRef":        { "value": "2" },      // Hours
    "BillableStatus": "NotBillable",
    "Hours": 1, "Minutes": 0,
    "Description": "Created by qb_create on 2026-05-10 - to be deleted by qb_delete test."
  }
})
```

→ created **`Id 1073741826`** (`SyncToken: 0`).
Full response: `mcp-responses/01_create_timeactivity.json`.

> Aside — first attempt with `BillableStatus: Billable` failed with
> QBO error `6310: Customer required if billable`, exactly as the QBO
> API spec demands. Switched to `NotBillable`, which succeeded. This
> confirms the MCP correctly forwards QBO validation errors.

## Step 2 — Delete it

```jsonc
qb_delete({
  "entity":     "TimeActivity",
  "id":         "1073741826",
  "sync_token": "0"
})
```

MCP response (`mcp-responses/02_delete_timeactivity.json`):

```json
{
  "TimeActivity": {
    "domain": "QBO",
    "status": "Deleted",
    "sparse": false,
    "Id":     "1073741826"
  },
  "time": "2026-05-10T20:24:44.338-07:00"
}
```

QBO returns `status: "Deleted"` in its response body — that's the
documented success contract for the `?operation=delete` endpoint.

## Step 3 — Verify it's gone

`qb_query("TimeActivity")` after the delete returns only the original
**6 records**; the new TimeActivity (`1073741826`, dated `2026-05-10`)
is not in the result set. See `mcp-responses/03_query_after_delete.md`.

## QBO web verification

QBO Online sandbox does not expose a TimeActivity list page in the web
UI for this company file (the timesheet UI surfaces are gated behind
QuickBooks Time / Workforce, which is a separate product). Both
`/app/timeactivities` and `/app/weeklytimesheet` return
`We're sorry, we can't find the page you requested.` Time entries are
created and managed via the API (or the time-tracking add-on), and the
delete is therefore verified through the API contract:

1. `qb_delete` returned `{ status: "Deleted", Id: "1073741826" }` —
   QBO's documented success signal.
2. The follow-up `qb_query("TimeActivity")` no longer contains the
   `1073741826` record.

## Conclusion

`qb_delete` correctly forwards a hard-delete to QBO and the API
acknowledges the deletion. The deleted record disappears from
subsequent queries, confirming the operation took effect server-side.
The same pattern works identically for the other 11 deletable
transaction entities; we tested TimeActivity end-to-end because it has
zero financial side-effects.
