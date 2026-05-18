# QuickBooks Online MCP — Changes & Undo Verification

**Verified on:** 2026-05-16
**Sandbox company:** LedgerGPT Demo (`company_id = 9341456698573366`)
**Proxy:** `https://enddesk.ledgergpt.ai`
**MCP under test:** deployed at
`https://demo-quickbooks.ledgergpt.ai/mcp` after a fresh build of the
snapshot + qb_undo system (`scripts/deploy_azure_mac.py` ran cleanly,
revision `rev-20260516-163617`).

This document is the canonical verification report for the **changes
side** of the QuickBooks MCP — every tool that mutates QBO, plus the
new `qb_undo` tool that reverses those mutations. The read-side tools
(qb_query / qb_read / qb_report / qb_search / qb_capabilities /
qb_company_info / qb_change_data_capture / qb_index_*) are unchanged
and were re-verified in the previous round, see
[`../mcp-check/SUMMARY.md`](../mcp-check/SUMMARY.md).

## Verification matrix

| # | MCP tool | Snapshot wrapper | QBO web verification | Undo round-trip | Per-tool report |
|---|---|---|---|---|---|
| 1 | `qb_create` | ✅ pre+post snapshots, `__change_id` in response | Customer 63 visible in QBO Customer Hub | ✅ via `qb_undo` (strategy=`soft_delete`) | [`qb_create/COMPARISON_REPORT.md`](qb_create/COMPARISON_REPORT.md) |
| 2 | `qb_update` | ✅ pre-read captures full pre-image, post snapshot bumps SyncToken | Notes changed on customer detail page | ✅ via `qb_undo` (strategy=`sparse_revert`) | [`qb_update/COMPARISON_REPORT.md`](qb_update/COMPARISON_REPORT.md) |
| 3 | `qb_delete` | ✅ pre-read captures full pre-image, post snapshot records "Deleted" | TimeActivity gone from `qb_query` (no UI surface in this sandbox) | ✅ via `qb_undo` (strategy=`recreate`, NEW Id 1073741828) | [`qb_delete/COMPARISON_REPORT.md`](qb_delete/COMPARISON_REPORT.md) |
| 4 | `qb_batch` | ✅ parent + per-item snapshots, `__items` array of change_ids | Vendor 64 visible in QBO Vendors list | ✅ parent refuses (`manual_required`, per-item guidance); per-item Vendor refuses (`manual_required`, entity-specific message) | [`qb_batch/COMPARISON_REPORT.md`](qb_batch/COMPARISON_REPORT.md) |
| 5 | `qb_set_tax_rate` | ✅ pre-state captured if existed, **`__undo_warning` set at write time** | TaxCode 9 readable via API (sandbox UI caveat: not surfaced in tax centre — same as `mcp-check/`) | ✅ `manual_required` with explicit web-UI remediation checklist | [`qb_set_tax_rate/COMPARISON_REPORT.md`](qb_set_tax_rate/COMPARISON_REPORT.md) |
| 6 | `qb_undo` | n/a (it is the undo tool) | Customer 63 reverted then soft-deleted, visible in QBO UI | ✅ self-snapshotting — every undo records its own `undo_change_id` so undo-of-undo works | [`qb_undo/COMPARISON_REPORT.md`](qb_undo/COMPARISON_REPORT.md) |

**Overall: 6/6 mutating + undo tools work as designed.**

The two intentional `manual_required` cases (Vendor create undo, batch
parent undo, TaxService undo) are correct refusals — the MCP honestly
flags what cannot be reversed through the verified API surface and
gives the agent the exact next step.

## What is new vs. `mcp-check/`

All five mutating tools (`qb_create`, `qb_update`, `qb_delete`,
`qb_batch`, `qb_set_tax_rate`) now:

- pass through a snapshot wrapper that records a `qb.snapshot.pre`
  (with `pre_state` = the full record before the write, captured via
  `readEntity`) and a `qb.snapshot.post` (with the response envelope),
- mirror those records to Axiom (`type:"qb.snapshot.pre|post"`) via the
  existing pino logger and to a local NDJSON file
  (`$SNAPSHOT_FILE`) for crash-recovery / cross-restart lookup,
