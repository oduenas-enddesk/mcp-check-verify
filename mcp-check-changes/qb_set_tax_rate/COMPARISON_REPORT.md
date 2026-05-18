# `qb_set_tax_rate` (with snapshot wrapper) — MCP ↔ QBO verification

Run on **2026-05-16** against the LedgerGPT Demo sandbox after the
qb_undo / snapshot-store deploy.

This run validates:

1. `qb_set_tax_rate` still creates a TaxCode + nested TaxRate(s)
   (already verified in `mcp-check/qb_set_tax_rate/`).
2. The new snapshot wrapper:
   - tries to capture the existing TaxCode (`pre_state`) so the snapshot
     has forensic value even when the reverse is manual,
   - records `qb.snapshot.pre` with `kind=taxservice`,
   - returns `__change_id` + `__undo_hint` + **a mandatory
     `__undo_warning`** stating that qb_undo cannot reverse this through
     the MCP.
3. `qb_undo` for this `change_id` returns `manual_required` with an
   explicit step-by-step remediation checklist for the QBO web UI.

## Call

```jsonc
qb_set_tax_rate({
  tax_code_name: "MCP-Changes Tax 20260516",
  tax_rate_details: [
    {
      TaxRateName:     "MCP State 9.0 (20260516)",
      RateValue:       9,
      TaxAgencyId:     "1",       // Arizona Dept. of Revenue
      TaxApplicableOn: "Sales"
    }
  ]
})
```

## MCP response

`mcp-responses/01_set_tax_rate.json`:

```json
{
  "TaxCode":     "MCP-Changes Tax 20260516",
  "TaxCodeId":   "9",
  "TaxRateDetails": [
    {
      "TaxRateName":     "MCP State 9.0 (20260516)",
      "TaxRateId":       "9",
      "RateValue":       9,
      "TaxAgencyId":     "1",
      "TaxApplicableOn": "Sales"
    }
  ],
  "__change_id":   "7854426c-cf02-4985-bac6-3f31ae696ca2",
  "__undo_hint":   "Call qb_undo with change_id=\"7854426c-...\" (and confirm=true) to reverse this change.",
  "__undo_warning":"TaxService changes cannot be reversed via this MCP. qb_undo will return the snapshot and a manual remediation checklist."
}
```

The `__undo_warning` field is set at write time so the agent never
gives the user a false sense that the TaxService change is reversible.

## API verification

The new TaxCode is reachable via `qb_read`
(`mcp-responses/03_read_taxcode_9.json`):

| Field | Value |
|---|---|
| Id | **9** |
| Name | MCP-Changes Tax 20260516 |
| Active | true |
| Hidden | false |
| TaxGroup | true |
| SalesTaxRateList.TaxRateDetail[0].TaxRateRef | { value: "9", name: "MCP State 9.0 (20260516)" } |
| TaxCodeConfigType | USER_DEFINED |

## QBO web verification — same sandbox caveat as before

As documented in `mcp-check/qb_set_tax_rate/`, the new QBO sales-tax
centre UI requires the sales-tax setup wizard to be completed before it
will surface user-created TaxCodes / TaxRates. The LedgerGPT Demo
sandbox has not completed that wizard, so the new TaxCode does not
appear in the web UI — exactly the same behavior observed in the
previous verification run. The API itself is verified end-to-end.

No screenshot is included for this reason; refer to
`mcp-check/qb_set_tax_rate/COMPARISON_REPORT.md` for the documented
sandbox caveat.

## `qb_undo` verification

```jsonc
qb_undo({
  change_id: "7854426c-cf02-4985-bac6-3f31ae696ca2",
  confirm:   true
})
```

`mcp-responses/02_undo_set_tax_rate_manual_required.json`:

```json
{
  "change_id":      "7854426c-cf02-4985-bac6-3f31ae696ca2",
  "undo_change_id": null,
  "tool":           "qb_set_tax_rate",
  "kind":           "taxservice",
  "entity":         "TaxCode",
  "status":         "manual_required",
  "strategy":       "manual",
  "details":
    "qb_set_tax_rate cannot be reversed via this MCP — neither TaxRate nor TaxCode is in DELETE_ENTITIES / UPDATE_ENTITIES. Pre-image: null. Manual remediation: in QBO, go to Taxes → Sales tax → Edit the TaxCode \"MCP-Changes Tax 20260516\", mark the newly-added TaxRate(s) inactive, and adjust the TaxCode rate-bag.",
  "result": null
}
```

Behavior is correct: the snapshot exists in Axiom + the local store for
forensic / audit purposes, but the actual rollback must be driven from
the QBO web UI. The agent is given the exact menu path it needs to
follow.

## Conclusion

`qb_set_tax_rate` still works against the proxy and the snapshot
wrapper:

- captures the change with a `__change_id` (so the audit trail is
  consistent with every other mutating tool),
- proactively warns the caller at write time via `__undo_warning` that
  the TaxService cannot be reversed through this MCP,
- and, when `qb_undo` is called anyway, returns `manual_required` with
  an explicit remediation checklist rather than failing silently or
  pretending to succeed.
