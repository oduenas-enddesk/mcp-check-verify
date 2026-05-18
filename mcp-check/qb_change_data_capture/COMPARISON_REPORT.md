# `qb_change_data_capture` — MCP self-consistency check

`qb_change_data_capture` (CDC) wraps `GET /api/cdc?changedSince=…&entities=…`,
which is a server-driven sync API. **There is no QBO web UI equivalent** —
QBO's web app uses CDC internally to keep its own browser cache fresh, but
the user never sees CDC output directly. So instead of cross-checking
against the web UI, we verify the MCP's CDC output is consistent with the
other operations performed in this same session.

## Call

```jsonc
qb_change_data_capture({
  "changed_since": "2026-05-10T00:00:00-07:00",
  "entities":      "Customer,Bill,Invoice,TimeActivity"
})
```

> The MCP's `entities` parameter is a **comma-separated string** (not a
> JSON array) because that's how QBO's API expects the query parameter.
> Initial call with an array argument returned a Zod validation error,
> reproduced and fixed in the call above.

## Expected changes today

Based on the other MCP operations exercised in this verification:

| Entity | Expected mutation | Source |
|---|---|---|
| Customer | UPDATED Customer/62 (sparse update changed Notes + Phone) | `qb_update` step |
| Customer | (CREATE Customer/62 also folded into UPDATED) | `qb_create` step (same record, latest revision wins in CDC) |
| TimeActivity | CREATED then DELETED 1073741826 (CDC reports the latest state → "Deleted") | `qb_create` + `qb_delete` steps |
| Bill | (no changes) | n/a |
| Invoice | (no changes) | n/a |

## CDC response (saved as `mcp-responses/01_cdc.json`)

The proxy returned a `CDCResponse` envelope with a `QueryResponse` array
of length **4** — one slot per requested entity, in input order:

```
QueryResponse[0]   → TimeActivity   { status: Deleted, Id: 1073741826 }
QueryResponse[1]   → Bill           {} (no changes)
QueryResponse[2]   → Invoice        {} (no changes)
QueryResponse[3]   → Customer       { Id: 62, Notes: "UPDATED via qb_update…",
                                       PrimaryPhone: (555) 010-9999, SyncToken: 1 }
```

This matches the expected mutation table 1:1:

- TimeActivity 1073741826 ⇒ **Deleted** ✓ (matches `qb_delete` outcome)
- Customer 62 ⇒ **Updated** ✓
  - `Notes`: `"UPDATED via qb_update on 2026-05-10 — sparse update test."` ✓
  - `PrimaryPhone.FreeFormNumber`: `(555) 010-9999` ✓
  - `SyncToken`: `1` ✓ (was 0 after `qb_create`)
- Bill / Invoice: no entries (no changes) ✓

## Conclusion

`qb_change_data_capture` correctly reports every mutation made through
the MCP during this session, returns the *latest* state of each
record (e.g. Customer 62 after sparse update, not the original create),
and uses QBO's documented "Deleted" status marker for hard-deleted
records. No QBO web UI verification is applicable for this endpoint.
