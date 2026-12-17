# Historical replay on two public dbt projects

| Project | Source | Data |
|---|---|---|
| dbt_shopify | https://github.com/fivetran/dbt_shopify, Copyright Fivetran, Apache License 2.0 | this folder |
| tuva-core | https://github.com/tuva-health/tuva-core, Tuva Health, Apache License 2.0 | `tuva_core/` |

Licence text: https://www.apache.org/licenses/LICENSE-2.0. No SQL from either project is copied here. The JSON files
hold commit identifiers, file paths, hashes, model names, and the dependencies between models.

| File | Contents |
|---|---|
| `commits.json` | Single-parent commits that touched `models/`, newest first: 95 for dbt_shopify, and the newest 97 of 680 for tuva-core |
| `selection.csv` | The 72 commits visited in each project and the number of eligible files in each commit |
| `selected.json` | The 50 selected changes, one per commit |
| `graphs.json` | For each selected commit, the dependency graph of its parent commit |
| `stale.json` | For each selected commit, the part of the lineage downstream of the changed model 30, 90, 180, and 365 days earlier |
| `second_project_candidates.csv` | The search results in order, up to the project selected, with the condition that each one failed |
| `extract.py` | Rebuilds the first four files, except `commits.json`, from a clone of the repository and compares them |
| `stale.py` | Rebuilds `stale.json` from a clone and compares it |
| `replay.py` | Makes the decisions with OPA |
| `robustness.py` | Random risk tiers, missing links, missing entries, and old lineage. Seed 20261216, 1,000 draws for each setting |
| `protocol.md` | Rules for the second project and the robustness tests, written before they were run, and what happened afterwards |

**Commands,** from the folder above this one:

```
python case_study/replay.py path/to/opa        # decisions for all 100 changes: case_study.csv, case_study_tuva_core.csv
python case_study/robustness.py path/to/opa    # Table 8: robustness.md, robustness.json, robustness_draws.csv

# only to rebuild the samples and the older lineage from the original repositories
git clone https://github.com/fivetran/dbt_shopify
git clone https://github.com/tuva-health/tuva-core
python case_study/extract.py dbt_shopify
python case_study/extract.py tuva-core tuva_core
python case_study/stale.py dbt_shopify
python case_study/stale.py tuva-core tuva_core
```

**Random draws.** Each setting has its own generator, seeded with the text of the seed, the test, and the share, so any
row can be repeated alone. A draw gives a model the same tier, or removes the same link or entry, in every commit of the
project. `results/reference/robustness_draws.csv` holds the result of every draw behind Table 8 and the random tiers.

**Older lineage.** For each change we take the newest first-parent ancestor of its parent commit that is at least 30, 90,
180, or 365 days older by commit date, and build its graph in the same way. A model with no entry there yet is a gap.

**Missed escalation.** A change that escalates with full lineage and is permitted with the damaged one. The tiers are
simulated, so this does not mean that the change was unsafe.

**Selection.** A file is eligible if it is a `.sql` file under `models/`, exists before and after the commit, and
differs apart from outer white space. One eligible file per commit is taken, the one with the smallest SHA-256 of
commit identifier and path, until there are 50. The rule of one file per commit was set after a first look at
dbt_shopify showed that 50 single files came from only seven commits.

**Simulated.** The risk tiers, the agent and its grant, the validation result, the rollback plan, and the origin of
the context. The SQL was not run. Nothing is known about how the original changes were approved.

**Limits.** Edges come from literal references with one argument. Both branches of a condition count, and
references built by macros are missed. Several changes touch the same model, so the 50 are not independent.