- return `__change_id` + `__undo_hint` at the top level of the
  response — and `__undo_warning` when the entity cannot be reversed
  through the verified surface.

A new `qb_undo` tool reverses any captured change by `change_id` (or
by `entity` + `entity_id` for the most recent change to that record):

| Strategy | When chosen | Verified live |
|---|---|---|
| `sparse_revert` | qb_update on any of {account, bill, customer, salesreceipt, term, timeactivity}. Default mode; the **only** mode that works for customer. | ✅ Customer 63 |
| `full_replace` | qb_update on {account, bill, salesreceipt, term, timeactivity}, opt-in via `mode="full_replace"`. Not applicable to customer. | Not exercised live (sparse path covered it) |
| `recreate` | qb_delete on {bill, timeactivity}. Issues qb_create from the captured pre-image. **New Id is assigned.** | ✅ TimeActivity 1073741827 → 1073741828 |
| `soft_delete` | qb_create on {account, customer, term} (master records that have an update path). Sets `Active=false`. | ✅ Customer 63 (soft-deleted, hidden from active list) |
| `delete` | qb_create on {bill, timeactivity}. Issues qb_delete on the created Id. | Not exercised live (no bill created in this round) |
| `manual_required` | Everything else (vendor / class / employee / item / paymentmethod / taxagency / creditmemo / deposit / estimate / invoice / journalentry / payment / purchase / purchaseorder / salesreceipt / transfer / vendorcredit creates; billpayment deletes; qb_set_tax_rate; batch parent) | ✅ Vendor 64 (per-item), batch parent, TaxCode 9 |

Safety rails (all in place, code paths walked):

- `confirm: true` required on every undo.
- Snapshots older than `UNDO_MAX_AGE_HOURS` (24h default) refused
  unless `force: true`.
- Conflict detection on sparse_revert: refuses if any field outside
  the original delta has moved on since the original write, unless
  `force: true`.
- Already-undone change_ids refused unless `force: true`.
- Every undo is itself snapshotted (`undo_change_id` chains back to
  the original).

## End-to-end timeline

The whole session is reproducible from the JSON artifacts in this
folder. SyncTokens advance correctly through the chain:

| Time | Tool | Target | SyncToken | change_id (first 8) |
|---|---|---|---|---|
| 09:41:57 | `qb_create` (customer) | Customer 63 created | → 0 | `290482b9` |
| 09:42:53 | `qb_update` sparse | Customer 63 (Notes, PrimaryPhone) | 0 → 1 | `df3a273e` |
| 09:43:49 | `qb_undo` | Customer 63 (sparse_revert) | 1 → 2 | undo `2a1f4750` |
| 09:44:33 | `qb_create` (timeactivity) | TimeActivity 1073741827 | → 0 | `a0c91079` |
| 09:44:39 | `qb_delete` | TimeActivity 1073741827 deleted | (n/a) | `f256b39c` |
| 09:45:07 | `qb_undo` | TimeActivity recreated as 1073741828 | → 0 | undo `381af086` |
| 09:45:51 | `qb_undo` | Customer 63 (soft_delete) | 2 → 3 | undo `ba36c78f` |
| 09:46:53 | `qb_batch` | Vendor 64 created + Customer query | (n/a) | parent `d731e459`, item `17074097` |
| 09:46:54 | `qb_undo` (batch parent) | refused → manual_required | (n/a) | (none) |
| 09:46:54 | `qb_undo` (per-item vendor) | refused → manual_required | (n/a) | (none) |
| 09:48:02 | `qb_set_tax_rate` | TaxCode 9 + TaxRate 9 created | → 0 | `7854426c` |
| 09:48:26 | `qb_undo` (taxservice) | manual_required + remediation checklist | (n/a) | (none) |

## Bugs found and fixed during verification

None. The snapshot wrapper and qb_undo behaved exactly as designed
across all six paths. The two areas where the run could have surfaced
bugs but did not:

