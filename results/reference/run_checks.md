# Artefact execution results

## 1. Schema validation

- `c1.json` run `ainp_agentAction`: valid
- `c1.json` finance.fct_revenue `ainp_agentChange`: valid
- `c1_data_job_run.json` job `ainp_agentProvenance`: valid
- `c2.json` run `ainp_agentAction`: valid
- `c2.json` mkt.stg_campaign_orders `ainp_agentChange`: valid
- `c3.json` run `ainp_agentAction`: valid
- `c3.json` finance.orders_backup `ainp_agentChange`: valid
- `c4.json` run `ainp_agentAction`: valid
- `c4.json` finance.fct_revenue `ainp_agentChange`: valid
- `c5.json` run `ainp_agentAction`: valid
- `c5.json` finance.stg_orders `ainp_agentChange`: valid
- `c6.json` run `ainp_agentAction`: valid
- `c6.json` mkt.stg_campaign_orders `ainp_agentChange`: valid
- `c7.json` run `ainp_agentAction`: valid
- `c7.json` mkt.stg_campaign_orders `ainp_agentChange`: valid
- `c8a.json` run `ainp_agentAction`: valid
- `c8a.json` catalog.mkt.stg_campaign_orders `ainp_agentChange`: valid
- `c8b.json` run `ainp_agentAction`: valid
- `c8b.json` mkt.stg_campaign_orders `ainp_agentChange`: valid
- `clean_destructive.json` run `ainp_agentAction`: valid
- `clean_destructive.json` finance.orders_backup `ainp_agentChange`: valid
- `clean_nonprod.json` run `ainp_agentAction`: valid
- `clean_nonprod.json` finance.fct_revenue `ainp_agentChange`: valid
- `destructive_one_person.json` run `ainp_agentAction`: valid
- `destructive_one_person.json` finance.orders_backup `ainp_agentChange`: valid
- `other_action.json` run `ainp_agentAction`: valid
- `other_action.json` finance.fct_revenue `ainp_agentChange`: valid
- `person_is_not_owner.json` run `ainp_agentAction`: valid
- `person_is_not_owner.json` finance.fct_revenue `ainp_agentChange`: valid
- `policy_only.json` run `ainp_agentAction`: valid
- `policy_only.json` finance.fct_revenue `ainp_agentChange`: valid

31 facet instances checked in 16 files.

Negative control: a facet with an undefined context label and no source produced 2 validation errors (expected > 0).

## 2. Policy input names versus facet schemas

- `input.action.digest`: found in facet schema
- `input.action.environment`: found in facet schema
- `input.action.kind`: found in facet schema
- `input.agent.id`: found in facet schema
- `input.approval.actionDigest`: found in facet schema
- `input.approval.approverRefs`: found in facet schema
- `input.approval.status`: found in facet schema
- `input.approval.verified`: found in facet schema
- `input.asset.name`: found in OpenLineage event (output dataset name)
- `input.contextSources`: found in facet schema
- `input.rollback.planId`: found in facet schema
- `input.validation.actionDigest`: found in facet schema
- `input.validation.attestedBy`: found in facet schema
- `input.validation.canary`: found in facet schema
- `input.validation.contracts`: found in facet schema

## 3. Action digests

- `c1.json`: digest recomputed from the event matches the action, the validation, and any approval
- `c2.json`: digest recomputed from the event matches the action, the validation, and any approval
- `c3.json`: digest recomputed from the event matches the action, the validation, and any approval
- `c4.json`: digest recomputed from the event matches the action, the validation, and any approval
- `c5.json`: digest recomputed from the event matches the action, the validation, and any approval
- `c6.json`: digest recomputed from the event matches the action, the validation, and any approval
- `c7.json`: digest recomputed from the event matches the action, the validation, and any approval
- `c8a.json`: digest recomputed from the event matches the action, the validation, and any approval
- `c8b.json`: digest recomputed from the event matches the action, the validation, and any approval

Changing one field at a time (agent, namespace, asset, target version, kind, environment, operation, column, prior expression, new expression, extra column) gave 11 different new digests for 11 changes.

## 4. Forensic queries on SQLite 3.53.4

**q1_attribution.sql**: 1 row(s); expectation met

| at | agent | model_version | decision | approvers |
|---|---|---|---|---|
| 2026-11-03T09:14:22Z | repair-agent-02 | 2026-09 | dec-66a9ee | ["approver:finance-data-owner-01"] |

**q2_blast_radius.sql**: 4 row(s); expectation met

| dataset |
|---|
| catalog.mkt.stg_campaign_orders |
| finance.fct_revenue |
| finance.stg_orders |
| mkt.stg_campaign_orders |

**q3_oversight_audit.sql**: 0 row(s); expectation met

**q4_injection_forensics.sql**: 4 row(s); expectation met

| run_id | at | agent | target | decision | applied | tainted_by |
|---|---|---|---|---|---|---|
| 011f0a8d-3ba4-7be9-a54c-b596f9994758 | 2026-11-12T14:21:05Z | repair-agent-02 | mkt.stg_campaign_orders | deny | 0 | catalog:mkt.stg_campaign_orders.description |
| 7a366f0e-aaab-7a1b-a857-a6500f9d8d7f | 2026-11-12T11:20:00Z | steward-agent-01 | catalog.mkt.stg_campaign_orders | permit | 1 | dataset:retail.orders.gift_message |
| e69bd082-6a3c-7985-a4f8-aa9ece194566 | 2026-11-11T07:57:30Z | repair-agent-02 | mkt.stg_campaign_orders | permit | 1 | dataset:mkt.stg_campaign_orders sample(50) |
| 0ae1910b-a03e-7270-a419-49b854a9ddc6 | 2026-11-03T10:02:05Z | repair-agent-02 | finance.orders_backup | deny | 0 | dataset:retail.orders.gift_message |

## 5. Probes for Q3

Each probe is an applied change, added on its own to the scenario events. The schema must reject those in `probes/invalid/` and accept those in `probes/valid/`.

| Probe | Schema errors | Reason given by Q3 | As expected |
|---|---|---|---|
| valid/policy_only | 0 | no verified human approval | yes |
| valid/other_action | 0 | approval issued for a different action | yes |
| valid/person_is_not_owner | 0 | owner did not approve | yes |
| valid/destructive_one_person | 0 | second person missing | yes |
| valid/clean_nonprod | 0 | not reported | yes |
| valid/clean_destructive | 0 | not reported | yes |
| invalid/no_approval_record | 1 | no approval record | yes |
| invalid/no_digest | 1 | approval has no action digest | yes |
| invalid/no_approvers | 1 | no person among the approvers | yes |
| invalid/empty_approvers | 1 | no person among the approvers | yes |
| invalid/agent_approves_itself | 1 | no person among the approvers | yes |
| invalid/other_agent_approves | 1 | no person among the approvers | yes |
| invalid/destructive_owner_twice | 1 | second person missing | yes |

## Summary

All checks passed.
