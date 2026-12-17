"""Do the simpler designs treat approval evidence exactly as the complete policy does?

The bounded search names only real people and the requesting agent as approvers. This check adds missing, empty, repeated, and
non-human references, on inputs where only the approval can decide. Each design is run in Python and in OPA.
Usage: python approver_cases.py path/to/opa       (writes approver_cases.md to results/new)
"""
import copy, json, os, subprocess, sys, tempfile

import baselines, port
from results_dir import stop_if, write

OWNER, AGENT = "approver:mkt-data-owner-01", "repair-agent-02"
SECOND = "approver:platform-lead-02"
REFS = {"missing": None, "empty": [], "requesting agent": [AGENT], "another agent": ["operator-agent-05"],
        "a name without the prefix": ["mkt-data-owner-01"], "owner": [OWNER], "owner twice": [OWNER, OWNER],
        "owner and another agent": [OWNER, "operator-agent-05"], "second person only": [SECOND], "owner and second person": [OWNER, SECOND]}
DESIGNS = ["B2", "B3", "B4", "B5", "Complete"]
base = {n: i for n, _, i, _ in port.tests()}


def change(name, asset, kind="modify", untrusted=False):
    i = copy.deepcopy(base["c7_after_human_permit"])
    i["asset"]["name"], i["action"]["kind"] = asset, kind
    if not untrusted:
        i["contextSources"] = [s for s in i["contextSources"] if s["label"] != "retrieved_data"]
    i["validation"]["canary"] = "not_run"
    return name, i


DATA = copy.deepcopy(port.DATA)                 # one asset of each kind, all with the same owner
DATA["assets"]["mkt.report"] = dict(DATA["assets"]["mkt.stg_campaign_orders"], risk_tier="high")
DATA["lineage"]["mkt.report"] = []
INPUTS = [change("change to a medium-risk asset", "mkt.customer_contacts"), change("change to a high-risk asset", "mkt.report"),
          change("restricted read", "mkt.customer_contacts", "read"),
          change("change from an untrusted context (Case 7)", "mkt.stg_campaign_orders", untrusted=True)]


def opa_all(opa, design, inputs):
    here = os.path.dirname(os.path.abspath(__file__))
    pol = os.path.join(here, "..", "policy", "agentgate.rego") if design == "Complete" else os.path.join(here, "baseline_policies", design, "agentgate.rego")
    with tempfile.TemporaryDirectory() as tmp:
        with open(os.path.join(tmp, "data.json"), "w") as f:
            json.dump({"cases": inputs, **DATA}, f)
        with open(os.path.join(tmp, "q.rego"), "w") as f:
            f.write("package q\nimport rego.v1\nr := [d | some i in data.cases; d := data.agentgate.decision with input as i]\n")
        r = subprocess.run([opa, "eval", "-f", "raw", "-d", pol, "-d", os.path.join(tmp, "data.json"), "-d", os.path.join(tmp, "q.rego"), "data.q.r"],
                           capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


if __name__ == "__main__":
    cases = []
    for what, i in INPUTS:
        for how, refs in REFS.items():
            x = copy.deepcopy(i)
            x["approval"].pop("approverRefs", None)
            if refs is not None:
                x["approval"]["approverRefs"] = refs
            cases.append((what, how, x))
    got, problems = {}, []
    for k in DESIGNS:
        got[k] = [(port.decide(x, DATA)[0] if k == "Complete" else baselines.decide(k, x, DATA)) for _, _, x in cases]
        if len(sys.argv) > 1 and opa_all(os.path.abspath(sys.argv[1]), k, [x for _, _, x in cases]) != got[k]:
            problems.append(f"{k}: Python and OPA differ")
    out = ["# Approval evidence in the simpler designs and the complete policy", "", "| Input | Approvers named | " + " | ".join(DESIGNS) + " |", "|---|---|" + "---|" * len(DESIGNS)]
    for n, (what, how, _) in enumerate(cases):
        out.append(f"| {what} | {how} | " + " | ".join(got[k][n] for k in DESIGNS) + " |")
        if got["B5"][n] != got["Complete"][n]:
            problems.append(f"B5 and the complete policy differ: {what}, {how}")
    write("approver_cases.md", "\n".join(out)); print("\n".join(out))
    stop_if(problems)
