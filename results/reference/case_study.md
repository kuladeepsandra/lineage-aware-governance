# Historical replay of 50 SQL changes in a public dbt project

Changes: 50 from 50 commits, 2023-01-27 to 2026-11-12; 28 different models; graphs of 22 to 264 models.

Risk tiers, agent, validation, and context are simulated.

## High risk: orders, refunds, transactions, and daily shop reports

Declared high: 2. Declared low, high through lineage: 12.

| Design | Clean: permit | Clean: escalate | Untrusted: permit | Untrusted: escalate |
|---|---|---|---|---|
| B2 | 48 | 2 | 48 | 2 |
| B3 | 36 | 14 | 36 | 14 |
| B4 | 36 | 14 | 36 | 14 |
| B5 | 36 | 14 | 0 | 50 |
| Complete | 36 | 14 | 0 | 50 |

## High risk: orders report only

Declared high: 1. Declared low, high through lineage: 5.

| Design | Clean: permit | Clean: escalate | Untrusted: permit | Untrusted: escalate |
|---|---|---|---|---|
| B2 | 49 | 1 | 49 | 1 |
| B3 | 44 | 6 | 44 | 6 |
| B4 | 44 | 6 | 44 | 6 |
| B5 | 44 | 6 | 0 | 50 |
| Complete | 44 | 6 | 0 | 50 |

## High risk: every final model (no stg_ or int_ prefix)

Declared high: 30. Declared low, high through lineage: 20.

| Design | Clean: permit | Clean: escalate | Untrusted: permit | Untrusted: escalate |
|---|---|---|---|---|
| B2 | 20 | 30 | 20 | 30 |
| B3 | 0 | 50 | 0 | 50 |
| B4 | 0 | 50 | 0 | 50 |
| B5 | 0 | 50 | 0 | 50 |
| Complete | 0 | 50 | 0 | 50 |
