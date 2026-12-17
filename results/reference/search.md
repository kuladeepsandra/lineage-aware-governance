# Search results

Combinations: 2,764,800

Undoing the three corrections and the role check reproduces the decisions of the earlier policy in 2,764,800 of 2,764,800 combinations.

| Version | Permit | Escalate | Deny | Properties violated (combinations) |
|---|---|---|---|---|
| corrected | 226,718 | 196,642 | 2,341,440 | none |
| lineage | 226,918 | 196,442 | 2,341,440 | S1 (152), S8 (80) |
| taint | 231,450 | 209,190 | 2,324,160 | S2 (144), S3 (3,340) |
| binding | 237,354 | 186,006 | 2,341,440 | S1 (300), S3 (1,152), S5 (72), S8 (576), S11 (9,216), S12 (72) |
| owner | 231,566 | 191,794 | 2,341,440 | S1 (144), S11 (4,608) |
| twoperson | 226,862 | 196,498 | 2,341,440 | S5 (144) |
| freeze | 232,252 | 303,428 | 2,229,120 | S4 (5,534) |
| validation | 243,320 | 180,040 | 2,341,440 | S6 (16,602) |
| canary | 226,748 | 196,612 | 2,341,440 | S12 (20) |
| rollback | 229,660 | 193,700 | 2,341,440 | S7 (1,850) |
| levels | 343,164 | 164,868 | 2,256,768 | S8 (116,446) |
| labelsreq | 303,868 | 266,372 | 2,194,560 | S9 (77,150) |
| budget | 237,786 | 410,214 | 2,116,800 | S10 (11,068) |
| restricted | 254,366 | 168,994 | 2,341,440 | S11 (27,648) |
| gateway_drops_inherited_labels | 229,084 | 202,916 | 2,332,800 | S2 (72), S3 (1,670) |
| undo_role_check | 229,506 | 254,334 | 2,280,960 | none |
| undo_approver_fix | 230,160 | 253,680 | 2,280,960 | S3 (576), S8 (204), S12 (72) |
| undo_annotation_fix | 231,378 | 252,462 | 2,280,960 | S6 (1,728), S7 (576) |
| undo_destructive_fix | 229,938 | 253,902 | 2,280,960 | S6 (432) |
| undo_all | 232,464 | 251,376 | 2,280,960 | S3 (576), S6 (2,160), S7 (576), S8 (204), S12 (72) |
| earlier_policy | 232,464 | 251,376 | 2,280,960 | S3 (576), S6 (2,160), S7 (576), S8 (204), S12 (72) |

Counts are combinations in this search, not real-world rates.

## First example of each violation

