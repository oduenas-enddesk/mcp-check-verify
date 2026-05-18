# `qb_query` after `qb_delete` — TimeActivity 1073741827 gone

```jsonc
qb_query({
  entity: "timeactivity",
  query:  "SELECT * FROM TimeActivity WHERE Id = '1073741827'"
})
```

Response:

> No TimeActivity records found.

Server-side delete confirmed.
