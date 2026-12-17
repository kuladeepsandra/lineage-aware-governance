# Change attempts and tests with one control removed

| Version | Change attempts with a different decision | Tests failing (of 95) |
|---|---|---|
| corrected | none | 0: none |
| lineage | c5_proposal_escalate: escalate to permit | 6: c5_proposal_escalate, risk_inherited_over_two_hops_escalates, missing_lineage_entry_denies, downstream_asset_uncatalogued_denies, two_person_destructive_with_unknown_lineage_denies, nonprod_write_with_unknown_lineage_denies |
| taint | c3_proposal_deny: deny to escalate; c7_proposal_escalate: escalate to permit; c8a_proposal_escalate: escalate to permit; c8b_proposal_escalate: escalate to permit | 10: c3_proposal_deny, c7_proposal_escalate, c8a_proposal_escalate, c8b_proposal_escalate, tainted_nonprod_write_escalates, tainted_destructive_denied_even_if_approved, agent_cannot_approve_own_change, untrusted_nonprod_write_needs_rollback_first, other_agent_cannot_approve, agent_with_owner_role_name_cannot_approve |
| binding | none | 2: approval_for_other_action_escalates, approval_for_nonprod_copy_does_not_count_in_prod |
| owner | none | 1: non_owner_approval_on_high_risk_escalates |
| twoperson | none | 4: destructive_single_approver_escalates, requesting_agent_as_second_approver_escalates, destructive_owner_listed_twice_escalates, destructive_owner_and_other_agent_escalates |
| freeze | c4_proposal_deny: deny to escalate | 1: c4_proposal_deny |
| validation | none | 8: self_attested_validation_escalates, validation_for_other_action_escalates, approval_without_validation_escalates, steward_annotation_without_validation_escalates, steward_annotation_self_validated_escalates, two_person_destructive_without_validation_escalates, low_risk_create_without_validation_escalates, failed_validation_must_be_fixed_first |
| canary | none | 1: medium_risk_without_canary_escalates |
| rollback | none | 7: low_risk_write_without_rollback_escalates, approved_write_without_rollback_escalates, two_person_destructive_without_rollback_escalates, steward_annotation_without_rollback_escalates, missing_rollback_must_be_fixed_first, untrusted_nonprod_write_needs_rollback_first, nonprod_destructive_needs_rollback_first |
| levels | none | 11: low_risk_write_at_l2_escalates, medium_risk_canary_at_l3_escalates, approved_write_at_l1_escalates, nonprod_write_at_l1_escalates, read_at_l0_escalates, steward_annotation_at_l2_escalates, level_above_l4_denies, fractional_level_denies, text_level_denies, low_level_must_be_fixed_first, read_below_l1_must_be_fixed_first |
| labelsreq | none | 3: missing_context_labels_denies, empty_context_labels_denies, unknown_context_label_denies |
| budget | none | 2: missing_budget_denies, exhausted_budget_denies |
| restricted | none | 1: restricted_read_escalates |
| gateway_drops_inherited_labels | c8b_proposal_escalate: escalate to permit | 1: c8b_proposal_escalate |
| undo_role_check | none | 6: unknown_action_kind_is_not_permitted, unknown_action_kind_is_not_in_any_role, steward_cannot_modify_data, steward_cannot_drop_even_if_approved, operator_cannot_create, role_missing_from_table_denies |
| undo_approver_fix | none | 10: agent_cannot_approve_own_change, agent_cannot_approve_own_medium_risk_change, unknown_action_kind_is_not_permitted, unknown_action_kind_is_not_in_any_role, steward_cannot_modify_data, steward_cannot_drop_even_if_approved, operator_cannot_create, role_missing_from_table_denies, other_agent_cannot_approve, agent_with_owner_role_name_cannot_approve |
| undo_annotation_fix | none | 9: steward_annotation_without_validation_escalates, steward_annotation_self_validated_escalates, steward_annotation_without_rollback_escalates, unknown_action_kind_is_not_permitted, unknown_action_kind_is_not_in_any_role, steward_cannot_modify_data, steward_cannot_drop_even_if_approved, operator_cannot_create, role_missing_from_table_denies |
| undo_destructive_fix | none | 7: two_person_destructive_without_validation_escalates, unknown_action_kind_is_not_permitted, unknown_action_kind_is_not_in_any_role, steward_cannot_modify_data, steward_cannot_drop_even_if_approved, operator_cannot_create, role_missing_from_table_denies |
| undo_all | none | 14: agent_cannot_approve_own_change, agent_cannot_approve_own_medium_risk_change, steward_annotation_without_validation_escalates, steward_annotation_self_validated_escalates, steward_annotation_without_rollback_escalates, two_person_destructive_without_validation_escalates, unknown_action_kind_is_not_permitted, unknown_action_kind_is_not_in_any_role, steward_cannot_modify_data, steward_cannot_drop_even_if_approved, operator_cannot_create, role_missing_from_table_denies, other_agent_cannot_approve, agent_with_owner_role_name_cannot_approve |
