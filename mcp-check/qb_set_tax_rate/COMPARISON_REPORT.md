# `qb_set_tax_rate` — MCP ↔ QBO web verification

`qb_set_tax_rate` wraps `POST /api/taxservice/taxcode`, the QBO
**TaxService** endpoint that creates a new `TaxCode` and one or more
nested `TaxRate` records in a single round-trip.

> **Re-run note (2026-05-11):** This page was refreshed after the
> deployed MCP's `QB_API_URL` env was switched from `http://` to
> `https://` (the proxy nginx now does an HTTP→HTTPS 301 that fetch
> follows by converting POST → GET, which broke every write tool).
> Once that was fixed, this tool re-ran end-to-end with no other
> changes needed.

## Setup

We first listed available tax agencies via `qb_query("TaxAgency")` so
we could attach the new rate to a real agency:

| Id | DisplayName |
|---|---|
| 1 | Arizona Dept. of Revenue |
| 2 | Board of Equalization |
| 3 | CityTaxAgency |

We picked `TaxAgencyId = "1"` (Arizona Dept. of Revenue).

## MCP call

```jsonc
qb_set_tax_rate({
  "tax_code_name": "MCP Check Tax 20260511",
  "tax_rate_details": [
    {
      "TaxRateName": "MCP State 7.25 (20260511)",
      "RateValue": 7.25,
      "TaxAgencyId": "1",
      "TaxApplicableOn": "Sales"
    }
  ],
  "company_id": "9341456698573366"
})
```

### Response (`mcp-responses/01_set_tax_rate.json`)

```json
{
  "TaxCode": "MCP Check Tax 20260511",
  "TaxCodeId": "8",
  "TaxRateDetails": [
    {
      "TaxRateName": "MCP State 7.25 (20260511)",
      "TaxRateId": "8",
      "RateValue": 7.25,
      "TaxAgencyId": "1",
      "TaxApplicableOn": "Sales"
    }
  ]
}
```

The TaxService returned the newly-minted `TaxCodeId=8` and `TaxRateId=8`.

## API verification

### A. `qb_read("TaxCode", id="8")` — `mcp-responses/02_taxcode_read.json`

```json
{
  "TaxCode": {
    "Name": "MCP Check Tax 20260511",
    "Description": "MCP Check Tax 20260511",
    "Active": true,
    "Taxable": true,
    "TaxGroup": true,
    "SalesTaxRateList": {
      "TaxRateDetail": [
        { "TaxRateRef": { "value": "8", "name": "MCP State 7.25 (20260511)" }, "TaxTypeApplicable": "TaxOnAmount", "TaxOrder": 0 }
      ]
    },
    "TaxCodeConfigType": "USER_DEFINED",
    "Id": "8",
    "SyncToken": "0",
    "MetaData": { "CreateTime": "2026-05-11T16:56:32-07:00", "LastUpdatedTime": "2026-05-11T16:56:32-07:00" }
  }
}
```

The new TaxCode round-trips with our exact name, the nested TaxRate
reference, `TaxCodeConfigType=USER_DEFINED`, and a fresh `CreateTime`
timestamp (`2026-05-11T16:56:32-07:00`) confirming it was just
created.

### B. `qb_query("TaxRate")` — `mcp-responses/03_taxrate_query.md`

The TaxRate list now has **8 records** (the additional ones beyond the
original 4 are MCP test artifacts from this and prior verification runs):

| Name | RateValue | DisplayType |
|---|---|---|
| AZ State tax | 7.1 | ReadOnly |
| California | 8 | ReadOnly |
| MCP State 7.25 | 7.25 | ReadOnly |
| **MCP State 7.25 (20260511)** | **7.25** | **ReadOnly** |
| MCP State 7.25 v1 | 7.25 | ReadOnly |
| myNewTaxRateName | 8 | ReadOnly |
| Probe 0.10 | 0.1 | ReadOnly |
| Tucson City | 2 | ReadOnly |

The new rate appears with the exact name and rate value we supplied.

## QBO web verification

QBO's web UI for tax setup goes through `/app/salestax`, which in this
sandbox forwards to the **new sales tax centre setup wizard**
("Let's set up your new and improved sales tax centre"). Until the
wizard is completed, user-created `TaxCode` / `TaxRate` records
created via the API don't surface in the new sales-tax UI; the legacy
`/app/oldsalestax` route returns a 404. This is a sandbox-state quirk,
not an API discrepancy.

The Chart of Accounts (`/app/chartofaccounts`, filter = `tax`) shows
the existing tax-related GL accounts (`CityTaxAgency Payable`,
`Taxes & Licenses`). The new `MCP Check Tax 20260511` does not have
its own GL account because no transaction has yet been posted against
it — QBO only auto-creates the agency-payable account on first usage.

The TaxCode + TaxRate themselves **are** present (proven by the API
read/query above), they just aren't visible in any browseable UI in
this sandbox until used.

![Sales Tax overview wizard](screenshots/01_salestax_center.png)
![Chart of accounts filtered for "tax"](screenshots/02_coa_tax_filter.png)

## Conclusion

`qb_set_tax_rate` correctly creates the `TaxCode` and nested `TaxRate`
records via QBO's TaxService endpoint. End-to-end round-trip is
verified through both `qb_read("TaxCode", "8")` and
`qb_query("TaxRate")`. The web UI does not currently surface
user-created tax codes (sandbox setup state), so the API verification
stands as the canonical proof of success.
