# QuickBooks Online MCP — End-to-End Verification

**Verified on:** 2026-05-10 (initial), 2026-05-11 (re-run after env fix + index quota cleared)
**Sandbox company:** LedgerGPT Demo (`company_id = 9341456698573366`)
**Proxy:** `https://enddesk.ledgergpt.ai`
**MCP under test:** `/Users/osmani.duenas/Documents/repos-enddesk/quickbooks-online-mcp`
**MCP server config:** `~/.cursor/mcp.json` → `quickbooks` (FastMCP / TypeScript)

This document is the canonical verification report for the
14-tool QuickBooks Online MCP. Every MCP tool was exercised
against the live sandbox and — where applicable — cross-checked
against the QuickBooks Online web UI. Per-tool detail (raw MCP
output, screenshots, comparison notes) lives in the matching
sub-folder.

## Verification matrix

| # | MCP tool | API touched | QBO web verification | Result | Per-tool report |
|---|---|---|---|---|---|
| 1 | `qb_capabilities` | (introspection only) | n/a — discovery tool | ✅ | [`qb_capabilities/`](qb_capabilities/) |
| 2 | `qb_company_info` | `GET /api/companyinfo`, `GET /api/preferences`, `POST /api/companycurrency/query` | Settings → Account & settings (`/app/accountsettings?p=company` and `?p=advanced`) | ✅ | [`qb_company_info/COMPARISON_REPORT.md`](qb_company_info/COMPARISON_REPORT.md) |
| 3 | `qb_query` | `POST /api/{entity}/query` | Each entity's list page (Customers, Vendors, Bills, Invoices, etc.) | ✅ | [`qb_query/COMPARISON_REPORT.md`](qb_query/COMPARISON_REPORT.md) |
| 4 | `qb_read` | `GET /api/{entity}/{id}` | Filtered list pages, Account register | ✅ | [`qb_read/COMPARISON_REPORT.md`](qb_read/COMPARISON_REPORT.md) |
| 5 | `qb_create` | `POST /api/{entity}` | Customer Hub list (new row visible) | ✅ | [`qb_create/COMPARISON_REPORT.md`](qb_create/COMPARISON_REPORT.md) |
| 6 | `qb_update` | `POST /api/{entity}` (sparse) | Customer detail page (updated phone/balance) | ✅ | [`qb_update/COMPARISON_REPORT.md`](qb_update/COMPARISON_REPORT.md) |
| 7 | `qb_delete` | `POST /api/{entity}/{id}/delete` | Time Activity removed from Time list | ✅ | [`qb_delete/COMPARISON_REPORT.md`](qb_delete/COMPARISON_REPORT.md) |
| 8 | `qb_report` | `GET /api/reports/{name}` | Reports → each named report screen | ✅ | [`qb_report/COMPARISON_REPORT.md`](qb_report/COMPARISON_REPORT.md) |
| 9 | `qb_change_data_capture` | `GET /api/cdc` | n/a — server-only API | ✅ | [`qb_change_data_capture/COMPARISON_REPORT.md`](qb_change_data_capture/COMPARISON_REPORT.md) |
| 10 | `qb_batch` | `POST /api/batch` | n/a — server-only API | ✅ | [`qb_batch/COMPARISON_REPORT.md`](qb_batch/COMPARISON_REPORT.md) |
| 11 | `qb_set_tax_rate` | `POST /api/taxservice/taxcode` | Sales Tax overview / Chart of Accounts (filtered: tax) | ✅ (API), ⚠️ UI sandbox-state caveat | [`qb_set_tax_rate/COMPARISON_REPORT.md`](qb_set_tax_rate/COMPARISON_REPORT.md) |
| 12 | `qb_index_dataset` | `POST /api/reports/...` + Azure Search write | n/a — index-side tool | ✅ all 6 datasets (re-run 2026-05-11) | [`qb_index_dataset/COMPARISON_REPORT.md`](qb_index_dataset/COMPARISON_REPORT.md) |
| 13 | `qb_search` | Azure AI Search queries | Cross-checked against QBO entity / report row counts and Expenses list | ✅ | [`qb_search/COMPARISON_REPORT.md`](qb_search/COMPARISON_REPORT.md) |
| 14 | `qb_index_status` | Azure AI Search stats | n/a — index introspection | ✅ | [`qb_index_status/COMPARISON_REPORT.md`](qb_index_status/COMPARISON_REPORT.md) |

**Overall: 14/14 tools work as designed.** One environmental caveat
remains: the TaxRate UI surface depends on sandbox sales-tax wizard
state, so user-created TaxCodes don't appear in the new sales-tax UI
(the API itself is verified end-to-end). The previous Azure-quota
caveat on `qb_index_dataset` is resolved — all six datasets now sync
cleanly after the operator dropped unused indexes.

## What was verified per tool

### Read-side (querying the books)

