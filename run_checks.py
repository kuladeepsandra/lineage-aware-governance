"""Execute the checkable artefacts and write run_checks.md.

1. Validate every ainp_* facet in events/ and probes/ against its JSON Schema
   (Draft 2020-12), with the OpenLineage 2-0-2 base definitions from a local stub.
2. Check that every input field the Rego policy reads exists in a facet schema.
3. Recompute every action digest from its event, and check that changing any field changes it.
4. Load the events into SQLite and run queries Q1 to Q4, asserting the expected results.
5. Add each of 13 probes on its own and check both the schema and the reason given by Q3.

The Rego policy itself is executed with OPA:  opa test policy -v
Usage:  python run_checks.py
"""
import copy
import glob
import json
import os
import re
import sqlite3
import sys

from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource

import action_digest
import lineage_store
import results_dir

HERE = os.path.dirname(os.path.abspath(__file__))
out = []


def log(s=""):
    print(s)
    out.append(s)


def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


schemas = {os.path.basename(p): load(p) for p in glob.glob(os.path.join(HERE, "schemas", "*.json"))}
registry = Registry().with_resources(
    [(s["$id"], Resource.from_contents(s)) for s in schemas.values()])

FACETS = {  # facet key -> (schema $id, $defs name)
    "ainp_agentAction": ("AinpAgentActionRunFacet.json", "AinpAgentActionRunFacet"),
    "ainp_agentChange": ("AinpAgentChangeDatasetFacet.json", "AinpAgentChangeDatasetFacet"),
    "ainp_agentProvenance": ("AinpAgentProvenanceJobFacet.json", "AinpAgentProvenanceJobFacet"),
}
validators = {}
for key, (fname, defname) in FACETS.items():
    sid = schemas[fname]["$id"]
    validators[key] = Draft202012Validator({"$ref": f"{sid}#/$defs/{defname}"},
                                           registry=registry, format_checker=FormatChecker())


def facets_in(ev):
    yield "run", ev["run"].get("facets", {})
    yield "job", ev["job"].get("facets", {})
    for d in ev.get("inputs", []) + ev.get("outputs", []):
        yield d["name"], d.get("facets", {})


failures = 0
log("# Artefact execution results\n")
log("## 1. Schema validation\n")
files = sorted(glob.glob(os.path.join(HERE, "events", "*.json"))) + \
    sorted(glob.glob(os.path.join(HERE, "probes", "valid", "*.json")))
checked = 0
for p in files:
    ev = load(p)
    for where, facets in facets_in(ev):
        for key, val in facets.items():
            if key not in validators:
                continue
            errs = list(validators[key].iter_errors(val))
            checked += 1
            expected_url = schemas[FACETS[key][0]]["$id"] + "#/$defs/" + FACETS[key][1]
            if val.get("_schemaURL") != expected_url:  # string match against the local schema $id
                errs.append(f"_schemaURL {val.get('_schemaURL')} != {expected_url}")
            status = "valid" if not errs else "INVALID: " + "; ".join(str(getattr(e, 'message', e)) for e in errs)
            failures += bool(errs)
            log(f"- `{os.path.basename(p)}` {where} `{key}`: {status}")
log(f"\n{checked} facet instances checked in {len(files)} files.\n")

# Negative control: a broken facet must be rejected.
bad = load(os.path.join(HERE, "events", "c1.json"))["run"]["facets"]["ainp_agentAction"]
bad = dict(bad, contextSources=[{"label": "agent"}])
n_bad = len(list(validators["ainp_agentAction"].iter_errors(bad)))
log(f"Negative control: a facet with an undefined context label and no source "
    f"produced {n_bad} validation errors (expected > 0).\n")
failures += n_bad == 0

log("## 2. Policy input names versus facet schemas\n")
rego = open(os.path.join(HERE, "policy", "agentgate.rego"), encoding="utf-8").read()
paths = sorted(set(re.findall(r"input\.([A-Za-z_.]+)", rego)))


def props(schema, root):
    """Collect property paths of a $defs facet schema, following allOf."""
    found = set()

    def walk(node, prefix):
        if not isinstance(node, dict):
            return
        for sub in node.get("allOf", []):
            walk(sub, prefix)
        for k, v in node.get("properties", {}).items():
            found.add(prefix + k)
            walk(v, prefix + k + ".")
            if isinstance(v, dict) and "items" in v:
                walk(v["items"], prefix + k + ".")
    walk(schema["$defs"][root], "")
    return found


known = props(schemas["AinpAgentActionRunFacet.json"], "AinpAgentActionRunFacet") | \
    props(schemas["AinpAgentChangeDatasetFacet.json"], "AinpAgentChangeDatasetFacet")
EVENT_FIELDS = {"asset.name"}  # the output dataset name: an OpenLineage event field, not a facet field
for path in paths:
    ok = path in known or path in EVENT_FIELDS
    failures += not ok
    where = "facet schema" if path in known else "OpenLineage event (output dataset name)"
    log(f"- `input.{path}`: {'found in ' + where if ok else 'NOT FOUND'}")
log()

