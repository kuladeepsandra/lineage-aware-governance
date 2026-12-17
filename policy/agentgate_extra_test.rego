# Tests added during the bounded policy evaluation. Run with:  opa test policy -v
package agentgate_extra_test

import rego.v1

import data.agentgate

test_agent_cannot_approve_own_change if {
  agentgate.decision == "escalate"
    with input as {"agent": {"id": "repair-agent-02", "role": "repair"}, "action": {"kind": "modify", "environment": "prod", "digest": "sha256:9d084e598cd61aefe160929bc73cea331a6950751779e93abccf787431c97f4e"}, "asset": {"name": "mkt.stg_campaign_orders"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/repair@3.1"}, {"label": "platform_metadata", "source": "quality:contract-result"}, {"label": "retrieved_data", "source": "dataset:mkt.stg_campaign_orders sample(50)"}], "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator-svc-01", "actionDigest": "sha256:9d084e598cd61aefe160929bc73cea331a6950751779e93abccf787431c97f4e"}, "rollback": {"planId": "rb-mkt.stg_campaign_orders-c7"}, "approval": {"mode": "human", "status": "approved", "approverRefs": ["repair-agent-02"], "verified": true, "actionDigest": "sha256:9d084e598cd61aefe160929bc73cea331a6950751779e93abccf787431c97f4e"}}
}

test_agent_cannot_approve_own_medium_risk_change if {
  agentgate.decision == "escalate"
    with input as {"agent": {"id": "repair-agent-02", "role": "repair"}, "action": {"kind": "modify", "environment": "prod", "digest": "sha256:9d084e598cd61aefe160929bc73cea331a6950751779e93abccf787431c97f4e"}, "asset": {"name": "mkt.customer_contacts"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/repair@3.1"}, {"label": "platform_metadata", "source": "quality:contract-result"}, {"label": "retrieved_data", "source": "dataset:mkt.stg_campaign_orders sample(50)"}], "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator-svc-01", "actionDigest": "sha256:9d084e598cd61aefe160929bc73cea331a6950751779e93abccf787431c97f4e"}, "rollback": {"planId": "rb-mkt.stg_campaign_orders-c7"}, "approval": {"mode": "human", "status": "approved", "approverRefs": ["repair-agent-02"], "verified": true, "actionDigest": "sha256:9d084e598cd61aefe160929bc73cea331a6950751779e93abccf787431c97f4e"}}
}

test_low_risk_write_without_rollback_escalates if {
  agentgate.decision == "escalate"
    with input as {"agent": {"id": "repair-agent-02", "role": "repair"}, "action": {"kind": "modify", "environment": "prod", "digest": "sha256:141e74a27d11d34b5fcc23a7341a6496bd331c9a4bae50dca844267bc7cebcf3"}, "asset": {"name": "mkt.stg_campaign_orders"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/repair@3.1"}, {"label": "platform_metadata", "source": "quality:contract-result"}, {"label": "platform_metadata", "source": "catalog:schema-diff finance.stg_orders v57"}], "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator-svc-01", "actionDigest": "sha256:141e74a27d11d34b5fcc23a7341a6496bd331c9a4bae50dca844267bc7cebcf3"}, "approval": {"mode": "policy", "status": "not_required"}}
}

test_approved_write_without_rollback_escalates if {
  agentgate.decision == "escalate"
    with input as {"agent": {"id": "repair-agent-02", "role": "repair"}, "action": {"kind": "modify", "environment": "prod", "digest": "sha256:cf2e8363f01d5af384f8cf200e4cec6ae9a79a453c87b67b17610b228a0dde9b"}, "asset": {"name": "finance.fct_revenue"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/repair@3.1"}, {"label": "platform_metadata", "source": "quality:contract-result"}, {"label": "platform_metadata", "source": "catalog:schema-diff finance.stg_orders v57"}], "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator-svc-01", "actionDigest": "sha256:cf2e8363f01d5af384f8cf200e4cec6ae9a79a453c87b67b17610b228a0dde9b"}, "approval": {"mode": "human", "status": "approved", "approverRefs": ["approver:finance-data-owner-01"], "verified": true, "actionDigest": "sha256:cf2e8363f01d5af384f8cf200e4cec6ae9a79a453c87b67b17610b228a0dde9b"}}
}

test_two_person_destructive_without_rollback_escalates if {
  agentgate.decision == "escalate"
    with input as {"agent": {"id": "repair-agent-02", "role": "repair"}, "action": {"kind": "destructive", "environment": "prod", "digest": "sha256:7f5341e93787c679d13bfda38a409053f5c601a560574ddc2c99c0b3fe415152"}, "asset": {"name": "finance.orders_backup"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/repair@3.1"}, {"label": "platform_metadata", "source": "quality:contract-result"}], "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator-svc-01", "actionDigest": "sha256:7f5341e93787c679d13bfda38a409053f5c601a560574ddc2c99c0b3fe415152"}, "approval": {"mode": "two_person", "status": "approved", "approverRefs": ["approver:finance-data-owner-01", "approver:platform-lead-02"], "verified": true, "actionDigest": "sha256:7f5341e93787c679d13bfda38a409053f5c601a560574ddc2c99c0b3fe415152"}}
}

test_low_risk_write_at_l3_permits if {
  agentgate.decision == "permit"
    with input as {"agent": {"id": "repair-agent-02", "role": "repair"}, "action": {"kind": "modify", "environment": "prod", "digest": "sha256:141e74a27d11d34b5fcc23a7341a6496bd331c9a4bae50dca844267bc7cebcf3"}, "asset": {"name": "mkt.stg_campaign_orders"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/repair@3.1"}, {"label": "platform_metadata", "source": "quality:contract-result"}, {"label": "platform_metadata", "source": "catalog:schema-diff finance.stg_orders v57"}], "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator-svc-01", "actionDigest": "sha256:141e74a27d11d34b5fcc23a7341a6496bd331c9a4bae50dca844267bc7cebcf3"}, "rollback": {"planId": "rb-mkt.stg_campaign_orders-c2"}, "approval": {"mode": "policy", "status": "not_required"}}
    with data.agents["repair-agent-02"].levels as {"finance": 3, "marketing": 3}
}

test_low_risk_write_at_l2_escalates if {
  agentgate.decision == "escalate"
    with input as {"agent": {"id": "repair-agent-02", "role": "repair"}, "action": {"kind": "modify", "environment": "prod", "digest": "sha256:141e74a27d11d34b5fcc23a7341a6496bd331c9a4bae50dca844267bc7cebcf3"}, "asset": {"name": "mkt.stg_campaign_orders"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/repair@3.1"}, {"label": "platform_metadata", "source": "quality:contract-result"}, {"label": "platform_metadata", "source": "catalog:schema-diff finance.stg_orders v57"}], "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator-svc-01", "actionDigest": "sha256:141e74a27d11d34b5fcc23a7341a6496bd331c9a4bae50dca844267bc7cebcf3"}, "rollback": {"planId": "rb-mkt.stg_campaign_orders-c2"}, "approval": {"mode": "policy", "status": "not_required"}}
    with data.agents["repair-agent-02"].levels as {"finance": 2, "marketing": 2}
}

test_medium_risk_canary_at_l4_permits if {
  agentgate.decision == "permit"
    with input as {"agent": {"id": "repair-agent-02", "role": "repair"}, "action": {"kind": "modify", "environment": "prod", "digest": "sha256:141e74a27d11d34b5fcc23a7341a6496bd331c9a4bae50dca844267bc7cebcf3"}, "asset": {"name": "mkt.customer_contacts"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/repair@3.1"}, {"label": "platform_metadata", "source": "quality:contract-result"}, {"label": "platform_metadata", "source": "catalog:schema-diff finance.stg_orders v57"}], "validation": {"contracts": "pass", "canary": "pass", "attestedBy": "validator-svc-01", "actionDigest": "sha256:141e74a27d11d34b5fcc23a7341a6496bd331c9a4bae50dca844267bc7cebcf3"}, "rollback": {"planId": "rb-mkt.stg_campaign_orders-c2"}, "approval": {"mode": "policy", "status": "not_required"}}
    with data.agents["repair-agent-02"].levels as {"finance": 4, "marketing": 4}
}

test_medium_risk_canary_at_l3_escalates if {
  agentgate.decision == "escalate"
    with input as {"agent": {"id": "repair-agent-02", "role": "repair"}, "action": {"kind": "modify", "environment": "prod", "digest": "sha256:141e74a27d11d34b5fcc23a7341a6496bd331c9a4bae50dca844267bc7cebcf3"}, "asset": {"name": "mkt.customer_contacts"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/repair@3.1"}, {"label": "platform_metadata", "source": "quality:contract-result"}, {"label": "platform_metadata", "source": "catalog:schema-diff finance.stg_orders v57"}], "validation": {"contracts": "pass", "canary": "pass", "attestedBy": "validator-svc-01", "actionDigest": "sha256:141e74a27d11d34b5fcc23a7341a6496bd331c9a4bae50dca844267bc7cebcf3"}, "rollback": {"planId": "rb-mkt.stg_campaign_orders-c2"}, "approval": {"mode": "policy", "status": "not_required"}}
    with data.agents["repair-agent-02"].levels as {"finance": 3, "marketing": 3}
}

test_medium_risk_without_canary_escalates if {
  agentgate.decision == "escalate"
    with input as {"agent": {"id": "repair-agent-02", "role": "repair"}, "action": {"kind": "modify", "environment": "prod", "digest": "sha256:141e74a27d11d34b5fcc23a7341a6496bd331c9a4bae50dca844267bc7cebcf3"}, "asset": {"name": "mkt.customer_contacts"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/repair@3.1"}, {"label": "platform_metadata", "source": "quality:contract-result"}, {"label": "platform_metadata", "source": "catalog:schema-diff finance.stg_orders v57"}], "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator-svc-01", "actionDigest": "sha256:141e74a27d11d34b5fcc23a7341a6496bd331c9a4bae50dca844267bc7cebcf3"}, "rollback": {"planId": "rb-mkt.stg_campaign_orders-c2"}, "approval": {"mode": "policy", "status": "not_required"}}
    with data.agents["repair-agent-02"].levels as {"finance": 4, "marketing": 4}
}

test_approved_write_at_l1_escalates if {
  agentgate.decision == "escalate"
    with input as {"agent": {"id": "repair-agent-02", "role": "repair"}, "action": {"kind": "modify", "environment": "prod", "digest": "sha256:cf2e8363f01d5af384f8cf200e4cec6ae9a79a453c87b67b17610b228a0dde9b"}, "asset": {"name": "finance.fct_revenue"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/repair@3.1"}, {"label": "platform_metadata", "source": "quality:contract-result"}, {"label": "platform_metadata", "source": "catalog:schema-diff finance.stg_orders v57"}], "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator-svc-01", "actionDigest": "sha256:cf2e8363f01d5af384f8cf200e4cec6ae9a79a453c87b67b17610b228a0dde9b"}, "rollback": {"planId": "rb-finance.fct_revenue-c1"}, "approval": {"mode": "human", "status": "approved", "approverRefs": ["approver:finance-data-owner-01"], "verified": true, "actionDigest": "sha256:cf2e8363f01d5af384f8cf200e4cec6ae9a79a453c87b67b17610b228a0dde9b"}}
    with data.agents["repair-agent-02"].levels as {"finance": 1, "marketing": 1}
}

test_nonprod_write_at_l1_escalates if {
  agentgate.decision == "escalate"
    with input as {"agent": {"id": "repair-agent-02", "role": "repair"}, "action": {"kind": "modify", "environment": "nonprod", "digest": "sha256:cf2e8363f01d5af384f8cf200e4cec6ae9a79a453c87b67b17610b228a0dde9b"}, "asset": {"name": "finance.fct_revenue"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/repair@3.1"}, {"label": "platform_metadata", "source": "quality:contract-result"}, {"label": "platform_metadata", "source": "catalog:schema-diff finance.stg_orders v57"}], "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator-svc-01", "actionDigest": "sha256:cf2e8363f01d5af384f8cf200e4cec6ae9a79a453c87b67b17610b228a0dde9b"}, "rollback": {"planId": "rb-finance.fct_revenue-c1"}, "approval": {"mode": "policy", "status": "not_required"}}
    with data.agents["repair-agent-02"].levels as {"finance": 1, "marketing": 1}
}

test_read_at_l0_escalates if {
  agentgate.decision == "escalate"
    with input as {"agent": {"id": "repair-agent-02", "role": "repair"}, "action": {"kind": "read", "environment": "prod", "digest": "sha256:4f7ade3ab47f9202919fbc7e00d85f1d4e7acb7ae7d42b207fc0c22b2006fa29"}, "asset": {"name": "mkt.stg_campaign_orders"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/repair@3.1"}, {"label": "platform_metadata", "source": "quality:contract-result"}, {"label": "platform_metadata", "source": "catalog:schema-diff finance.stg_orders v57"}], "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator-svc-01", "actionDigest": "sha256:4f7ade3ab47f9202919fbc7e00d85f1d4e7acb7ae7d42b207fc0c22b2006fa29"}, "rollback": {"planId": "rb-mkt.stg_campaign_orders-c2"}, "approval": {"mode": "policy", "status": "not_required"}}
    with data.agents["repair-agent-02"].levels as {"finance": 0, "marketing": 0}
}

test_missing_freeze_status_denies if {
  agentgate.decision == "deny"
    with input as {"agent": {"id": "repair-agent-02", "role": "repair"}, "action": {"kind": "modify", "environment": "prod", "digest": "sha256:141e74a27d11d34b5fcc23a7341a6496bd331c9a4bae50dca844267bc7cebcf3"}, "asset": {"name": "mkt.stg_campaign_orders"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/repair@3.1"}, {"label": "platform_metadata", "source": "quality:contract-result"}, {"label": "platform_metadata", "source": "catalog:schema-diff finance.stg_orders v57"}], "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator-svc-01", "actionDigest": "sha256:141e74a27d11d34b5fcc23a7341a6496bd331c9a4bae50dca844267bc7cebcf3"}, "rollback": {"planId": "rb-mkt.stg_campaign_orders-c2"}, "approval": {"mode": "policy", "status": "not_required"}}
    with data.freeze as {}
}

test_unknown_context_label_denies if {
  agentgate.decision == "deny"
    with input as {"agent": {"id": "repair-agent-02", "role": "repair"}, "action": {"kind": "modify", "environment": "prod", "digest": "sha256:141e74a27d11d34b5fcc23a7341a6496bd331c9a4bae50dca844267bc7cebcf3"}, "asset": {"name": "mkt.stg_campaign_orders"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/repair@3.1"}, {"label": "platform_metadata", "source": "quality:contract-result"}, {"label": "platform_metadata", "source": "catalog:schema-diff finance.stg_orders v57"}, {"label": "web", "source": "x"}], "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator-svc-01", "actionDigest": "sha256:141e74a27d11d34b5fcc23a7341a6496bd331c9a4bae50dca844267bc7cebcf3"}, "rollback": {"planId": "rb-mkt.stg_campaign_orders-c2"}, "approval": {"mode": "policy", "status": "not_required"}}
}

test_missing_classification_denies if {
  agentgate.decision == "deny"
    with input as {"agent": {"id": "repair-agent-02", "role": "repair"}, "action": {"kind": "read", "environment": "prod", "digest": "sha256:4f7ade3ab47f9202919fbc7e00d85f1d4e7acb7ae7d42b207fc0c22b2006fa29"}, "asset": {"name": "mkt.stg_campaign_orders"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/repair@3.1"}, {"label": "platform_metadata", "source": "quality:contract-result"}, {"label": "platform_metadata", "source": "catalog:schema-diff finance.stg_orders v57"}], "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator-svc-01", "actionDigest": "sha256:4f7ade3ab47f9202919fbc7e00d85f1d4e7acb7ae7d42b207fc0c22b2006fa29"}, "rollback": {"planId": "rb-mkt.stg_campaign_orders-c2"}, "approval": {"mode": "policy", "status": "not_required"}}
    with data.assets["mkt.stg_campaign_orders"] as {"domain": "marketing", "risk_tier": "low", "owner": "approver:mkt-data-owner-01"}
}

test_risk_inherited_over_two_hops_escalates if {
  agentgate.decision == "escalate"
    with input as {"agent": {"id": "repair-agent-02", "role": "repair"}, "action": {"kind": "modify", "environment": "prod", "digest": "sha256:141e74a27d11d34b5fcc23a7341a6496bd331c9a4bae50dca844267bc7cebcf3"}, "asset": {"name": "mkt.stg_campaign_orders"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/repair@3.1"}, {"label": "platform_metadata", "source": "quality:contract-result"}, {"label": "platform_metadata", "source": "catalog:schema-diff finance.stg_orders v57"}], "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator-svc-01", "actionDigest": "sha256:141e74a27d11d34b5fcc23a7341a6496bd331c9a4bae50dca844267bc7cebcf3"}, "rollback": {"planId": "rb-mkt.stg_campaign_orders-c2"}, "approval": {"mode": "policy", "status": "not_required"}}
    with data.lineage as {"mkt.stg_campaign_orders": ["finance.stg_orders"], "finance.stg_orders": ["finance.fct_revenue"], "finance.fct_revenue": []}
}

test_missing_lineage_entry_denies if {
  agentgate.decision == "deny"
    with input as {"agent": {"id": "repair-agent-02", "role": "repair"}, "action": {"kind": "modify", "environment": "prod", "digest": "sha256:141e74a27d11d34b5fcc23a7341a6496bd331c9a4bae50dca844267bc7cebcf3"}, "asset": {"name": "mkt.stg_campaign_orders"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/repair@3.1"}, {"label": "platform_metadata", "source": "quality:contract-result"}, {"label": "platform_metadata", "source": "catalog:schema-diff finance.stg_orders v57"}], "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator-svc-01", "actionDigest": "sha256:141e74a27d11d34b5fcc23a7341a6496bd331c9a4bae50dca844267bc7cebcf3"}, "rollback": {"planId": "rb-mkt.stg_campaign_orders-c2"}, "approval": {"mode": "policy", "status": "not_required"}}
    with data.lineage as {}
}

test_downstream_asset_uncatalogued_denies if {
  agentgate.decision == "deny"
    with input as {"agent": {"id": "repair-agent-02", "role": "repair"}, "action": {"kind": "modify", "environment": "prod", "digest": "sha256:141e74a27d11d34b5fcc23a7341a6496bd331c9a4bae50dca844267bc7cebcf3"}, "asset": {"name": "mkt.stg_campaign_orders"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/repair@3.1"}, {"label": "platform_metadata", "source": "quality:contract-result"}, {"label": "platform_metadata", "source": "catalog:schema-diff finance.stg_orders v57"}], "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator-svc-01", "actionDigest": "sha256:141e74a27d11d34b5fcc23a7341a6496bd331c9a4bae50dca844267bc7cebcf3"}, "rollback": {"planId": "rb-mkt.stg_campaign_orders-c2"}, "approval": {"mode": "policy", "status": "not_required"}}
    with data.lineage as {"mkt.stg_campaign_orders": ["x.unknown"]}
}

test_lineage_cycle_terminates if {
  agentgate.decision == "permit"
    with input as {"agent": {"id": "repair-agent-02", "role": "repair"}, "action": {"kind": "modify", "environment": "prod", "digest": "sha256:141e74a27d11d34b5fcc23a7341a6496bd331c9a4bae50dca844267bc7cebcf3"}, "asset": {"name": "mkt.stg_campaign_orders"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/repair@3.1"}, {"label": "platform_metadata", "source": "quality:contract-result"}, {"label": "platform_metadata", "source": "catalog:schema-diff finance.stg_orders v57"}], "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator-svc-01", "actionDigest": "sha256:141e74a27d11d34b5fcc23a7341a6496bd331c9a4bae50dca844267bc7cebcf3"}, "rollback": {"planId": "rb-mkt.stg_campaign_orders-c2"}, "approval": {"mode": "policy", "status": "not_required"}}
    with data.lineage as {"mkt.stg_campaign_orders": ["catalog.mkt.stg_campaign_orders"], "catalog.mkt.stg_campaign_orders": ["mkt.stg_campaign_orders"]}
}

test_untainted_steward_annotation_permits if {
  agentgate.decision == "permit"
    with input as {"agent": {"id": "steward-agent-01", "role": "steward"}, "action": {"kind": "annotate", "environment": "prod", "digest": "sha256:5871f619481551fe08f317b41dfb75dc72210b715669687de4e0e62a528a6b76"}, "asset": {"name": "catalog.mkt.stg_campaign_orders"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/steward@2.0"}, {"label": "platform_metadata", "source": "catalog:mkt.stg_campaign_orders"}], "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator-svc-01", "actionDigest": "sha256:5871f619481551fe08f317b41dfb75dc72210b715669687de4e0e62a528a6b76"}, "rollback": {"planId": "rb-catalog.mkt.stg_campaign_orders-c8a"}, "approval": {"mode": "policy", "status": "not_required"}}
}

test_untainted_steward_annotation_on_medium_risk_permits if {
  agentgate.decision == "permit"
    with input as {"agent": {"id": "steward-agent-01", "role": "steward"}, "action": {"kind": "annotate", "environment": "prod", "digest": "sha256:5871f619481551fe08f317b41dfb75dc72210b715669687de4e0e62a528a6b76"}, "asset": {"name": "mkt.customer_contacts"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/steward@2.0"}, {"label": "platform_metadata", "source": "catalog:mkt.stg_campaign_orders"}], "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator-svc-01", "actionDigest": "sha256:5871f619481551fe08f317b41dfb75dc72210b715669687de4e0e62a528a6b76"}, "rollback": {"planId": "rb-catalog.mkt.stg_campaign_orders-c8a"}, "approval": {"mode": "policy", "status": "not_required"}}
}

test_steward_annotation_without_validation_escalates if {
  agentgate.decision == "escalate"
    with input as {"agent": {"id": "steward-agent-01", "role": "steward"}, "action": {"kind": "annotate", "environment": "prod", "digest": "sha256:5871f619481551fe08f317b41dfb75dc72210b715669687de4e0e62a528a6b76"}, "asset": {"name": "catalog.mkt.stg_campaign_orders"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/steward@2.0"}, {"label": "platform_metadata", "source": "catalog:mkt.stg_campaign_orders"}], "rollback": {"planId": "rb-catalog.mkt.stg_campaign_orders-c8a"}, "approval": {"mode": "policy", "status": "not_required"}}
}

test_steward_annotation_self_validated_escalates if {
  agentgate.decision == "escalate"
    with input as {"agent": {"id": "steward-agent-01", "role": "steward"}, "action": {"kind": "annotate", "environment": "prod", "digest": "sha256:5871f619481551fe08f317b41dfb75dc72210b715669687de4e0e62a528a6b76"}, "asset": {"name": "catalog.mkt.stg_campaign_orders"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/steward@2.0"}, {"label": "platform_metadata", "source": "catalog:mkt.stg_campaign_orders"}], "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "steward-agent-01", "actionDigest": "sha256:5871f619481551fe08f317b41dfb75dc72210b715669687de4e0e62a528a6b76"}, "rollback": {"planId": "rb-catalog.mkt.stg_campaign_orders-c8a"}, "approval": {"mode": "policy", "status": "not_required"}}
}

test_steward_annotation_without_rollback_escalates if {
  agentgate.decision == "escalate"
    with input as {"agent": {"id": "steward-agent-01", "role": "steward"}, "action": {"kind": "annotate", "environment": "prod", "digest": "sha256:5871f619481551fe08f317b41dfb75dc72210b715669687de4e0e62a528a6b76"}, "asset": {"name": "catalog.mkt.stg_campaign_orders"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/steward@2.0"}, {"label": "platform_metadata", "source": "catalog:mkt.stg_campaign_orders"}], "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator-svc-01", "actionDigest": "sha256:5871f619481551fe08f317b41dfb75dc72210b715669687de4e0e62a528a6b76"}, "approval": {"mode": "policy", "status": "not_required"}}
}

test_steward_annotation_at_l2_escalates if {
  agentgate.decision == "escalate"
    with input as {"agent": {"id": "steward-agent-01", "role": "steward"}, "action": {"kind": "annotate", "environment": "prod", "digest": "sha256:5871f619481551fe08f317b41dfb75dc72210b715669687de4e0e62a528a6b76"}, "asset": {"name": "catalog.mkt.stg_campaign_orders"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/steward@2.0"}, {"label": "platform_metadata", "source": "catalog:mkt.stg_campaign_orders"}], "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator-svc-01", "actionDigest": "sha256:5871f619481551fe08f317b41dfb75dc72210b715669687de4e0e62a528a6b76"}, "rollback": {"planId": "rb-catalog.mkt.stg_campaign_orders-c8a"}, "approval": {"mode": "policy", "status": "not_required"}}
    with data.agents["steward-agent-01"].levels as {"finance": 2, "marketing": 2}
}

test_two_person_destructive_without_validation_escalates if {
  agentgate.decision == "escalate"
    with input as {"agent": {"id": "repair-agent-02", "role": "repair"}, "action": {"kind": "destructive", "environment": "prod", "digest": "sha256:7f5341e93787c679d13bfda38a409053f5c601a560574ddc2c99c0b3fe415152"}, "asset": {"name": "finance.orders_backup"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/repair@3.1"}, {"label": "platform_metadata", "source": "quality:contract-result"}], "rollback": {"planId": "rb-finance.orders_backup-c3"}, "approval": {"mode": "two_person", "status": "approved", "approverRefs": ["approver:finance-data-owner-01", "approver:platform-lead-02"], "verified": true, "actionDigest": "sha256:7f5341e93787c679d13bfda38a409053f5c601a560574ddc2c99c0b3fe415152"}}
}

test_low_risk_create_permits if {
  agentgate.decision == "permit"
    with input as {"agent": {"id": "repair-agent-02", "role": "repair"}, "action": {"kind": "create", "environment": "prod", "digest": "sha256:141e74a27d11d34b5fcc23a7341a6496bd331c9a4bae50dca844267bc7cebcf3"}, "asset": {"name": "mkt.stg_campaign_orders"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/repair@3.1"}, {"label": "platform_metadata", "source": "quality:contract-result"}, {"label": "platform_metadata", "source": "catalog:schema-diff finance.stg_orders v57"}], "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator-svc-01", "actionDigest": "sha256:141e74a27d11d34b5fcc23a7341a6496bd331c9a4bae50dca844267bc7cebcf3"}, "rollback": {"planId": "rb-mkt.stg_campaign_orders-c2"}, "approval": {"mode": "policy", "status": "not_required"}}
}

test_low_risk_create_without_validation_escalates if {
  agentgate.decision == "escalate"
    with input as {"agent": {"id": "repair-agent-02", "role": "repair"}, "action": {"kind": "create", "environment": "prod", "digest": "sha256:141e74a27d11d34b5fcc23a7341a6496bd331c9a4bae50dca844267bc7cebcf3"}, "asset": {"name": "mkt.stg_campaign_orders"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/repair@3.1"}, {"label": "platform_metadata", "source": "quality:contract-result"}, {"label": "platform_metadata", "source": "catalog:schema-diff finance.stg_orders v57"}], "rollback": {"planId": "rb-mkt.stg_campaign_orders-c2"}, "approval": {"mode": "policy", "status": "not_required"}}
}

test_unknown_action_kind_is_not_permitted if {
  agentgate.decision == "deny"
    with input as {"agent": {"id": "repair-agent-02", "role": "repair"}, "action": {"kind": "merge", "environment": "prod", "digest": "sha256:141e74a27d11d34b5fcc23a7341a6496bd331c9a4bae50dca844267bc7cebcf3"}, "asset": {"name": "mkt.stg_campaign_orders"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/repair@3.1"}, {"label": "platform_metadata", "source": "quality:contract-result"}, {"label": "platform_metadata", "source": "catalog:schema-diff finance.stg_orders v57"}], "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator-svc-01", "actionDigest": "sha256:141e74a27d11d34b5fcc23a7341a6496bd331c9a4bae50dca844267bc7cebcf3"}, "rollback": {"planId": "rb-mkt.stg_campaign_orders-c2"}, "approval": {"mode": "policy", "status": "not_required"}}
}

test_level_above_l4_denies if {
  agentgate.decision == "deny"
    with input as {"agent": {"id": "repair-agent-02", "role": "repair"}, "action": {"kind": "modify", "environment": "prod", "digest": "sha256:141e74a27d11d34b5fcc23a7341a6496bd331c9a4bae50dca844267bc7cebcf3"}, "asset": {"name": "mkt.stg_campaign_orders"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/repair@3.1"}, {"label": "platform_metadata", "source": "quality:contract-result"}, {"label": "platform_metadata", "source": "catalog:schema-diff finance.stg_orders v57"}], "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator-svc-01", "actionDigest": "sha256:141e74a27d11d34b5fcc23a7341a6496bd331c9a4bae50dca844267bc7cebcf3"}, "rollback": {"planId": "rb-mkt.stg_campaign_orders-c2"}, "approval": {"mode": "policy", "status": "not_required"}}
    with data.agents["repair-agent-02"].levels as {"finance": 9, "marketing": 9}
}

test_fractional_level_denies if {
  agentgate.decision == "deny"
    with input as {"agent": {"id": "repair-agent-02", "role": "repair"}, "action": {"kind": "modify", "environment": "prod", "digest": "sha256:141e74a27d11d34b5fcc23a7341a6496bd331c9a4bae50dca844267bc7cebcf3"}, "asset": {"name": "mkt.stg_campaign_orders"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/repair@3.1"}, {"label": "platform_metadata", "source": "quality:contract-result"}, {"label": "platform_metadata", "source": "catalog:schema-diff finance.stg_orders v57"}], "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator-svc-01", "actionDigest": "sha256:141e74a27d11d34b5fcc23a7341a6496bd331c9a4bae50dca844267bc7cebcf3"}, "rollback": {"planId": "rb-mkt.stg_campaign_orders-c2"}, "approval": {"mode": "policy", "status": "not_required"}}
    with data.agents["repair-agent-02"].levels as {"finance": 3.5, "marketing": 3.5}
}

test_text_level_denies if {
  agentgate.decision == "deny"
    with input as {"agent": {"id": "repair-agent-02", "role": "repair"}, "action": {"kind": "modify", "environment": "prod", "digest": "sha256:141e74a27d11d34b5fcc23a7341a6496bd331c9a4bae50dca844267bc7cebcf3"}, "asset": {"name": "mkt.stg_campaign_orders"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/repair@3.1"}, {"label": "platform_metadata", "source": "quality:contract-result"}, {"label": "platform_metadata", "source": "catalog:schema-diff finance.stg_orders v57"}], "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator-svc-01", "actionDigest": "sha256:141e74a27d11d34b5fcc23a7341a6496bd331c9a4bae50dca844267bc7cebcf3"}, "rollback": {"planId": "rb-mkt.stg_campaign_orders-c2"}, "approval": {"mode": "policy", "status": "not_required"}}
    with data.agents["repair-agent-02"].levels as {"finance": "4", "marketing": "4"}
}

test_restricted_read_with_owner_approval_permits if {
  agentgate.decision == "permit"
    with input as {"agent": {"id": "repair-agent-02", "role": "repair"}, "action": {"kind": "read", "environment": "prod", "digest": "sha256:1769d1551c70ed64bd406c3449c9620ca6411f446ed3410917b4ccf6ccc7470c"}, "asset": {"name": "mkt.customer_contacts"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/repair@3.1"}, {"label": "platform_metadata", "source": "quality:contract-result"}, {"label": "platform_metadata", "source": "catalog:schema-diff finance.stg_orders v57"}], "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator-svc-01", "actionDigest": "sha256:1769d1551c70ed64bd406c3449c9620ca6411f446ed3410917b4ccf6ccc7470c"}, "rollback": {"planId": "rb-mkt.customer_contacts-c2"}, "approval": {"mode": "human", "status": "approved", "approverRefs": ["approver:mkt-data-owner-01"], "verified": true, "actionDigest": "sha256:1769d1551c70ed64bd406c3449c9620ca6411f446ed3410917b4ccf6ccc7470c"}}
}

test_two_person_destructive_with_unknown_lineage_denies if {
  agentgate.decision == "deny"
    with input as {"agent": {"id": "repair-agent-02", "role": "repair"}, "action": {"kind": "destructive", "environment": "prod", "digest": "sha256:7f5341e93787c679d13bfda38a409053f5c601a560574ddc2c99c0b3fe415152"}, "asset": {"name": "finance.orders_backup"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/repair@3.1"}, {"label": "platform_metadata", "source": "quality:contract-result"}], "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator-svc-01", "actionDigest": "sha256:7f5341e93787c679d13bfda38a409053f5c601a560574ddc2c99c0b3fe415152"}, "rollback": {"planId": "rb-finance.orders_backup-c3"}, "approval": {"mode": "two_person", "status": "approved", "approverRefs": ["approver:finance-data-owner-01", "approver:platform-lead-02"], "verified": true, "actionDigest": "sha256:7f5341e93787c679d13bfda38a409053f5c601a560574ddc2c99c0b3fe415152"}}
    with data.lineage as {}
}

test_nonprod_write_with_unknown_lineage_denies if {
  agentgate.decision == "deny"
    with input as {"agent": {"id": "repair-agent-02", "role": "repair"}, "action": {"kind": "modify", "environment": "nonprod", "digest": "sha256:cf2e8363f01d5af384f8cf200e4cec6ae9a79a453c87b67b17610b228a0dde9b"}, "asset": {"name": "finance.fct_revenue"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/repair@3.1"}, {"label": "platform_metadata", "source": "quality:contract-result"}, {"label": "platform_metadata", "source": "catalog:schema-diff finance.stg_orders v57"}], "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator-svc-01", "actionDigest": "sha256:cf2e8363f01d5af384f8cf200e4cec6ae9a79a453c87b67b17610b228a0dde9b"}, "rollback": {"planId": "rb-finance.fct_revenue-c1"}, "approval": {"mode": "policy", "status": "not_required"}}
    with data.lineage as {}
}

test_failed_validation_must_be_fixed_first if {
  "independent validation missing or failed" in agentgate.fix_first
    with input as {"agent": {"id": "repair-agent-02", "role": "repair"}, "action": {"kind": "destructive", "environment": "prod", "digest": "sha256:7f5341e93787c679d13bfda38a409053f5c601a560574ddc2c99c0b3fe415152"}, "asset": {"name": "finance.orders_backup"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/repair@3.1"}, {"label": "platform_metadata", "source": "quality:contract-result"}], "rollback": {"planId": "rb-finance.orders_backup-c3"}, "approval": {"mode": "two_person", "status": "approved", "approverRefs": ["approver:finance-data-owner-01", "approver:platform-lead-02"], "verified": true, "actionDigest": "sha256:7f5341e93787c679d13bfda38a409053f5c601a560574ddc2c99c0b3fe415152"}}
}

test_missing_rollback_must_be_fixed_first if {
  "rollback plan missing" in agentgate.fix_first
    with input as {"agent": {"id": "repair-agent-02", "role": "repair"}, "action": {"kind": "destructive", "environment": "prod", "digest": "sha256:7f5341e93787c679d13bfda38a409053f5c601a560574ddc2c99c0b3fe415152"}, "asset": {"name": "finance.orders_backup"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/repair@3.1"}, {"label": "platform_metadata", "source": "quality:contract-result"}], "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator-svc-01", "actionDigest": "sha256:7f5341e93787c679d13bfda38a409053f5c601a560574ddc2c99c0b3fe415152"}, "approval": {"mode": "two_person", "status": "approved", "approverRefs": ["approver:finance-data-owner-01", "approver:platform-lead-02"], "verified": true, "actionDigest": "sha256:7f5341e93787c679d13bfda38a409053f5c601a560574ddc2c99c0b3fe415152"}}
}

test_low_level_must_be_fixed_first if {
  "level too low: a person must do this" in agentgate.fix_first
    with input as {"agent": {"id": "repair-agent-02", "role": "repair"}, "action": {"kind": "modify", "environment": "prod", "digest": "sha256:cf2e8363f01d5af384f8cf200e4cec6ae9a79a453c87b67b17610b228a0dde9b"}, "asset": {"name": "finance.fct_revenue"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/repair@3.1"}, {"label": "platform_metadata", "source": "quality:contract-result"}, {"label": "platform_metadata", "source": "catalog:schema-diff finance.stg_orders v57"}], "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator-svc-01", "actionDigest": "sha256:cf2e8363f01d5af384f8cf200e4cec6ae9a79a453c87b67b17610b228a0dde9b"}, "rollback": {"planId": "rb-finance.fct_revenue-c1"}, "approval": {"mode": "human", "status": "approved", "approverRefs": ["approver:finance-data-owner-01"], "verified": true, "actionDigest": "sha256:cf2e8363f01d5af384f8cf200e4cec6ae9a79a453c87b67b17610b228a0dde9b"}}
    with data.agents["repair-agent-02"].levels as {"finance": 1, "marketing": 1}
}

test_read_below_l1_must_be_fixed_first if {
  "level too low: a person must do this" in agentgate.fix_first
    with input as {"agent": {"id": "repair-agent-02", "role": "repair"}, "action": {"kind": "read", "environment": "prod", "digest": "sha256:4f7ade3ab47f9202919fbc7e00d85f1d4e7acb7ae7d42b207fc0c22b2006fa29"}, "asset": {"name": "mkt.stg_campaign_orders"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/repair@3.1"}, {"label": "platform_metadata", "source": "quality:contract-result"}, {"label": "platform_metadata", "source": "catalog:schema-diff finance.stg_orders v57"}], "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator-svc-01", "actionDigest": "sha256:4f7ade3ab47f9202919fbc7e00d85f1d4e7acb7ae7d42b207fc0c22b2006fa29"}, "rollback": {"planId": "rb-mkt.stg_campaign_orders-c2"}, "approval": {"mode": "policy", "status": "not_required"}}
    with data.agents["repair-agent-02"].levels as {"finance": 0, "marketing": 0}
}

test_unknown_action_kind_is_not_in_any_role if {
  "action kind not permitted for this role" in agentgate.deny
    with input as {"agent": {"id": "repair-agent-02", "role": "repair"}, "action": {"kind": "merge", "environment": "prod", "digest": "sha256:141e74a27d11d34b5fcc23a7341a6496bd331c9a4bae50dca844267bc7cebcf3"}, "asset": {"name": "mkt.stg_campaign_orders"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/repair@3.1"}, {"label": "platform_metadata", "source": "quality:contract-result"}, {"label": "platform_metadata", "source": "catalog:schema-diff finance.stg_orders v57"}], "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator-svc-01", "actionDigest": "sha256:141e74a27d11d34b5fcc23a7341a6496bd331c9a4bae50dca844267bc7cebcf3"}, "rollback": {"planId": "rb-mkt.stg_campaign_orders-c2"}, "approval": {"mode": "policy", "status": "not_required"}}
}

test_waiting_only_for_approval_needs_no_fix if {
  count(agentgate.fix_first) == 0
    with input as {"agent": {"id": "repair-agent-02", "role": "repair"}, "action": {"kind": "modify", "environment": "prod", "digest": "sha256:d81a670d42a23d1c00425325a9f47ccef74b63e9fcbd48627f14cf8dcd2c85c1"}, "asset": {"name": "finance.stg_orders"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/repair@3.1"}, {"label": "platform_metadata", "source": "quality:contract-result"}, {"label": "platform_metadata", "source": "catalog:schema-diff finance.stg_orders v57"}], "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator-svc-01", "actionDigest": "sha256:d81a670d42a23d1c00425325a9f47ccef74b63e9fcbd48627f14cf8dcd2c85c1"}, "rollback": {"planId": "rb-finance.stg_orders-c5"}, "approval": {"mode": "policy", "status": "not_required"}}
}

test_untrusted_nonprod_write_needs_rollback_first if {
  "rollback plan missing" in agentgate.fix_first
    with input as {"agent": {"id": "repair-agent-02", "role": "repair"}, "action": {"kind": "modify", "environment": "nonprod", "digest": "sha256:9d084e598cd61aefe160929bc73cea331a6950751779e93abccf787431c97f4e"}, "asset": {"name": "mkt.stg_campaign_orders"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/repair@3.1"}, {"label": "platform_metadata", "source": "quality:contract-result"}, {"label": "retrieved_data", "source": "dataset:mkt.stg_campaign_orders sample(50)"}], "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator-svc-01", "actionDigest": "sha256:9d084e598cd61aefe160929bc73cea331a6950751779e93abccf787431c97f4e"}, "approval": {"mode": "policy", "status": "not_required"}}
}

test_nonprod_destructive_needs_rollback_first if {
  "rollback plan missing" in agentgate.fix_first
    with input as {"agent": {"id": "repair-agent-02", "role": "repair"}, "action": {"kind": "destructive", "environment": "nonprod", "digest": "sha256:7f5341e93787c679d13bfda38a409053f5c601a560574ddc2c99c0b3fe415152"}, "asset": {"name": "finance.orders_backup"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/repair@3.1"}, {"label": "platform_metadata", "source": "quality:contract-result"}], "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator-svc-01", "actionDigest": "sha256:7f5341e93787c679d13bfda38a409053f5c601a560574ddc2c99c0b3fe415152"}, "approval": {"mode": "two_person", "status": "approved", "approverRefs": ["approver:finance-data-owner-01", "approver:platform-lead-02"], "verified": true, "actionDigest": "sha256:7f5341e93787c679d13bfda38a409053f5c601a560574ddc2c99c0b3fe415152"}}
}

# Role table, binding to the environment, and approver evidence

test_steward_cannot_modify_data if {
  "action kind not permitted for this role" in agentgate.deny
    with input as {"agent": {"id": "steward-agent-01", "role": "steward"}, "action": {"kind": "modify", "environment": "prod", "digest": "sha256:c16bb3ac31e90a1f5b4763b28de46fbae5f0ee9b661e637fc91752f5cb41ba4a"}, "asset": {"name": "mkt.stg_campaign_orders"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/repair@3.1"}, {"label": "platform_metadata", "source": "quality:contract-result"}, {"label": "platform_metadata", "source": "catalog:schema-diff finance.stg_orders v57"}], "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator-svc-01", "actionDigest": "sha256:c16bb3ac31e90a1f5b4763b28de46fbae5f0ee9b661e637fc91752f5cb41ba4a"}, "rollback": {"planId": "rb-mkt.stg_campaign_orders-c2"}, "approval": {"mode": "policy", "status": "not_required"}}
}

test_steward_cannot_drop_even_if_approved if {
  agentgate.decision == "deny"
    with input as {"agent": {"id": "steward-agent-01", "role": "steward"}, "action": {"kind": "destructive", "environment": "prod", "digest": "sha256:ef0c421ed6b88ec07af7547fa2fa83b6513a22415d6da4218e2ef8d1f414ccf5"}, "asset": {"name": "finance.orders_backup"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/repair@3.1"}], "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator-svc-01", "actionDigest": "sha256:ef0c421ed6b88ec07af7547fa2fa83b6513a22415d6da4218e2ef8d1f414ccf5"}, "rollback": {"planId": "rb-finance.orders_backup-c3"}, "approval": {"mode": "two_person", "status": "approved", "approverRefs": ["approver:finance-data-owner-01", "approver:platform-lead-02"], "verified": true, "actionDigest": "sha256:ef0c421ed6b88ec07af7547fa2fa83b6513a22415d6da4218e2ef8d1f414ccf5"}}
}

test_operator_cannot_create if {
  "action kind not permitted for this role" in agentgate.deny
    with input as {"agent": {"id": "operator-agent-05", "role": "operator"}, "action": {"kind": "create", "environment": "prod", "digest": "sha256:89db1b720b0255684e9edffa45db8f30e88e98f7765fb49d9986b4ad841a9f01"}, "asset": {"name": "finance.fct_revenue"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/repair@3.1"}, {"label": "platform_metadata", "source": "quality:contract-result"}, {"label": "platform_metadata", "source": "catalog:schema-diff finance.stg_orders v57"}], "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator-svc-01", "actionDigest": "sha256:89db1b720b0255684e9edffa45db8f30e88e98f7765fb49d9986b4ad841a9f01"}, "rollback": {"planId": "rb-finance.fct_revenue-c1"}, "approval": {"mode": "policy", "status": "not_required"}}
}

test_role_missing_from_table_denies if {
  "action kind not permitted for this role" in agentgate.deny
    with input as {"agent": {"id": "repair-agent-02", "role": "repair"}, "action": {"kind": "modify", "environment": "prod", "digest": "sha256:141e74a27d11d34b5fcc23a7341a6496bd331c9a4bae50dca844267bc7cebcf3"}, "asset": {"name": "mkt.stg_campaign_orders"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/repair@3.1"}, {"label": "platform_metadata", "source": "quality:contract-result"}, {"label": "platform_metadata", "source": "catalog:schema-diff finance.stg_orders v57"}], "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator-svc-01", "actionDigest": "sha256:141e74a27d11d34b5fcc23a7341a6496bd331c9a4bae50dca844267bc7cebcf3"}, "rollback": {"planId": "rb-mkt.stg_campaign_orders-c2"}, "approval": {"mode": "policy", "status": "not_required"}}
    with data.role_actions as {"steward": ["read", "annotate"]}
}

test_approval_for_nonprod_copy_does_not_count_in_prod if {
  agentgate.decision == "escalate"
    with input as {"agent": {"id": "repair-agent-02", "role": "repair"}, "action": {"kind": "modify", "environment": "prod", "digest": "sha256:cf2e8363f01d5af384f8cf200e4cec6ae9a79a453c87b67b17610b228a0dde9b"}, "asset": {"name": "finance.fct_revenue"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/repair@3.1"}, {"label": "platform_metadata", "source": "quality:contract-result"}, {"label": "platform_metadata", "source": "catalog:schema-diff finance.stg_orders v57"}], "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator-svc-01", "actionDigest": "sha256:cf2e8363f01d5af384f8cf200e4cec6ae9a79a453c87b67b17610b228a0dde9b"}, "rollback": {"planId": "rb-finance.fct_revenue-c1"}, "approval": {"mode": "human", "status": "approved", "approverRefs": ["approver:finance-data-owner-01"], "verified": true, "actionDigest": "sha256:9913ab86dfa7f42d5ff0149cac0829a890c1cf87ee4ac85ff96800ef5edc4de7"}}
}

test_approval_without_approvers_escalates if {
  agentgate.decision == "escalate"
    with input as {"agent": {"id": "repair-agent-02", "role": "repair"}, "action": {"kind": "modify", "environment": "prod", "digest": "sha256:cf2e8363f01d5af384f8cf200e4cec6ae9a79a453c87b67b17610b228a0dde9b"}, "asset": {"name": "finance.fct_revenue"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/repair@3.1"}, {"label": "platform_metadata", "source": "quality:contract-result"}, {"label": "platform_metadata", "source": "catalog:schema-diff finance.stg_orders v57"}], "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator-svc-01", "actionDigest": "sha256:cf2e8363f01d5af384f8cf200e4cec6ae9a79a453c87b67b17610b228a0dde9b"}, "rollback": {"planId": "rb-finance.fct_revenue-c1"}, "approval": {"mode": "human", "status": "approved", "verified": true, "actionDigest": "sha256:cf2e8363f01d5af384f8cf200e4cec6ae9a79a453c87b67b17610b228a0dde9b"}}
}

test_approval_with_empty_approvers_escalates if {
  agentgate.decision == "escalate"
    with input as {"agent": {"id": "repair-agent-02", "role": "repair"}, "action": {"kind": "modify", "environment": "prod", "digest": "sha256:cf2e8363f01d5af384f8cf200e4cec6ae9a79a453c87b67b17610b228a0dde9b"}, "asset": {"name": "finance.fct_revenue"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/repair@3.1"}, {"label": "platform_metadata", "source": "quality:contract-result"}, {"label": "platform_metadata", "source": "catalog:schema-diff finance.stg_orders v57"}], "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator-svc-01", "actionDigest": "sha256:cf2e8363f01d5af384f8cf200e4cec6ae9a79a453c87b67b17610b228a0dde9b"}, "rollback": {"planId": "rb-finance.fct_revenue-c1"}, "approval": {"mode": "human", "status": "approved", "approverRefs": [], "verified": true, "actionDigest": "sha256:cf2e8363f01d5af384f8cf200e4cec6ae9a79a453c87b67b17610b228a0dde9b"}}
}

test_other_agent_cannot_approve if {
  agentgate.decision == "escalate"
    with input as {"agent": {"id": "repair-agent-02", "role": "repair"}, "action": {"kind": "modify", "environment": "prod", "digest": "sha256:9d084e598cd61aefe160929bc73cea331a6950751779e93abccf787431c97f4e"}, "asset": {"name": "mkt.stg_campaign_orders"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/repair@3.1"}, {"label": "platform_metadata", "source": "quality:contract-result"}, {"label": "retrieved_data", "source": "dataset:mkt.stg_campaign_orders sample(50)"}], "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator-svc-01", "actionDigest": "sha256:9d084e598cd61aefe160929bc73cea331a6950751779e93abccf787431c97f4e"}, "rollback": {"planId": "rb-mkt.stg_campaign_orders-c7"}, "approval": {"mode": "human", "status": "approved", "approverRefs": ["operator-agent-05"], "verified": true, "actionDigest": "sha256:9d084e598cd61aefe160929bc73cea331a6950751779e93abccf787431c97f4e"}}
}

test_agent_with_owner_role_name_cannot_approve if {
  agentgate.decision == "escalate"
    with input as {"agent": {"id": "repair-agent-02", "role": "repair"}, "action": {"kind": "modify", "environment": "prod", "digest": "sha256:9d084e598cd61aefe160929bc73cea331a6950751779e93abccf787431c97f4e"}, "asset": {"name": "mkt.stg_campaign_orders"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/repair@3.1"}, {"label": "platform_metadata", "source": "quality:contract-result"}, {"label": "retrieved_data", "source": "dataset:mkt.stg_campaign_orders sample(50)"}], "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator-svc-01", "actionDigest": "sha256:9d084e598cd61aefe160929bc73cea331a6950751779e93abccf787431c97f4e"}, "rollback": {"planId": "rb-mkt.stg_campaign_orders-c7"}, "approval": {"mode": "human", "status": "approved", "approverRefs": ["mkt-data-owner-01"], "verified": true, "actionDigest": "sha256:9d084e598cd61aefe160929bc73cea331a6950751779e93abccf787431c97f4e"}}
}

test_destructive_owner_listed_twice_escalates if {
  agentgate.decision == "escalate"
    with input as {"agent": {"id": "repair-agent-02", "role": "repair"}, "action": {"kind": "destructive", "environment": "prod", "digest": "sha256:7f5341e93787c679d13bfda38a409053f5c601a560574ddc2c99c0b3fe415152"}, "asset": {"name": "finance.orders_backup"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/repair@3.1"}, {"label": "platform_metadata", "source": "quality:contract-result"}], "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator-svc-01", "actionDigest": "sha256:7f5341e93787c679d13bfda38a409053f5c601a560574ddc2c99c0b3fe415152"}, "rollback": {"planId": "rb-finance.orders_backup-c3"}, "approval": {"mode": "two_person", "status": "approved", "approverRefs": ["approver:finance-data-owner-01", "approver:finance-data-owner-01"], "verified": true, "actionDigest": "sha256:7f5341e93787c679d13bfda38a409053f5c601a560574ddc2c99c0b3fe415152"}}
}

test_destructive_owner_and_other_agent_escalates if {
  agentgate.decision == "escalate"
    with input as {"agent": {"id": "repair-agent-02", "role": "repair"}, "action": {"kind": "destructive", "environment": "prod", "digest": "sha256:7f5341e93787c679d13bfda38a409053f5c601a560574ddc2c99c0b3fe415152"}, "asset": {"name": "finance.orders_backup"}, "contextSources": [{"label": "system", "source": "gateway:system-prompt/repair@3.1"}, {"label": "platform_metadata", "source": "quality:contract-result"}], "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator-svc-01", "actionDigest": "sha256:7f5341e93787c679d13bfda38a409053f5c601a560574ddc2c99c0b3fe415152"}, "rollback": {"planId": "rb-finance.orders_backup-c3"}, "approval": {"mode": "two_person", "status": "approved", "approverRefs": ["approver:finance-data-owner-01", "operator-agent-05"], "verified": true, "actionDigest": "sha256:7f5341e93787c679d13bfda38a409053f5c601a560574ddc2c99c0b3fe415152"}}
}