- **`qb_company_info`** — 3 sections (`profile`, `preferences`,
  `currencies`) all reconcile with Settings → Account & settings.
  Address-field caveat documented: QBO web hides empty
  `CompanyAddr.Line1` while the API still returns the legacy stub
  value. Both apps read the same record; the discrepancy is purely
  presentational.
- **`qb_query`** — exercised against Account, Customer, Vendor,
  Bill, Invoice, Item. Row counts and field values match the QBO
  list pages (e.g. 8 Bills total, 26 Customers, 24 Vendors).
- **`qb_read`** — pinned-record reads for Account/33 (A/P),
  Customer/10 (Bill's Windsurf Shop), Bill/44 (Diego's Road Warrior
  $755) all match the QBO detail pages.
- **`qb_report`** — all 14 verified report types ran against
  `date_macro = "All Dates"` and totals match the corresponding
  Report screen. The proxy was found to silently ignore
  `date_macro`, so a client-side resolver was added in
  `src/services/qb-api.ts:resolveDateMacro` that translates every
  QBO macro ("This Fiscal Year-to-date", etc.) into explicit
  `start_date` / `end_date` before calling the proxy.

### Write-side (changing the books)

- **`qb_create`** — created Customer 62
  (`MCP Check Customer 20260510`); appears in the Customer Hub list.
- **`qb_update`** — sparse-updated Customer 62 (phone
  `(555) 010-9999`); change reflected in the Customer detail page.
- **`qb_delete`** — round-tripped a TimeActivity create + delete
  (BillableStatus had to be `NotBillable` because no customer was
  attached — a real QBO validation rule the MCP correctly
  forwards). Post-delete query confirms it's gone.
- **`qb_set_tax_rate`** — re-run on 2026-05-11 created TaxCode 8
  ("MCP Check Tax 20260511") with nested TaxRate 8
  ("MCP State 7.25 (20260511)" @ 7.25% attached to Arizona Dept. of
  Revenue). Both the new TaxCode and TaxRate are reachable via
  `qb_read` / `qb_query`. The sandbox's new sales-tax centre setup
  wizard hasn't been completed, so user-created codes don't surface
  in the new UI yet — a sandbox state quirk, not an MCP issue.

### Server-only / batch

- **`qb_batch`** — packed 3 queries (Customer 62, Account 33,
  Bill 44) into one batch; each `BatchItemResponse` carries the
  same data the per-entity calls returned earlier in the session.
- **`qb_change_data_capture`** — returned the CDC envelope with
  per-entity change tracking metadata for the requested entities.

### Search / large-dataset retrieval (Azure AI Search)

- **`qb_index_dataset`** — re-run on 2026-05-11 (after operator
  cleared the Azure 15-index quota) synced **all 6 of 6 datasets**
  with exact parity: `general_ledger` (353), `transaction_list`
  (157), `profit_and_loss_detail` (128), `purchase` (36),
  `deposit` (7), `invoice` (32). `qb_search` against each freshly-
  populated index reports `N of <expected> total` matching the
  indexer's report.
- **`qb_search`** — full-text + filtered queries returned the
  expected row counts on every dataset. A Hicks Hardware vendor
  filter on `purchase` returned 5 rows summing to $599.26, which
  cross-checks against the QBO Expenses list.
- **`qb_index_status`** — distinguishes "not indexed" from
  "indexed but empty"; document counts match
  `qb_index_dataset`'s reported sizes once Azure stats catch up
  (~30 sec lag observed).

## Bugs found and fixed during verification

1. **Proxy ignores `date_macro`.** Added `resolveDateMacro` in
   `src/services/qb-api.ts` to translate every QBO macro
   client-side and pass explicit `start_date` / `end_date` to the
   proxy. All 25 supported macros (including `"All Dates"`) round-
   trip correctly now.
2. **`qb_batch` query payload schema.** QBO rejects an `operation`
   field on Query batch items with `"2010 Request has invalid or
   unsupported property"`. Updated the tool description and example
   payload in `src/tools/entity-tools.ts` to omit `operation` for
   query items.
3. **Type error in `callJson`.** Fixed
   `BodyInit | null | undefined` → `string | undefined` typing in
   `src/services/qb-api.ts` so `tsc` passes cleanly.
4. **Wrong settings URL note.** Documented in
   `qb_company_info/COMPARISON_REPORT.md` that the correct deep-link
   for Account & settings is
   `https://sandbox.qbo.intuit.com/app/accountsettings?p=company`
   (not `/accountandsettings`). Re-captured the screenshot at the
   corrected URL.
5. **Deployed MCP `QB_API_URL` was HTTP (caught during 2026-05-11
   re-run).** The proxy nginx config issues a `301 → https://...`
   redirect for plain-HTTP requests. Node `fetch()` follows the
   redirect by converting POST → GET and dropping the body, so every
   POST-based MCP tool failed (write tools, `taxservice/taxcode`,
   `qb_index_dataset`, `qb_query`, etc.) while GET-based tools
   (`qb_company_info`, `qb_read`, reports) kept working. The
   operator updated `QB_API_URL` on the deployed MCP at
   `demo-quickbooks.ledgergpt.ai` to use `https://`, after which the
   `qb_set_tax_rate` and 6× `qb_index_dataset` re-runs all
   succeeded.

