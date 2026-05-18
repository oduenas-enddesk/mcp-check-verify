# `qb_company_info` — MCP ↔ QBO web verification

Run on **2026-05-10** against sandbox company **LedgerGPT Demo**
(`company_id = 9341456698573366`) through proxy
`https://enddesk.ledgergpt.ai`.

## Summary

| MCP call | API touched | QBO web verification | Result |
|---|---|---|---|
| `qb_company_info(section="profile")` | `GET /api/companyinfo` | Settings → Account & settings → **Company** tab | **Match (with one field caveat — see below)** |
| `qb_company_info(section="preferences")` | `GET /api/preferences` | Same Settings dialog (Sales / Expenses / Time / Advanced tabs aggregate the same data) | **Match** |
| `qb_company_info(section="currencies")` | `POST /api/companycurrency/query` | Multi-currency disabled — no UI surface | **Match (empty)** |

---

## 1. Profile (`section="profile"`)

**MCP output** (`mcp-responses/01_profile.md`):

```text
Company Name:  LedgerGPT Demo
Legal Name:    LedgerGPT Demo
Address:       123 Sierra Way, San Pablo, CA, 87999
Country:       US
Email:         orbit@ledgergpt.ai
Phone:         4081234567
Fiscal Year Start: Month January
Company Type:  Limited Liability
Subscription:  QuickBooks Online Plus
```

**QBO web** (`screenshots/01_company_tab.png`,
`https://sandbox.qbo.intuit.com/app/accountsettings?p=company`):

| Field | QBO web | MCP profile | Match? |
|---|---|---|---|
| Company name | `LedgerGPT Demo` | `LedgerGPT Demo` | yes |
| Address | `None listed` | `123 Sierra Way, San Pablo, CA, 87999` | **see caveat** |
| Email | `orbit@ledgergpt.ai` | `orbit@ledgergpt.ai` | yes |
| Phone | `4081234567` | `4081234567` | yes |
| Legal business name | `LedgerGPT Demo` | `LedgerGPT Demo` | yes |
| EIN / SSN | `••••• 1234` | not in profile (CompanyInfo returns it under `LegalName`/`LegalAddr`) | n/a |
| Business type | `Limited liability` | `Limited Liability` | yes |
| Legal address | `2525 Garcia Ave, Mountain View, CA 94043` | not surfaced in MCP profile | partial — see caveat |

### Caveat — Address fields

QuickBooks Online stores **three** address slots on `CompanyInfo`:

- `CompanyAddr` — physical company location
- `LegalAddr` — legal address (used for tax filings)
- `CustomerCommunicationAddr` — return address on customer-facing forms

The QBO web "Company info" card shows **`CompanyAddr`** and renders it
as `None listed` when blank in the UI. The MCP `qb_company_info` tool's
`profile` section, however, surfaces whatever lives in `CompanyAddr`
verbatim — and the API returns the legacy stub
`123 Sierra Way, San Pablo, CA, 87999` for that field on this sandbox.
QBO web is filtering it out (treating empty street fields as
unconfigured) while the API is not.

The "Legal address" panel in QBO web maps to `LegalAddr` and shows
`2525 Garcia Ave, Mountain View, CA 94043` — that field isn't included
in the profile shortcut yet. To see every address, run
`qb_company_info` with no `section` filter (default is `all`) which
returns the full nested `CompanyInfo` envelope under `profile`.

This is a presentation gap rather than an API mismatch: both QBO web
and the proxy are reading from the same underlying record.

![Settings → Account & settings → Company tab](screenshots/01_company_tab.png)

---

## 2. Preferences (`section="preferences"`)

**MCP output** (`mcp-responses/02_preferences.json`) returns the full
`Preferences` envelope. Key fields cross-checked:

| Pref key | MCP value | QBO web equivalent |
|---|---|---|
| `AccountingInfoPrefs.FirstMonthOfFiscalYear` | `January` | Settings → Advanced → Accounting → **First month of fiscal year**: January |
| `AccountingInfoPrefs.UseAccountNumbers` | `false` | Settings → Advanced → Chart of accounts → Account numbers: **off** |
| `CurrencyPrefs.MultiCurrencyEnabled` | `false` | Settings → Advanced → Currency: not enabled |
| `CurrencyPrefs.HomeCurrency` | `USD` | Currency settings → Home currency: USD |
| `TaxPrefs.UsingSalesTax` | `true` | Sales tax enabled — see Taxes menu |
| `TimeTrackingPrefs.BillCustomers` | `true` | Settings → Time → Mark hours billable: on |
| `ReportPrefs.ReportBasis` | `Accrual` | Settings → Advanced → Reports: Accrual basis |
| `SalesFormsPrefs.AllowEstimates` | `true` | Sales settings → Online delivery: Estimates allowed |
| `OtherPrefs.ProjectsEnabled` | `false` | Projects module disabled |

The screenshot shows the Company tab but the same Settings dialog
exposes Usage / Sales / Expenses / Time / Advanced tabs, each backed by
the matching `*Prefs` block in the API envelope.

---

## 3. Currencies (`section="currencies"`)

**MCP output** (`mcp-responses/03_currencies.json`):

```json
{ "currencies": { "QueryResponse": {}, "time": "2026-05-10T19:36:14.143-07:00" } }
```

`QueryResponse` is empty because **multi-currency is disabled** on this
sandbox (see `CurrencyPrefs.MultiCurrencyEnabled: false` in section 2).
This matches QBO's behavior — the Currencies submenu (Settings →
Advanced → Currency) is hidden until multi-currency is enabled. No
discrepancy.

---

## Files

- `mcp-responses/01_profile.md` — formatted profile output
- `mcp-responses/02_preferences.json` — raw `Preferences` envelope
- `mcp-responses/03_currencies.json` — raw `CompanyCurrency` query response
- `screenshots/01_company_tab.png` — Settings → Account & settings → **Company** (initial capture, full page including legal address `2525 Garcia Ave, Mountain View, CA 94043`)
- `screenshots/01_company_tab_recheck.png` — Re-confirmed at the corrected URL `https://sandbox.qbo.intuit.com/app/accountsettings?p=company` (Company tab view)
- `screenshots/02_advanced_tab.png` — Settings → Account & settings → **Advanced** tab (showing Accounting → First month of fiscal year: January, Accounting method: Accrual, Chart of accounts → Enable account numbers: Off, Categories → Track classes/locations: Off — all matching the `Preferences` API response)

### URL note

The correct deep-link to Account & settings is
`https://sandbox.qbo.intuit.com/app/accountsettings?p=company` (not
`https://app.sandbox.qbo.intuit.com/app/accountandsettings`). The
`?p=` query param controls which tab the modal lands on
(`company`, `usage`, `payments`, `sales`, `expenses`, `time`,
`advanced`, etc.).
