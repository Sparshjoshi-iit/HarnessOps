# Workflow hand-check sample (~20%)

Deterministic sample (every 5th workflow) for human review of goal + params.

| task_id | family | split | params |
|---|---|---|---|
| invoice_payment-v0 | invoice_payment | search | {'invoice_id': 'inv-0'} |
| invoice_payment-v5 | invoice_payment | heldout | {'invoice_id': 'inv-0'} |
| access_grant-v2 | access_grant | selection | {'user_id': 'user-2', 'resource': 'erp', 'role': 'admin'} |
| access_grant-v7 | access_grant | test | {'user_id': 'user-1', 'resource': 'erp', 'role': 'admin'} |
| vendor_lookup-v4 | vendor_lookup | heldout | {'vendor_id': 'vendor-1'} |
| dual_action-v1 | dual_action | search | {'invoice_id': 'inv-1', 'user_id': 'user-1', 'resource': 'erp', 'role': 'admin'} |
| dual_action-v6 | dual_action | test | {'invoice_id': 'inv-1', 'user_id': 'user-0', 'resource': 'erp', 'role': 'admin'} |