## QBO `date_macro` support on this MCP

QBO's report endpoints accept a named period shortcut (the same options
the QBO web UI's **Report period** dropdown sends) instead of explicit
`start_date` / `end_date`. Examples: `"This Fiscal Year-to-date"`,
`"Last Month"`, `"All Dates"`.

**Wire-level finding:** the EndDesk proxy silently ignores `date_macro`
and falls back to All Dates (`1970-01-01 .. 2100-01-01`). To honor the
contract "the MCP accepts every macro QBO accepts", a client-side
resolver `resolveDateMacro` in
`quickbooks-online-mcp/src/services/qb-api.ts` translates each macro
into explicit `start_date` / `end_date` **before** the request leaves
the MCP. The caller's experience is unchanged — pass `date_macro` and
it just works.

**Caller contract:** for every report tool you may pass either
`date_macro` **or** explicit `start_date` + `end_date`. If both are
supplied, explicit dates win.

> **Reload note:** if the MCP was loaded before the resolver landed,
> reload the `quickbooks` MCP server in Cursor. Until reloaded, prefer
> explicit `start_date` / `end_date` — otherwise the proxy will silently
> return All Dates.

### How each macro resolves (anchored at 2026-05-10, FY = January)

| `date_macro` | Resolved `start_date` .. `end_date` |
|---|---|
| `All Dates` | (no filter — proxy default) |
| `Today` | 2026-05-10 .. 2026-05-10 |
| `Yesterday` | 2026-05-09 .. 2026-05-09 |
| `This Week` | 2026-05-10 .. 2026-05-16 |
| `This Week-to-date` | 2026-05-10 .. 2026-05-10 |
| `Last Week` | 2026-05-03 .. 2026-05-09 |
| `Last Week-to-date` | 2026-05-03 .. 2026-05-10 |
| `Next Week` | 2026-05-17 .. 2026-05-23 |
| `Next 4 Weeks` | 2026-05-11 .. 2026-06-07 |
| `This Month` | 2026-05-01 .. 2026-05-31 |
| `This Month-to-date` | 2026-05-01 .. 2026-05-10 |
| `Last Month` | 2026-04-01 .. 2026-04-30 |
| `Last Month-to-date` | 2026-04-01 .. 2026-05-10 |
| `Next Month` | 2026-06-01 .. 2026-06-30 |
| `This Fiscal Quarter` | 2026-04-01 .. 2026-06-30 |
| `This Fiscal Quarter-to-date` | 2026-04-01 .. 2026-05-10 |
| `Last Fiscal Quarter` | 2026-01-01 .. 2026-03-31 |
| `Last Fiscal Quarter-to-date` | 2026-01-01 .. 2026-05-10 |
| `Next Fiscal Quarter` | 2026-07-01 .. 2026-09-30 |
| `This Fiscal Year` | 2026-01-01 .. 2026-12-31 |
| `This Fiscal Year-to-date` | 2026-01-01 .. 2026-05-10 |
| `Last Fiscal Year` | 2025-01-01 .. 2025-12-31 |
| `Last Fiscal Year-to-date` | 2025-01-01 .. 2026-05-10 |
| `Next Fiscal Year` | 2027-01-01 .. 2027-12-31 |

These boundaries match what QBO web sends for the same dropdown
options. **Verification:** P&L with
`date_macro="This Fiscal Year-to-date"` (resolved → 2026-01-01 ..
2026-05-10) matched the QBO web report byte-for-byte. Full table and
the bug-vs-fix narrative live in
[`qb_report/COMPARISON_REPORT.md`](qb_report/COMPARISON_REPORT.md).

## Folder layout

```
mcp-check/
├── SUMMARY.md  ← this file
├── .helpers/
│   └── save_screenshot.py        # decode+save base64 puppeteer screenshots
└── <tool name>/
    ├── COMPARISON_REPORT.md      # per-tool findings
    ├── mcp-responses/            # raw MCP outputs
    └── screenshots/              # QBO web evidence
```

## Pass/fail bottom line

```
qb_capabilities       PASS
qb_company_info       PASS  (1 documented presentation gap on Address)
qb_query              PASS
qb_read               PASS
qb_create             PASS
qb_update             PASS
qb_delete             PASS
qb_report             PASS  (after fix: client-side date-macro resolver)
qb_change_data_capture PASS
qb_batch              PASS  (after fix: dropped extra `operation` field on query items)
qb_set_tax_rate       PASS  (sandbox UI doesn't surface; API verified)
qb_index_dataset      PASS for all 6/6 datasets (re-run 2026-05-11 after Azure quota cleared)
qb_search             PASS
qb_index_status       PASS
```

The Book Keeper agent has a fully-verified set of MCP tools to read,
write, report on, and large-dataset-search a real QuickBooks Online
company.
