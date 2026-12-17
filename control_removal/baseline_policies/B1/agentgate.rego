# Baseline B1: role permissions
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

default decision := "deny"
decision := "permit" if in_role
