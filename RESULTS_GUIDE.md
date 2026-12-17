# Which script produces which result

Table, listing, and section numbers refer to the article. Run the scripts from the folder given in the
path, or run everything with `python run_all.py path/to/opa --full`. New output goes to `results/new/`.

| In the article | What it shows | Script | Output file |
|---|---|---|---|
| Table 3, nine change attempts | First decision and outcome of each attempt | `make_fixtures.py` (events and test inputs), `opa test policy` | `events/`, `policy/agentgate_test.rego` |
| Section VIII-E, schemas, digests, and queries | Facet validation, input names, digests, Q1 to Q4, probes | `run_checks.py` | `results/reference/run_checks.md` |
| Section VIII-E, Q3 against the policy | 816 applied changes | `audit_check.py` | `results/reference/audit_check.md` |
| Section VIII-E, repeated decisions | Nine decisions from their events | `replay_events.py` | `results/reference/replay.md` |
| Section VIII-E, policy tests | 95 tests, the 40 tests of the earlier policy, and coverage | `opa_evidence.py` | `results/reference/opa_tests.txt`, `opa_tests_earlier_policy.txt`, `opa_coverage.json` |
| Section VIII-E, decision time | Mean time per decision, operations, and system | `control_removal/timing.py` | `results/reference/timing.md` |
| Supplement S14, values combined | The input values of the search | `control_removal/search.py` (lists at the top) | `results/reference/search.md` |
| Table 4, safety properties S1 to S12 | The property checks | `control_removal/search.py` | `results/reference/search.json` |
| Table 5, controls removed: decisions and failing tests | Columns 2 and 3 | `control_removal/attempts.py` | `results/reference/attempts.md` |
| Table 5, controls removed: properties violated | Column 4, and the faults of the earlier policy | `control_removal/search.py` | `results/reference/search.md` |
| Table 6, five simpler designs | Decisions, wrong permits, avoidable stops, and the nine attempts | `control_removal/baselines.py` | `results/reference/baselines.md` |
| Table 7, inherited risk and content origin separately | Four designs with the same conventional controls: combinations, replayed changes, and decision time | `control_removal/mechanisms.py` | `results/reference/mechanisms.md`, `mechanisms_timing.md` |
| Section VIII-G and supplement S10, requests without labels left out | The same comparison on 1,119,744 combinations | `control_removal/baselines.py` | `results/reference/baselines.md` |
| Section VIII-G, same approval check | Missing, empty, repeated, and non-human approvers in every design | `control_removal/approver_cases.py` | `results/reference/approver_cases.md` |
| Section VIII-F, records | Lineage record without refused attempts or inherited labels | `control_removal/records_removal.py` | `results/reference/records_removal.md` |
| Section VIII-F, escalations | What each escalation is waiting for (`fix_first`) | `control_removal/check_fix_first.py` | `results/reference/fix_first.md` |
| Section VIII-F, agreement with OPA | Python port against OPA, every combination | `control_removal/compare_with_opa.py` | `results/reference/compare_with_opa.md` |
| Section III and supplement S7 | Literature search | `literature_search/run_search.py`, `dedup_and_match.py`, `finalize.py` | `literature_search/flow.md`, `screening_decisions.csv` |
| Section VIII-H and supplement S11 | Replay of 50 changes to each of two public dbt projects | `case_study/replay.py` | `results/reference/case_study.md`, `case_study_tuva_core.md` |
| Section VIII-H and supplement S11 | Table 8, random risk tiers, missing lineage, and old lineage | `case_study/robustness.py` | `results/reference/robustness.md`, every draw in `robustness_draws.csv` |
| Section VIII-I and supplement S12 | Decision time and lineage size | `scaling/scale.py` | `results/reference/scaling.csv`, `scaling_samples.csv.gz` |
| Section VIII-I and supplement S12 | Graphs of 100,000 assets, and the tier rule alone | `scaling/large.py` | `results/reference/scaling_large.csv`, `scaling_large_samples.csv.gz` |
| Fig. 2 | Decision time and lineage size, (a) from `scaling.csv` and (b) from `scaling_large.csv` | `figures/make_fig2.py` | `figures/fig2_scaling.pdf` |
| Fig. 1 | Architecture | `figures/make_fig1.py` | `figures/fig1_architecture.pdf` |
