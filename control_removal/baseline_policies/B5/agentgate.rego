# Baseline B5: B4, and a person must approve a change whose context holds untrusted content
package agentgate

import rego.v1

asset := data.assets[input.asset.name]
agent := data.agents[input.agent.id]
kind  := input.action.kind

in_role if {
  agent.levels[asset.domain] >= 0
  kind in data.role_actions[agent.role] # the same role table as the complete policy
  kind != "destructive"                  # no simpler design has a rule for destructive actions
}

# The same approval check as the complete policy
by_person if {
  input.approval.status == "approved"
  input.approval.verified == true
  input.approval.actionDigest == input.action.digest
  some r in input.approval.approverRefs
  startswith(r, "approver:")
  r != input.agent.id
}
by_owner if { by_person; asset.owner in input.approval.approverRefs }
rejected if input.approval.status == "rejected"

rank := {"low": 0, "medium": 1, "high": 2}
tier := t if {
  data.lineage[input.asset.name]
  reach := graph.reachable(data.lineage, {input.asset.name})
  every a in reach { data.assets[a].risk_tier in {"low", "medium", "high"} }
  top := max({rank[data.assets[a].risk_tier] | some a in reach})
  some t, r in rank
  r == top
}

checks_pass if kind == "read"
checks_pass if { kind != "read"; validated; rollback_ok; origin_ok }

validated if {
  input.validation.contracts == "pass"
  input.validation.attestedBy in data.validators
  input.validation.attestedBy != input.agent.id
  input.validation.actionDigest == input.action.digest
}
rollback_ok if input.action.environment != "prod"
rollback_ok if input.rollback.planId != ""

untrusted if { some s in input.contextSources; s.label == "retrieved_data" }
origin_ok if not untrusted
origin_ok if by_person

risk_ok if { kind == "read"; asset.classification != "restricted" }
risk_ok if { kind == "read"; by_owner }
risk_ok if { kind != "read"; input.action.environment != "prod" }
risk_ok if { kind != "read"; tier == "low" }
risk_ok if { kind != "read"; tier == "medium"; by_person }
risk_ok if { kind != "read"; tier == "high"; by_owner }

stop if not in_role
stop if rejected
stop if { kind != "read"; data.freeze[asset.domain] == true }

decision := "deny" if {
  stop
} else := "permit" if {
  checks_pass
  risk_ok
} else := "escalate"
