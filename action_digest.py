"""Canonical form of an action, and its digest.

The tool gateway computes the digest; the agent never does. Validation results and approvals are issued for
this digest, so every field that changes what would be executed has to be part of it. `from_event` rebuilds
the same form from a recorded event, so that an auditor can recompute the digest.
In a real gateway, `change` would hold the complete execution plan, for example the full SQL text.
"""
import hashlib, json


def spec(agent, namespace, asset, kind, environment, operation, columns, target_version):
    return {"agent": agent, "target": {"namespace": namespace, "name": asset, "version": target_version},
            "kind": kind, "environment": environment, "change": {"operation": operation, "columns": columns}}


def digest(s):
    text = json.dumps(s, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return "sha256:" + hashlib.sha256(text.encode()).hexdigest()


def from_event(ev):
    facet = ev["run"]["facets"]["ainp_agentAction"]
    out = ev["outputs"][0]
    change = out["facets"]["ainp_agentChange"]
    return spec(facet["agent"]["id"], out["namespace"], out["name"], facet["action"]["kind"],
                facet["action"]["environment"], out["facets"]["lifecycleStateChange"]["lifecycleStateChange"],
                change["columns"], change["rollback"]["priorVersion"])