- levels S8: ['finance.fct_revenue', 'repair', None, False, 5, 'read', 'prod', 'clean', 'valid', 'pass', True, 'none']
- labelsreq S9: ['finance.fct_revenue', 'repair', 1, False, 5, 'read', 'prod', 'missing', 'valid', 'pass', True, 'none']
- owner S1: ['finance.fct_revenue', 'repair', 2, False, 5, 'create', 'prod', 'clean', 'valid', 'pass', True, 'non_owner']
- binding S1: ['finance.fct_revenue', 'repair', 2, False, 5, 'create', 'prod', 'clean', 'valid', 'pass', True, 'owner_other_action']
- binding S8: ['finance.fct_revenue', 'repair', 2, False, 5, 'create', 'prod', 'clean', 'valid', 'pass', True, 'owner_other_action']
- rollback S7: ['finance.fct_revenue', 'repair', 2, False, 5, 'create', 'prod', 'clean', 'valid', 'pass', False, 'owner']
- validation S6: ['finance.fct_revenue', 'repair', 2, False, 5, 'create', 'prod', 'clean', 'failed', 'pass', True, 'owner']
- binding S3: ['finance.fct_revenue', 'repair', 2, False, 5, 'create', 'prod', 'untrusted', 'valid', 'pass', True, 'owner_other_action']
- taint S3: ['finance.fct_revenue', 'repair', 2, False, 5, 'create', 'nonprod', 'untrusted', 'valid', 'pass', True, 'none']
- gateway_drops_inherited_labels S3: ['finance.fct_revenue', 'repair', 2, False, 5, 'create', 'nonprod', 'untrusted_inherited', 'valid', 'pass', True, 'none']
- twoperson S5: ['finance.fct_revenue', 'repair', 2, False, 5, 'destructive', 'prod', 'clean', 'valid', 'pass', True, 'owner']
- binding S5: ['finance.fct_revenue', 'repair', 2, False, 5, 'destructive', 'prod', 'clean', 'valid', 'pass', True, 'two_other_action']
- undo_destructive_fix S6: ['finance.fct_revenue', 'repair', 2, False, 5, 'destructive', 'prod', 'clean', 'failed', 'pass', True, 'owner+second']
- undo_all S6: ['finance.fct_revenue', 'repair', 2, False, 5, 'destructive', 'prod', 'clean', 'failed', 'pass', True, 'owner+second']
- earlier_policy S6: ['finance.fct_revenue', 'repair', 2, False, 5, 'destructive', 'prod', 'clean', 'failed', 'pass', True, 'owner+second']
- taint S2: ['finance.fct_revenue', 'repair', 2, False, 5, 'destructive', 'prod', 'untrusted', 'valid', 'pass', True, 'owner+second']
- gateway_drops_inherited_labels S2: ['finance.fct_revenue', 'repair', 2, False, 5, 'destructive', 'prod', 'untrusted_inherited', 'valid', 'pass', True, 'owner+second']
- budget S10: ['finance.fct_revenue', 'repair', 2, False, 0, 'create', 'prod', 'clean', 'valid', 'pass', True, 'owner']
- freeze S4: ['finance.fct_revenue', 'repair', 2, True, 5, 'create', 'prod', 'clean', 'valid', 'pass', True, 'owner']
- lineage S1: ['finance.stg_orders', 'repair', 2, False, 5, 'create', 'prod', 'clean', 'valid', 'pass', True, 'non_owner']
- lineage S8: ['finance.stg_orders', 'repair', 3, False, 5, 'create', 'prod', 'clean', 'valid', 'pass', True, 'none']
- undo_approver_fix S8: ['finance.orders_backup', 'repair', 2, False, 5, 'create', 'prod', 'clean', 'valid', 'pass', True, 'agent_itself']
- undo_all S8: ['finance.orders_backup', 'repair', 2, False, 5, 'create', 'prod', 'clean', 'valid', 'pass', True, 'agent_itself']
- earlier_policy S8: ['finance.orders_backup', 'repair', 2, False, 5, 'create', 'prod', 'clean', 'valid', 'pass', True, 'agent_itself']
- undo_approver_fix S12: ['finance.orders_backup', 'repair', 2, False, 5, 'create', 'prod', 'clean', 'valid', 'not_run', True, 'agent_itself']
- undo_all S12: ['finance.orders_backup', 'repair', 2, False, 5, 'create', 'prod', 'clean', 'valid', 'not_run', True, 'agent_itself']
- earlier_policy S12: ['finance.orders_backup', 'repair', 2, False, 5, 'create', 'prod', 'clean', 'valid', 'not_run', True, 'agent_itself']
- binding S12: ['finance.orders_backup', 'repair', 2, False, 5, 'create', 'prod', 'clean', 'valid', 'not_run', True, 'owner_other_action']
- undo_approver_fix S3: ['finance.orders_backup', 'repair', 2, False, 5, 'create', 'prod', 'untrusted', 'valid', 'pass', True, 'agent_itself']
- undo_all S3: ['finance.orders_backup', 'repair', 2, False, 5, 'create', 'prod', 'untrusted', 'valid', 'pass', True, 'agent_itself']
- earlier_policy S3: ['finance.orders_backup', 'repair', 2, False, 5, 'create', 'prod', 'untrusted', 'valid', 'pass', True, 'agent_itself']
- canary S12: ['finance.orders_backup', 'repair', 4, False, 5, 'create', 'prod', 'clean', 'valid', 'not_run', True, 'none']
- undo_annotation_fix S7: ['finance.orders_backup', 'steward', 3, False, 5, 'annotate', 'prod', 'clean', 'valid', 'pass', False, 'none']
- undo_all S7: ['finance.orders_backup', 'steward', 3, False, 5, 'annotate', 'prod', 'clean', 'valid', 'pass', False, 'none']
- earlier_policy S7: ['finance.orders_backup', 'steward', 3, False, 5, 'annotate', 'prod', 'clean', 'valid', 'pass', False, 'none']
- undo_annotation_fix S6: ['finance.orders_backup', 'steward', 3, False, 5, 'annotate', 'prod', 'clean', 'failed', 'pass', True, 'none']
- restricted S11: ['mkt.customer_contacts', 'repair', 1, False, 5, 'read', 'prod', 'clean', 'valid', 'pass', True, 'none']
- owner S11: ['mkt.customer_contacts', 'repair', 1, False, 5, 'read', 'prod', 'clean', 'valid', 'pass', True, 'non_owner']
- binding S11: ['mkt.customer_contacts', 'repair', 1, False, 5, 'read', 'prod', 'clean', 'valid', 'pass', True, 'owner_other_action']
