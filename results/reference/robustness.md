# Random risk tiers and wrong lineage

1,000 draws per row; median and 5th to 95th percentile of the 50 changes.

## dbt_shopify

With full lineage and the main high-risk rule, 14 of 50 changes escalate.

| High-risk models drawn from | Share | Models drawn | Escalated by declared risk | Added by inheritance | Draws in which inheritance added any |
|---|---|---|---|---|---|
| all models | 1% | 3 of 266 | 0 (0 to 2) | 0 (0 to 7) | 361 |
| all models | 5% | 13 of 266 | 2 (0 to 9) | 5 (0 to 13) | 867 |
| all models | 10% | 27 of 266 | 4 (1 to 13) | 8 (2 to 16) | 986 |
| all models | 20% | 53 of 266 | 9 (3 to 19) | 11 (5 to 20) | 1000 |
| models with nothing downstream | 1% | 1 of 41 | 0 (0 to 2) | 0 (0 to 7) | 377 |
| models with nothing downstream | 5% | 2 of 41 | 0 (0 to 3) | 2 (0 to 11) | 601 |
| models with nothing downstream | 10% | 4 of 41 | 1 (0 to 9) | 6 (0 to 15) | 849 |
| models with nothing downstream | 20% | 8 of 41 | 3 (0 to 11) | 10 (2 to 19) | 985 |

| Lost | Links lost without notice: missed escalations, both designs | Entries missing: denied by the complete policy | missed by the complete policy | missed by B5 |
|---|---|---|---|---|
| 5% | 0 (0 to 3) | 7 (0 to 18) | 0 (0 to 0) | 0 (0 to 4) |
| 10% | 1 (0 to 4) | 13 (4 to 25) | 0 (0 to 0) | 1 (0 to 5) |
| 20% | 3 (1 to 6) | 22 (10 to 33) | 0 (0 to 0) | 2 (0 to 6) |
| 40% | 6 (3 to 9) | 32 (22 to 43) | 0 (0 to 0) | 4 (1 to 7) |

| Age of the lineage in days | Design | Permit | Escalate | Deny | Missed escalations | Left out |
|---|---|---|---|---|---|---|
| 30 | Complete | 27 | 14 | 9 | 0 | 0 |
| 30 | B5 | 27 | 23 | 0 | 0 | 0 |
| 90 | Complete | 20 | 12 | 18 | 0 | 0 |
| 90 | B5 | 20 | 30 | 0 | 0 | 0 |
| 180 | Complete | 18 | 12 | 20 | 0 | 0 |
| 180 | B5 | 18 | 32 | 0 | 0 | 0 |
| 365 | Complete | 16 | 9 | 25 | 0 | 0 |
| 365 | B5 | 16 | 34 | 0 | 0 | 0 |

OPA and the short rules agree on 6,000 of 6,000 sampled decisions.

## tuva_core

With full lineage and the main high-risk rule, 16 of 50 changes escalate.

| High-risk models drawn from | Share | Models drawn | Escalated by declared risk | Added by inheritance | Draws in which inheritance added any |
|---|---|---|---|---|---|
| all models | 1% | 13 of 1324 | 0 (0 to 2) | 15 (7 to 26) | 1000 |
| all models | 5% | 66 of 1324 | 2 (0 to 6) | 26 (19 to 32) | 1000 |
| all models | 10% | 132 of 1324 | 5 (1 to 9) | 28 (22 to 33) | 1000 |
| all models | 20% | 265 of 1324 | 10 (5 to 16) | 27 (22 to 33) | 1000 |
| models with nothing downstream | 1% | 3 of 337 | 0 (0 to 1) | 1 (0 to 18) | 585 |
| models with nothing downstream | 5% | 17 of 337 | 0 (0 to 2) | 19 (7 to 28) | 997 |
| models with nothing downstream | 10% | 34 of 337 | 1 (0 to 3) | 25 (13 to 34) | 1000 |
| models with nothing downstream | 20% | 67 of 337 | 2 (0 to 4) | 30 (22 to 38) | 1000 |

| Lost | Links lost without notice: missed escalations, both designs | Entries missing: denied by the complete policy | missed by the complete policy | missed by B5 |
|---|---|---|---|---|
| 5% | 0 (0 to 3) | 28 (21 to 34) | 0 (0 to 0) | 0 (0 to 6) |
| 10% | 1 (0 to 4) | 33 (28 to 39) | 0 (0 to 0) | 1 (0 to 8) |
| 20% | 3 (1 to 6) | 37 (33 to 43) | 0 (0 to 0) | 3 (0 to 8) |
| 40% | 7 (3 to 10) | 43 (38 to 46) | 0 (0 to 0) | 5 (1 to 8) |

| Age of the lineage in days | Design | Permit | Escalate | Deny | Missed escalations | Left out |
|---|---|---|---|---|---|---|
| 30 | Complete | 28 | 15 | 7 | 0 | 0 |
| 30 | B5 | 28 | 22 | 0 | 0 | 0 |
| 90 | Complete | 27 | 14 | 9 | 0 | 0 |
| 90 | B5 | 27 | 23 | 0 | 0 | 0 |
| 180 | Complete | 24 | 12 | 14 | 0 | 0 |
| 180 | B5 | 24 | 26 | 0 | 0 | 0 |
| 365 | Complete | 21 | 13 | 16 | 0 | 0 |
| 365 | B5 | 21 | 29 | 0 | 0 | 0 |

OPA and the short rules agree on 6,000 of 6,000 sampled decisions.
