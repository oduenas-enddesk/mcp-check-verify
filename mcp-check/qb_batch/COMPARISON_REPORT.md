# `qb_batch` — MCP self-consistency check

`qb_batch` wraps `POST /api/batch`, QBO's batch endpoint that lets you
pack up to 30 individual operations into a single round-trip. **There
is no QBO web UI equivalent** — batch is a server-only optimization
the web app uses internally for things like dashboards.

## Call

We sent a 3-item batch combining queries against three different
entity types we already verified individually (Customer 62, Account
33, Bill 44):

```jsonc
qb_batch({
  "items": [
    { "bId": "q-customer-62", "Query": "select Id, DisplayName, Balance, PrimaryPhone from Customer where Id = '62'" },
    { "bId": "q-account-33",  "Query": "select Id, Name, CurrentBalance from Account where Id = '33'" },
    { "bId": "q-bill-44",     "Query": "select Id, TotalAmt, Balance, VendorRef from Bill where Id = '44'" }
  ]
})
```

> Aside — the original schema docs show `{ "bId", "operation", "Query" }`,
> but the QBO API rejects an `operation` field on query items with
> `2010 Request has invalid or unsupported property`. We dropped the
> `operation` field from the call (it's only required for
> `create`/`update`/`delete` items). Updated the description in
> `entity-tools.ts` so this is documented for users.

## Response (`mcp-responses/01_batch_query_mix.json`)

Three `BatchItemResponse` items, one per request, in the order
submitted:

| bId | Result | Cross-checked against |
|---|---|---|
| `q-customer-62` | Customer 62 / Balance 0 / Phone (555) 010-9999 | `qb_update` step (matches) |
| `q-account-33` | Account 33 (A/P) / CurrentBalance -1564.17 | `qb_query("Account")` and BalanceSheet (matches) |
| `q-bill-44` | Bill 44 / Diego's Road Warrior / Total 755 / Balance 755 | `qb_read("Bill", 44)` (matches) |

Every value returned in the batch matches what the equivalent single
call returned earlier in this session.

## Conclusion

`qb_batch` correctly multiplexes multiple QBO API calls in one
round-trip and returns each response keyed by the caller-supplied
`bId`. The data round-trips without any drift versus the per-entity
calls. No QBO web UI verification is applicable.
