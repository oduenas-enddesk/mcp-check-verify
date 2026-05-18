# Book Keeper agent API integration
_Exported on 5/10/2026 at 21:51:39 EDT from Cursor (3.3.30)_

---

**User**

I want to create a Book Keeper agent from this MCP and have customers ask questions and make requests on their Quickbooks environment.

@/Users/osmani.duenas/Documents/repos-enddesk/quickbooks-online-api/quick-check @/Users/osmani.duenas/Documents/repos-enddesk/quickbooks-online-api/postman check these two folders and use what the API offers to create MCP tools on @/Users/osmani.duenas/Documents/repos-enddesk/quickbooks-online-mcp 

Now, as best practice, I would like to utilize all the API calls but try to have the least amount of MCP tools. To make it consitent and less cluter. With your accounting knoledge, try to merge api calls, into a single tool when possible.

Also, ONLY use the API calls that actually worked. Read the descriptions and @/Users/osmani.duenas/Documents/repos-enddesk/quickbooks-online-api/quick-check/SUMMARY.md and for example, for BillPayment, you will only use Delete a billpayment and Query a billpayment since are the only two that returned 200. You will disregard the rest. You do the same for all other API calls that worked, and do not include any that failed.

At the end, give me a Summary.md file the same way you see the other, saved on this folder.

---

**Cursor**

Now I understand the existing structure. Let me explore the quick-check folders to identify which API calls actually succeeded for each entity.

Let me look at the search tools and config to understand the full picture before designing the consolidated tools.

Now I have a thorough understanding. Let me create the todo list and start implementing.

Now I'll write the new types.ts with the strict working-operations matrix.

Now extend `qb-api.ts` with create/update/delete/batch/taxservice helpers.

Now let me rewrite the entity-tools.ts with consolidated CRUD operations.

Let me run the TypeScript build to check for compile errors.

Compiles cleanly. Let me also verify the full build works.

Build succeeds. Now let me update the README.md and create the SUMMARY.md.

Now let me write the SUMMARY.md.

Let me run the build one more time to confirm everything still compiles after the README/SUMMARY changes, and do a final lint check.

Clean build, no lints. Let me also do a quick smoke test by starting the server briefly to make sure it boots without runtime errors.

Server boots cleanly with all 14 tools registered, Azure Search is reachable, no errors. Everything is wired up.

## Done

I rebuilt the QuickBooks MCP at `quickbooks-online-mcp` from the verified API surface in `quick-check/SUMMARY.md`. **Only API calls that returned HTTP 200 are exposed** — failed ones (stale Postman sample IDs, multi-currency disabled, etc.) are intentionally dropped.

### Tool count: 23 → 14

| Group | Tools |
|---|---|
| Discovery | `qb_capabilities`, `qb_company_info` *(merges companyinfo + preferences + currencies)* |
| Universal CRUD | `qb_query` (35 entities), `qb_read` (15), `qb_create` (23), `qb_update` (6, full+sparse), `qb_delete` (3) |
| Reports | `qb_report` *(36 reports via enum, replaces 7 separate report tools)* |
| Special | `qb_change_data_capture`, `qb_batch`, `qb_set_tax_rate` |
| Azure Search | `qb_index_dataset`, `qb_search` *(replaces 5 dataset-specific search tools)*, `qb_index_status` |

### Files changed in `/Users/osmani.duenas/Documents/repos-enddesk/quickbooks-online-mcp/`

- `src/types.ts` — strict working-operations matrix (`QUERY_ENTITIES`, `READ_ENTITIES`, `CREATE_ENTITIES`, `UPDATE_ENTITIES`, `DELETE_ENTITIES`, `REPORT_NAMES`)
- `src/services/qb-api.ts` — added `createEntity`, `updateEntity` (with `sparse` flag), `deleteEntity`, `batchOperations`, `setTaxRate`, plus `listReports`/`listEndpoints`/`healthCheck`. Single `callJson` helper unifies the request/response/logging path.
- `src/tools/entity-tools.ts` — 9 consolidated tools
- `src/tools/report-tools.ts` — single `qb_report` tool
- `src/tools/search-tools.ts` — 3 tools (down from 7)
- `README.md` — refreshed tool table
- `SUMMARY.md` *(new)* — full mapping of every Postman folder → MCP tool, including a "what was intentionally dropped" section explaining each excluded call

### Examples of the consolidation logic

- **BillPayment (2/6 worked)** → only `qb_query` + `qb_delete` accept `entity="billpayment"`. The failed `Create`/`Read`/`Full update`/`Void` calls are not exposed.
- **Bill (5/5)** → all five verbs work: `qb_create`, `qb_delete`, `qb_query`, `qb_read`, `qb_update`.
- **Customer** → Full update failed (Stale Object), so `qb_update` only supports `customer` in **sparse** mode. Create/Query/Read all work.
- **InventoryAdjustment (0/4)** → not exposed at all.
- **Multi-currency** → `qb_company_info` returns a graceful note when `companycurrency/query` fails.

### Verification

```bash
cd /Users/osmani.duenas/Documents/repos-enddesk/quickbooks-online-mcp
npm run build   # tsc passes cleanly, no lints, server boots with all 14 tools
```

The full per-folder mapping table, verb tables (Query/Read/Create/Update/Delete entity lists), the list of dropped calls with reasons, and a parity check vs. the old 23-tool layout are all in `quickbooks-online-mcp/SUMMARY.md`.

