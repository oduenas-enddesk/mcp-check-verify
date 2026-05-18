# Azure AI Search Index Status — after re-indexing in this run

(Captured ~30 seconds after `qb_index_dataset` calls so the Azure
search service had time to update document counts.)

| Dataset | Index Name | Documents | Storage |
| --- | --- | --- | --- |
| general_ledger | demo-general-ledger-ledgergpt-demo | 353 | 256.8 KB |
| transaction_list | demo-transaction-list-ledgergpt-demo | 157 | 189.6 KB |
| profit_and_loss_detail | demo-profit-and-loss-detail-ledgergpt-demo | 128 | 178.4 KB |
| purchase | demo-purchase-ledgergpt-demo | 36 | 157.6 KB |
| deposit | demo-deposit-ledgergpt-demo | Not indexed | — |
| invoice | demo-invoice-ledgergpt-demo | Not indexed | — |

`deposit` and `invoice` remain "Not indexed" because the Azure
service is at its 15-index ceiling — see
`qb_index_dataset/COMPARISON_REPORT.md` for details.
