# Lineage-Aware Governance for AI-Native Data Platforms: supplementary artefacts

Supplementary material for the article "Lineage-Aware Governance for AI-Native Data Platforms: A Reference Architecture and Executable Policy for AI Agents", 2026. This is version 1.0.0. It replaces an earlier public
version, which has been withdrawn.

The repository contains every checkable artefact described in the paper: the three
agent-aware OpenLineage facets, the events of the demonstration scenario, the autonomy-gate
policy and its tests, the forensic queries, and a script that executes them.

## Contents

| Path | Contents |
|---|---|
| `schemas/` | JSON Schemas (Draft 2020-12) for `ainp_agentAction`, `ainp_agentChange`, and `ainp_agentProvenance`, in the OpenLineage custom-facet layout. Also a local stub of the OpenLineage 2-0-2 base facet definitions for offline validation |
| `events/` | OpenLineage events for every case of the demonstration scenario (c1 to c8b), and one later run of the data job |
| `probes/` | 13 applied changes used to test query Q3: six that the schema accepts (`valid/`, of which two are properly approved or need no approval) and seven with an approval record that the schema rejects (`invalid/`) |
| `replay/` | The governance state behind each recorded decision: policy version and digest, registry, role table, catalogue, lineage, freeze, and budget. `replay_events.py` repeats the nine decisions from it |
| `policy/` | The Rego autonomy-gate policy (`agentgate.rego`), its 95 tests (40 generated from the case definitions, 55 added while the policy was analysed and revised), and the registry, role table, catalogue, and lineage data used by the tests |
| `control_removal/` | The bounded policy evaluation: Python port (`port.py`), input generator and safety properties (`search.py`), nine change attempts (`attempts.py`), lineage record (`records_removal.py`), five simpler designs (`baselines.py`, `baseline_policies/`), inherited risk and content origin tested separately (`mechanisms.py`), what each escalation waits for (`check_fix_first.py`), approval evidence in every design (`approver_cases.py`), comparison with OPA (`compare_with_opa.py`), timing (`timing.py`), and every policy variant in Rego (`policy_variants/`). The earlier policy is there with its own data and 40 tests |
| `results/reference/` | The published results, including what OPA itself reported (version and checksum, strict check, every test, coverage) and the raw timing. No script writes here. New runs go to `results/new/`, and `compare_results.py` compares the two |
| `action_digest.py` | The canonical form of an action and its digest |
| `case_study/` | Replay of 50 past changes to each of two public dbt projects, with simulated risk tiers, agent, and context, and the tests with random risk tiers and with missing or old lineage: the samples, the dependency graphs, the rules written before the tests (`protocol.md`), the candidates for the second project, and the scripts. See its own `README.md` |
| `scaling/` | Decision time of B5 and the complete policy on synthetic lineage graphs of 10 to 10,000 assets (`scale.py`) and up to 100,000 assets (`large.py`) |
| `audit_check.py` | Tests Q3 against the policy and properties S1 and S5 on 816 applied changes |
| `RESULTS_GUIDE.md` | Which script and output file stand behind each results table in the article |
| `queries/` | Forensic queries Q1 to Q4 (SQLite JSON functions). Q1 returns the latest recorded applied change to a column definition; Q3 reports applied changes without the approval that properties S1 and S5 require (the owner for a high-risk production change, the owner and a second person for a destructive action), verified and bound to the action digest; missing fields count as not approved, and the owner comes from the catalogue version in force; Q4 reports attempts whose context contained retrieved data (presence, not causation), one row per attempt, target, and untrusted source, with the run identifier |
| `figures/` | Fig. 1 and Fig. 2 (vector PDF and PNG) and the scripts that draw them |
| `literature_search/` | Documented re-run of the database search (29 Nov 2026): scripts, search log, all fetched and deduplicated records, screening protocol, every screening decision, selection flow (`flow.md`), and the match against the paper's references |
| `prov_o_mapping.md` | Full W3C PROV-O reading of the facets |
| `regulatory_mapping.md` | Full crosswalk of platform controls to the NIST AI RMF, NIST AI 600-1, the EU AI Act, ISO/IEC 42001, the GDPR, and SOX 404, with supporting/analogous marks and the verification status of each framework's references |
| `run_all.py` | Runs every check in one command and stops with a failing exit status if any test, decision, count, or published result does not match |
| `requirements.txt` | Python packages and the versions used |
| `make_fixtures.py` | Generates the events, the first 40 policy tests, and the policy data from one set of case definitions |
| `run_checks.py` | Validates the events against the schemas, checks policy-input names, recomputes the action digests, runs Q1 to Q4 and the probes |

## Corrections to the earlier policy

An earlier version of the policy had faults, which the article reports. It is kept in
`control_removal/policy_variants/earlier_policy/` so that the comparison can be repeated. Its 40 tests pass with
`opa test control_removal/policy_variants/earlier_policy`.

- **Approver.** An approval now needs at least one person who is not the requesting agent. The earlier policy accepted an agent as its own approver for writes to low- and medium-risk assets.
- **Annotations.** A Steward's automatic annotation now needs independent validation and a rollback plan.
- **Destructive actions.** They now need independent validation as well as two approvers and a rollback plan.
- **Facts.** The effective risk tier is computed from `data.lineage`; it was typed into `data.json` before. Unknown context labels, a missing freeze status, an unknown classification, and a level that is not a whole number from 0 to 4 now deny.
- **Role.** The policy now checks the action kind against the table of what each role may request. The earlier policy left this to the gateway, and the simpler designs already checked it.
- **Action digest.** It now covers the namespace, the target version, the environment, and the operation as well as the agent, asset, kind, and columns, so an approval for a test environment cannot be used in production.
- **Query Q3** now requires a person among the approvers, the owner where the policy needs the owner, and a second person for destructive actions. It no longer reports permitted changes outside production. The schema rejects an approval by a person that names nobody or has no digest.
- **Query Q4** returns the run identifier, so attempts can be counted correctly.
- **Unknown risk.** If lineage or a declared tier is missing for an asset or for anything downstream of it, every change to it is now denied, even with approval.
- **Escalations.** The policy also returns `fix_first`, the list of what must be corrected before an approval can help.
- 55 new tests (95 in total) and the bounded policy evaluation, with a comparison against five simpler designs.