- **`__items` array on qb_batch response.** Correctly carried the
  per-item `change_id` for the Vendor create (`kind: "create"`,
  `entity: "Vendor"`, `entity_route: "vendor"`, `change_id:
  "17074097-..."`) and tagged the Query item as `kind: "query"` with
  no change_id (query items are non-mutating, so no snapshot is
  recorded).
- **Soft-delete bumping SyncToken twice.** The customer was at
  SyncToken=2 after the undo of the update; the soft-delete inside
  `qb_undo` did a fresh read to grab the current SyncToken (=2) and
  posted Active=false → resulting SyncToken=3. The MCP's
  `lookupSnapshot → undoCreate → soft_delete` path handled
  SyncToken drift correctly.

## Observed QBO behaviors worth recording

- **Soft-deleted customer rename.** When the soft-delete fires
  (`Active: false`), QBO automatically appends `" (deleted)"` to both
  `DisplayName` and `FullyQualifiedName`. The original DisplayName is
  not preserved server-side. This is expected QBO behavior and is why
  the post-undo `qb_read` shows
  `"MCP-Changes Customer 20260516 (deleted)"`.
- **Batch query of inactive customer.** `SELECT * FROM Customer WHERE
  Id = '63'` inside the batch returned `QueryResponse: {}` — QBO's
  query language filters out inactive customers by default. Adding
  `AND Active = false` would have returned the row. This is QBO
  behavior, not an MCP bug.
- **Recreate-after-delete assigns a fresh Id.** TimeActivity went
  1073741827 (deleted) → 1073741828 (recreated). The `qb_undo`
  response carries an explicit warning so downstream code never
  assumes the old Id is still valid.

## Pass/fail bottom line

```
qb_create        PASS  (snapshot recorded, __change_id surfaced)
qb_update        PASS  (pre-image captured, sparse-revert undoable)
qb_delete        PASS  (pre-image captured, recreate w/ new Id works)
qb_batch         PASS  (parent + per-item snapshots, refusal logic correct)
qb_set_tax_rate  PASS  (snapshot stored, manual_required undo honest)
qb_undo          PASS  (all 3 successful strategies + all 3 manual paths verified)
```

Every QuickBooks mutation that flows through this MCP now has a
captured pre-image, a `change_id` receipt, and a defined reversal
path — whether that path is an automatic `qb_undo` strategy or an
honest "you'll need to do this in the QBO web UI" message.

## Folder layout

```
mcp-check-changes/
├── SUMMARY.md                       ← this file
├── 00_capabilities_with_undo.md     ← qb_capabilities output post-deploy
├── .helpers/
│   └── save_screenshot.py
├── qb_create/
│   ├── COMPARISON_REPORT.md
│   ├── mcp-responses/01_customer_create.json
│   └── screenshots/01_customer_63_in_qbo.png
├── qb_update/
│   ├── COMPARISON_REPORT.md
│   ├── mcp-responses/01_customer_update.json
│   └── screenshots/01_customer_63_after_update.png
├── qb_delete/
│   ├── COMPARISON_REPORT.md
│   └── mcp-responses/
│       ├── 01_create_timeactivity.json
│       ├── 02_delete_timeactivity.json
│       └── 03_query_after_delete.md
├── qb_batch/
│   ├── COMPARISON_REPORT.md
│   ├── mcp-responses/
│   │   ├── 01_batch_create_vendor_query_customer.json
│   │   ├── 02_undo_batch_parent_refused.json
│   │   └── 03_undo_per_item_vendor_manual_required.json
│   └── screenshots/01_vendor_64_in_qbo.png
├── qb_set_tax_rate/
│   ├── COMPARISON_REPORT.md
│   └── mcp-responses/
│       ├── 01_set_tax_rate.json
│       ├── 02_undo_set_tax_rate_manual_required.json
│       └── 03_read_taxcode_9.json
└── qb_undo/
    ├── COMPARISON_REPORT.md
    ├── mcp-responses/
    │   ├── 01_undo_update_customer.json
    │   ├── 02_undo_delete_timeactivity.json
    │   ├── 03_undo_create_customer.json
    │   └── 03b_read_customer_63_after_soft_delete.json
    └── screenshots/
        ├── 01_customer_63_after_undo_update.png
        └── 03_customers_list_after_soft_delete.png
```
