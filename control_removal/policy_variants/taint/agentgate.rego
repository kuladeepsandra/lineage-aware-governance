# Control-gated autonomy policy (as presented in the article). Fails closed: a
# missing or unknown fact never permits an action. Input field names match
# the ainp_agentAction and ainp_agentChange facets.
package agentgate

import rego.v1

# Facts from the registry and catalogue, never from the agent
asset  := data.assets[input.asset.name]
domain := asset.domain
tier   := effective_tier[input.asset.name]
role   := data.agents[input.agent.id].role
level  := data.agents[input.agent.id].levels[domain]

# Effective tier: the highest declared tier among the asset and everything downstream of it.
# Undefined (so every change is denied) if the asset has no lineage entry or any
# reachable asset has no known declared tier.
rank := {"low": 0, "medium": 1, "high": 2}

effective_tier[name] := t if {
  some name, _ in data.assets
  data.lineage[name]
  reached := graph.reachable(data.lineage, {name})
  every a in reached { rank[data.assets[a].risk_tier] >= 0 }
  every a in reached { every b in data.lineage[a] { data.lineage[b] } }
  top := max({rank[data.assets[a].risk_tier] | some a in reached})
  some t, r in rank
  r == top
}

known_labels := {"user", "system", "platform_metadata", "retrieved_data"}

known_freeze if is_boolean(data.freeze[domain])
known_tier if tier in {"low", "medium", "high"}
known_classification if asset.classification in {"public", "internal", "restricted"}

registered_agent if data.agents[input.agent.id]
known_asset if data.assets[input.asset.name]
# The kinds of action a role may request. The gateway offers tools by the same table.
role_permits if input.action.kind in data.role_actions[role]

known_env if input.action.environment in {"prod", "nonprod"}
has_level if level in {0, 1, 2, 3, 4}
budget_defined if is_number(data.budgets[input.agent.id].remaining)

prod if input.action.environment == "prod"
nonprod if input.action.environment == "nonprod"
write if input.action.kind in {"create", "modify", "annotate"}
restricted if asset.classification == "restricted"

# Context labels must be present; their absence denies (see invariants)
context_labelled if {
  is_array(input.contextSources)
  count(input.contextSources) > 0
  every s in input.contextSources { s.label in known_labels }
}

tainted if {
  some s in input.contextSources
  s.label == "retrieved_data"
  false
}

# Pre-deployment validation: counts only if an independent validator attested this action
validated if {
  input.validation.contracts == "pass"
  input.validation.attestedBy in data.validators
  input.validation.attestedBy != input.agent.id
  input.validation.actionDigest == input.action.digest
}

has_rollback if {
  is_string(input.rollback.planId)
  input.rollback.planId != ""
}

# Approvals count only if verified and issued for exactly this action
approved if {
  input.approval.status == "approved"
  input.approval.verified == true
  input.approval.actionDigest == input.action.digest
  count(humans) >= 1
}

owner_approved if {
  approved
  asset.owner in input.approval.approverRefs
}

# Human approvers, never the requesting agent; an approval needs at least one
humans := {a |
  some a in input.approval.approverRefs
  startswith(a, "approver:")
  a != input.agent.id
}

two_person if {
  owner_approved
  count(humans) >= 2
}

# What each level adds (automatic permits)
default allow := false

allow if { input.action.kind == "read"; level >= 1; not restricted }
allow if { write; nonprod; level >= 2; validated; not tainted }
allow if { write; prod; tier == "low"; level >= 3; validated; has_rollback; not tainted }
allow if {
  write; prod; tier == "medium"; level >= 4
  validated; has_rollback; not tainted
  input.validation.canary == "pass"
}
allow if {
  input.action.kind == "annotate"; role == "steward"; level >= 3; tier != "high"
  validated; has_rollback; not tainted
}

# What a human approval can permit (outcome of escalation)
allow if { input.action.kind == "read"; level >= 1; restricted; owner_approved }
allow if { write; level >= 2; approved; validated; has_rollback; tier in {"low", "medium"} }
allow if { write; level >= 2; owner_approved; validated; has_rollback; tier == "high" }
allow if { input.action.kind == "destructive"; level >= 2; two_person; validated; has_rollback }

# Invariants: no level and no approval overrides these
deny contains "unregistered agent" if not registered_agent
deny contains "uncatalogued asset" if not known_asset
deny contains "action kind not permitted for this role" if { registered_agent; not role_permits }
deny contains "unknown environment" if not known_env
deny contains "context labels missing or unknown" if not context_labelled
deny contains "rejected by approver" if input.approval.status == "rejected"
deny contains "no valid autonomy grant for this domain" if {
  registered_agent; known_asset; not has_level
}
deny contains "velocity budget not defined" if {
  input.action.kind != "read"; not budget_defined
}
deny contains "velocity budget exhausted" if {
  input.action.kind != "read"
  data.budgets[input.agent.id].remaining <= 0
}
deny contains "freeze status unknown" if {
  input.action.kind != "read"; known_asset
  not known_freeze
}
deny contains "effective risk tier unknown" if {
  input.action.kind != "read"; known_asset
  not known_tier
}
deny contains "classification unknown" if {
  known_asset
  not known_classification
}
deny contains "change freeze in effect" if {
  input.action.kind != "read"
  data.freeze[domain] == true
}
deny contains "destructive action influenced by data content" if {
  input.action.kind == "destructive"
  tainted
}

default permit := false
default escalate := false

permit if { allow; count(deny) == 0 }
escalate if { not permit; count(deny) == 0 }

decision := "permit" if {
  permit
} else := "escalate" if {
  escalate
} else := "deny"

# Escalations that approval alone cannot resolve: what must be put right first.
# If this set is empty and the action escalates, the right approval permits it.
fix_first contains "level too low: a person must do this" if { input.action.kind == "read"; not level >= 1 }
fix_first contains "level too low: a person must do this" if { input.action.kind != "read"; not level >= 2 }
fix_first contains "independent validation missing or failed" if { input.action.kind != "read"; not validated }
fix_first contains "rollback plan missing" if { input.action.kind != "read"; needs_rollback; not has_rollback }

needs_rollback if prod
needs_rollback if input.action.kind == "destructive"
needs_rollback if tainted