log("## 3. Action digests\n")
for p in sorted(glob.glob(os.path.join(HERE, "events", "*.json"))):
    ev = load(p)
    if "ainp_agentAction" not in ev["run"]["facets"]:
        continue
    facet, change = ev["run"]["facets"]["ainp_agentAction"], ev["outputs"][0]["facets"]["ainp_agentChange"]
    want = action_digest.digest(action_digest.from_event(ev))
    held = {facet["action"]["digest"], change["validation"]["actionDigest"], facet["approval"].get("actionDigest", want)}
    failures += held != {want}
    log(f"- `{os.path.basename(p)}`: digest recomputed from the event "
        + ("matches the action, the validation, and any approval" if held == {want} else "DOES NOT MATCH"))
base = action_digest.from_event(load(os.path.join(HERE, "events", "c1.json")))


def put(path, value):
    """A copy of the Case 1 action with one field changed."""
    t = copy.deepcopy(base)
    o = t
    for k in path[:-1]:
        o = o[k]
    o[path[-1]] = value
    return t


col = ["change", "columns", 0]
ALTERED = {
    "agent": put(["agent"], "operator-agent-05"), "namespace": put(["target", "namespace"], "sandbox"),
    "asset": put(["target", "name"], "finance.stg_orders"), "target version": put(["target", "version"], "v117"),
    "kind": put(["kind"], "create"), "environment": put(["environment"], "nonprod"),
    "operation": put(["change", "operation"], "OVERWRITE"), "column": put([*col, "name"], "net_rev"),
    "prior expression": put([*col, "prior"], "gross_amount"), "new expression": put([*col, "new"], "NULL"),
    "extra column": put(["change", "columns"], base["change"]["columns"] + [{"name": "x", "prior": None, "new": "1"}])}
digests = {action_digest.digest(s) for s in [base, *ALTERED.values()]}
failures += len(digests) != len(ALTERED) + 1
log(f"\nChanging one field at a time ({', '.join(ALTERED)}) gave {len(digests) - 1} different new digests "
    f"for {len(ALTERED)} changes.\n")

log("## 4. Forensic queries on SQLite " + sqlite3.sqlite_version + "\n")
EVENTS = [load(p) for p in sorted(glob.glob(os.path.join(HERE, "events", "*.json")))]
store = lineage_store.open_store(EVENTS)


def show(name, expect):
    global failures
    cols, rows = lineage_store.query(store, name)
    ok = expect(rows)
    failures += not ok
    log(f"**{name}**: {len(rows)} row(s); expectation {'met' if ok else 'NOT MET'}")
    log("")
    if rows:
        log("| " + " | ".join(cols) + " |")
        log("|" + "---|" * len(cols))
        for r in rows:
            log("| " + " | ".join(str(v) for v in r) + " |")
        log("")


show("q1_attribution.sql", lambda r: len(r) == 1 and r[0][1] == "repair-agent-02"
     and "finance-data-owner-01" in r[0][4])
show("q2_blast_radius.sql", lambda r: [x[0] for x in r] == [
    "catalog.mkt.stg_campaign_orders", "finance.fct_revenue", "finance.stg_orders",
    "mkt.stg_campaign_orders"])
show("q3_oversight_audit.sql", lambda r: len(r) == 0)
show("q4_injection_forensics.sql", lambda r: len(r) == 4 and
     len({x[0] for x in r}) == 4 and
     {x[4] for x in r} == {"deny", "permit"} and sum(x[5] for x in r) == 2)

log("## 5. Probes for Q3\n")
log("Each probe is an applied change, added on its own to the scenario events. The schema must reject those in "
    "`probes/invalid/` and accept those in `probes/valid/`.\n")
PROBES = {  # file: the reason that Q3 must give (None: Q3 must stay silent)
    "valid/policy_only": "no verified human approval", "valid/other_action": "approval issued for a different action",
    "valid/person_is_not_owner": "owner did not approve", "valid/destructive_one_person": "second person missing",
    "valid/clean_nonprod": None, "valid/clean_destructive": None,
    "invalid/no_approval_record": "no approval record", "invalid/no_digest": "approval has no action digest",
    "invalid/no_approvers": "no person among the approvers", "invalid/empty_approvers": "no person among the approvers",
    "invalid/agent_approves_itself": "no person among the approvers",
    "invalid/other_agent_approves": "no person among the approvers",
    "invalid/destructive_owner_twice": "second person missing"}
found = {os.path.relpath(p, os.path.join(HERE, "probes")).replace(os.sep, "/")[:-5]
         for p in glob.glob(os.path.join(HERE, "probes", "*", "*.json"))}
failures += set(PROBES) != found
log("| Probe | Schema errors | Reason given by Q3 | As expected |")
log("|---|---|---|---|")
for rel, reason in PROBES.items():
    ev = load(os.path.join(HERE, "probes", *(rel + ".json").split("/")))
    n = sum(len(list(validators[k].iter_errors(v))) for _, fs in facets_in(ev) for k, v in fs.items() if k in validators)
    _, rows = lineage_store.query(lineage_store.open_store(EVENTS + [ev]), "q3_oversight_audit.sql")
    ok = [r[3] for r in rows] == ([reason] if reason else []) and (n > 0) == rel.startswith("invalid")
    failures += not ok
    log(f"| {rel} | {n} | {'; '.join(r[3] for r in rows) or 'not reported'} | {'yes' if ok else 'NO'} |")
log()

log(f"## Summary\n\n{'All checks passed.' if failures == 0 else str(failures) + ' check(s) FAILED.'}")
results_dir.write("run_checks.md", "\n".join(out))
sys.exit(1 if failures else 0)
