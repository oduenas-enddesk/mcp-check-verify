# `qb_query("TaxRate")` after re-run

After the 2026-05-11 re-run the TaxRate list has **8 records** (was 4 in
the original sandbox baseline; the additions are MCP test artifacts from
the verification runs).

| Name | Description | Active | RateValue | SpecialTaxType | DisplayType | domain | sparse |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AZ State tax | Sales Tax | true | 7.1 | NONE | ReadOnly | QBO | false |
| California | Sales Tax | true | 8 | NONE | ReadOnly | QBO | false |
| MCP State 7.25 | Sales Tax | true | 7.25 | NONE | ReadOnly | QBO | false |
| **MCP State 7.25 (20260511)** | **Sales Tax** | **true** | **7.25** | **NONE** | **ReadOnly** | **QBO** | **false** |
| MCP State 7.25 v1 | Sales Tax | true | 7.25 | NONE | ReadOnly | QBO | false |
| myNewTaxRateName | Sales Tax | true | 8 | NONE | ReadOnly | QBO | false |
| Probe 0.10 | Sales Tax | true | 0.1 | NONE | ReadOnly | QBO | false |
| Tucson City | Sales Tax | true | 2 | NONE | ReadOnly | QBO | false |

The new rate created by this run (`MCP State 7.25 (20260511)`, TaxRateId=8)
appears with the exact name and rate value supplied via `qb_set_tax_rate`.
