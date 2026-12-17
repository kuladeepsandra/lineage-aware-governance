# Historical replay of 50 SQL changes in a public dbt project (tuva_core)

Changes: 50 from 50 commits, 2026-03-08 to 2026-11-11; 44 different models; graphs of 329 to 1202 models.

Risk tiers, agent, validation, and context are simulated.

## High risk: core tables of patients, eligibility, medical claims, and pharmacy claims

Declared high: 2. Declared low, high through lineage: 14.

| Design | Clean: permit | Clean: escalate | Untrusted: permit | Untrusted: escalate |
|---|---|---|---|---|
| B2 | 48 | 2 | 48 | 2 |
| B3 | 34 | 16 | 34 | 16 |
| B4 | 34 | 16 | 34 | 16 |
| B5 | 34 | 16 | 0 | 50 |
| Complete | 34 | 16 | 0 | 50 |

## High risk: core medical claims only

Declared high: 1. Declared low, high through lineage: 9.

| Design | Clean: permit | Clean: escalate | Untrusted: permit | Untrusted: escalate |
|---|---|---|---|---|
| B2 | 49 | 1 | 49 | 1 |
| B3 | 40 | 10 | 40 | 10 |
| B4 | 40 | 10 | 40 | 10 |
| B5 | 40 | 10 | 0 | 50 |
| Complete | 40 | 10 | 0 | 50 |

## High risk: every core table (no stg_ or int_ marker)

Declared high: 10. Declared low, high through lineage: 21.

| Design | Clean: permit | Clean: escalate | Untrusted: permit | Untrusted: escalate |
|---|---|---|---|---|
| B2 | 40 | 10 | 40 | 10 |
| B3 | 19 | 31 | 19 | 31 |
| B4 | 19 | 31 | 19 | 31 |
| B5 | 19 | 31 | 0 | 50 |
| Complete | 19 | 31 | 0 | 50 |
