# Inherited risk and content origin, separately and together

Combinations compared: 1,492,992. Wrong permits and avoidable stops are scored with the six general properties that apply.

| Design | Mechanism | Permit | Escalate | Deny | Wrong permits | Avoidable stops |
|---|---|---|---|---|---|---|
| B4_declared | neither | 438,720 | 390,720 | 663,552 | 19,680 | 86,688 |
| B4 | inherited risk | 435,840 | 393,600 | 663,552 | 16,800 | 86,688 |
| B5_declared | content origin | 420,720 | 408,720 | 663,552 | 1,680 | 86,688 |
| B5 | both | 419,040 | 410,400 | 663,552 | 0 | 86,688 |

Properties violated by the wrong permits:

- B4_declared: S1 1,680; S1 and S3 1,200; S3 16,800
- B4: S3 16,800
- B5_declared: S1 1,680
- B5: none

Compared with Open Policy Agent: 5,529,600 decisions of the two new designs, 0 different.

## Replay of 50 changes to each project

Missed: escalated by B5 and permitted by the design.

| Project | Design | Clean: escalated | Clean: missed | Untrusted: escalated | Untrusted: missed |
|---|---|---|---|---|---|
| dbt_shopify | B4_declared | 2 | 12 | 2 | 48 |
| dbt_shopify | B4 | 14 | 0 | 14 | 36 |
| dbt_shopify | B5_declared | 2 | 12 | 50 | 0 |
| dbt_shopify | B5 | 14 | 0 | 50 | 0 |
| tuva_core | B4_declared | 2 | 14 | 2 | 48 |
| tuva_core | B4 | 16 | 0 | 16 | 34 |
| tuva_core | B5_declared | 2 | 14 | 50 | 0 |
| tuva_core | B5 | 16 | 0 | 50 | 0 |
