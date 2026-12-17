# Rules for the added tests

Written 2026-12-17T00:45Z, before any of these tests was run. The replay of dbt_shopify with three sets of
risk tiers, and the timing up to 10,000 assets, were already known. The policy and its tests are not changed.

## A. Second project
GitHub repository search, query "topic:dbt", most stars first. Take the first repository that meets all of these:
1. it is a dbt project itself (dbt_project.yml in the root), and not a tool, a tutorial, or a demonstration;
2. it is not published by Fivetran;
3. its licence is an OSI-approved one;
4. the default branch has at least 100 SQL files under models/;
5. at least 50 single-parent commits change an existing model under the sampling rule of dbt_shopify.
Sampling, graphs, requests, and designs are the same as for dbt_shopify. High-risk models are declared by a rule written
after reading the model names and before computing any decision. All results are reported, whatever they show.

## B. Random risk tiers (both projects)
A share of 1, 5, 10, and 20 percent of the models is declared high, the rest low. Two ways of drawing: from all models, and
from models with no downstream model. 1,000 draws each, seed 20261216. A model keeps its tier in all commits of one draw.
Measure: escalations from the declared tier alone and the extra escalations from inheritance, median and 5th to 95th percentile.

## C. Wrong lineage (both projects), with the main high-risk rule
1. Links missing without notice: every link is removed with probability 5, 10, 20, and 40 percent, 1,000 draws, same seed.
   Measure: changes that escalate with full lineage and are permitted with the damaged one.
2. Known gaps: the lineage entry of a model is missing with the same probabilities. Measure: changes denied, and changes wrongly permitted.
3. Stale lineage: the graph is the one from 30, 90, 180, and 365 days before the parent commit. Same measures.
   A change whose older graph would predate the project's first models is left out and counted.

## D. Larger graphs
Chain, four-way tree, and star of 100,000 assets, B5 and the complete policy, three rounds of 100 requests, otherwise as before.
The time of the effective-tier query alone is measured beside the full decision, for 100 to 100,000 assets.

## Added 2026-12-17T00:50Z, after reading model names and before any decision on the second project
Rule A, applied to positions 1 to 70 of the search (copy of the list kept): the first repository that meets conditions 1 to 4 is
tuva-health/tuva-core (position 46, Apache-2.0, 337 SQL files under models/). Condition 5 can be checked only with its history.
High risk, main rule: the core tables of patients, eligibility, medical claims, and pharmacy claims, core__(patient|eligibility|medical_claim|pharmacy_claim).
High risk, narrow rule: core__medical_claim only. High risk, wide rule: every core__ model without a staging or intermediate marker (core__stg_, core__int_).
Correction to C2: with a missing entry, B5 skips the missing part instead of denying, so B5 and the complete policy are reported separately.

## What happened after that
- Condition 5 holds: tuva-core gave 50 changes from the 72 newest of its 680 single-parent commits that touch models/.
- Tests B and C1 to C3 were first tried on dbt_shopify alone with draft code. A comparison with OPA showed that the draft described B5
  wrongly when entries are missing, and this was corrected. The published results come from new draws for both projects. No rule was changed.
- The first timing run of D was stopped and discarded, because the other tests ran on the same computer at the same time.
