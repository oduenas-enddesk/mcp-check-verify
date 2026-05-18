# Initial Azure AI Search Index Status (before any qb_index_dataset calls in this run)

| Dataset | Index Name | Documents | Storage |
| --- | --- | --- | --- |
| general_ledger | demo-general-ledger-ledgergpt-demo | 0 | 0.0 KB |
| transaction_list | demo-transaction-list-ledgergpt-demo | 0 | 0.0 KB |
| profit_and_loss_detail | demo-profit-and-loss-detail-ledgergpt-demo | 0 | 0.0 KB |
| purchase | demo-purchase-ledgergpt-demo | 0 | 0.0 KB |
| deposit | demo-deposit-ledgergpt-demo | Not indexed | — |
| invoice | demo-invoice-ledgergpt-demo | Not indexed | — |

The first 4 indexes already existed (presumably from prior smoke
tests) but had zero documents. `deposit` and `invoice` indexes did
not yet exist.