The first three changes and the role check account for every difference between the two policies in the search.

## Reproduce

The times in the article were measured on a laptop with an Intel Core i7-8550U processor (1.80 GHz) and 16 GB of memory. It was in normal use and not idle, so the slower percentiles include the effect of other programs.

Versions used: Python 3.15.2, `jsonschema` 4.26.0, `matplotlib` 3.11.2 (figures only), SQLite 3.53.4 (bundled with Python), [Open Policy Agent](https://www.openpolicyagent.org/) 1.23.0, on Windows 11. Python 3.10 or later should work.

```
pip install -r requirements.txt
python run_all.py path/to/opa           # every check except the slow ones, about 15 minutes
python run_all.py path/to/opa --full    # also the comparison with OPA and the timing, about four hours
```

Single steps:

```
opa test policy -v                      # 95 policy tests
opa test control_removal/policy_variants/earlier_policy    # the 40 tests of the earlier policy
python run_checks.py                    # schemas, names, digests, queries Q1-Q4, probes
python audit_check.py path/to/opa       # Q3 against the policy
python replay_events.py path/to/opa     # repeat the nine recorded decisions
python figures/make_fig2.py              # Fig. 2 from the published timing
python opa_evidence.py path/to/opa      # what OPA reports
python compare_results.py               # new results against results/reference
python case_study/replay.py path/to/opa # 50 changes to each of two public dbt projects
python case_study/robustness.py path/to/opa # Table 8, random risk tiers, missing and old lineage
python scaling/scale.py path/to/opa     # run on an idle computer; about an hour
python scaling/large.py path/to/opa     # the same, up to 100,000 assets
cd control_removal
python search.py                        # 2,764,800 combinations x 21 versions
python attempts.py                      # nine attempts, one control removed at a time
python baselines.py                     # simpler designs B1 to B5
python mechanisms.py path/to/opa        # Table 7, inherited risk and content origin separately
python approver_cases.py path/to/opa    # approval evidence in every design
python check_fix_first.py               # what escalations wait for
python timing.py path/to/opa            # run on an idle computer
python compare_with_opa.py path/to/opa  # every combination; about an hour

# regenerate events, the first 40 policy tests, and policy data
python make_fixtures.py

# literature search (needs internet access to api.openalex.org)
cd literature_search
python run_search.py                    # counts change as OpenAlex grows
python dedup_and_match.py
python finalize.py                      # needs the screening decision files
```

`literature_search/` records the search of 29 November 2026 and the 54 references cited at that time.

## Results

- All 31 facet instances in ten scenario events and six valid probes are valid, and the malformed facet and the seven invalid probes are rejected.
- Q1 to Q4 return their expected rows, and Q3 gives the expected answer for each of the 13 probes. On 816 applied changes it agrees with the policy and with S1 and S5 every time.
- The nine recorded decisions are repeated from the events and the recorded state.
- 95/95 policy tests pass, and the earlier policy passes its 40 tests.
- Of the five simpler designs, B5 (conventional change management plus inherited risk and content origin) makes the same first decision as the complete policy in all nine change attempts and violates none of the six general properties that apply. That comparison leaves out destructive actions. See `results/reference/baselines.md`.
- With the same conventional controls, inherited risk alone leaves 16,800 wrong permits under the general properties, content origin alone 1,680, neither 19,680, and both none. See `results/reference/mechanisms.md`.
- In the bounded search, the corrected policy violates none of the twelve safety properties, every removal violates at least one, and the earlier policy violates five. See `results/reference/`.
- In the replay of 50 changes to each of two public dbt projects, inherited risk escalates 12 and 14 changes that declared risk alone permits, under simulated risk tiers.
- With random lineage entries missing, the complete policy permits no change that escalates with full lineage, while B5 permits some. With links that are missing without notice, both permit some changes that otherwise require approval. The tiers are simulated, so this does not show that those changes were unsafe. See `results/reference/robustness.md`.

## Names in the search results

`corrected` is the policy in `policy/`. Names such as `lineage` or `budget` are that policy with one control removed. `gateway_drops_inherited_labels` leaves the policy unchanged and alters its input. `undo_role_check` removes the role check. The other `undo_*` versions remove it and also take back one of the corrections listed above, as in the earlier policy; `undo_all` takes back all of them. `earlier_policy` is the earlier policy.

## Limits

The scenario, assets, agents, and inputs are constructed. In the replay on public dbt projects, only the changes and the dependencies are real. The counts are combinations in the search, not real-world rates. The search tests the policy and not a running gateway, broker, or approval service.

## Licence

- Code (`*.py`, `*.rego`, `*.sql`, and the JSON schemas and data): MIT licence, see `LICENSE`.
- Documentation and figures (`*.md`, `figures/*.pdf`, `figures/*.png`): Creative Commons Attribution 4.0, see `LICENSE-DOCS.md`.

## How to cite

To cite this software archive, use the DOI of its Zenodo record (linked from the
repository's release page), or see `CITATION.cff`.
