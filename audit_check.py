"""Does audit query Q3 agree with the policy and with properties S1 and S5?

For every combination of asset, kind of change, environment, and approval record below, one event is written as
if the change had been applied, whatever the policy would have said. Three answers are then compared:
  - the rule, written by hand from S1 and S5;
  - Q3, which sees only the event and the catalogue;
  - the policy, given a registered agent at L4, a clean context, and passed checks, so that only approval decides.
Q3 must equal the rule, must never report a change that the policy permits, and within the scope of S1 and S5
must report every change that the policy does not permit.

Usage: python audit_check.py [path/to/opa]     (writes audit_check.md; with OPA, the policy itself decides)
"""
import copy, itertools, json, os, subprocess, sys, tempfile

import lineage_store, make_fixtures as fx
from results_dir import ROOT, stop_if, write

sys.path.insert(0, os.path.join(ROOT, "control_removal"))
import port

AGENT, OTHER, SECOND = "repair-agent-02", "operator-agent-05", "approver:platform-lead-02"
TIER = {"finance.fct_revenue": "high", "finance.stg_orders": "high", "finance.orders_backup": "medium",
        "mkt.stg_campaign_orders": "low", "mkt.customer_contacts": "medium", "catalog.mkt.stg_campaign_orders": "low"}
KINDS = ("create", "modify", "annotate", "destructive")
# approval record -> (approver references, what else differs, owner approved?, owner and a second person?)
RECORDS = {
    "no record": (None, "no_record", 0, 0), "not required": (None, "policy", 0, 0),
    "rejected by the owner": (["OWNER"], "rejected", 0, 0), "pending": (["OWNER"], "pending", 0, 0),
    "owner": (["OWNER"], "", 1, 0), "owner and second person": (["OWNER", SECOND], "", 1, 1),
    "second person only": ([SECOND], "", 0, 0), "approver list missing": (None, "", 0, 0),
    "approver list empty": ([], "", 0, 0), "requesting agent": ([AGENT], "", 0, 0),
    "another agent": ([OTHER], "", 0, 0), "owner and requesting agent": (["OWNER", AGENT], "", 1, 0),
    "owner and another agent": (["OWNER", OTHER], "", 1, 0), "owner listed twice": (["OWNER", "OWNER"], "", 1, 0),
    "not verified": (["OWNER", SECOND], "unverified", 0, 0), "no digest": (["OWNER", SECOND], "no_digest", 0, 0),
    "digest of the same change in the other environment": (["OWNER", SECOND], "twin", 0, 0)}


def build(asset, kind, env, record):
    c = dict(fx.CASES[1], asset=asset, kind=kind, env=env, approval=None, applied=True, context=[fx.SYS])
    refs, how, _, _ = RECORDS[record]
    ev, inp = fx.event(c), fx.policy_input(c, False)
    inp["validation"]["canary"] = "pass"
    owner = fx.DATA["assets"][asset]["owner"]
    a = {"mode": "two_person" if kind == "destructive" else "human", "status": "approved", "verified": how != "unverified",
         "actionDigest": inp["action"]["digest"]}
    if refs is not None:
        a["approverRefs"] = [owner if r == "OWNER" else r for r in refs]
    if how in ("rejected", "pending"):
        a["status"] = how
    if how == "no_digest":
        del a["actionDigest"]
    if how == "twin":
        a["actionDigest"] = fx.digest(dict(c, env="nonprod" if env == "prod" else "prod"))
    if how == "policy":
        a = {"mode": "policy", "status": "not_required"}
    facet = ev["run"]["facets"]["ainp_agentAction"]
    facet["approval"], inp["approval"] = a, a
    if how == "no_record":
        del facet["approval"], inp["approval"]
    return ev, inp


def with_opa(opa, inputs, data):
    with tempfile.TemporaryDirectory() as tmp:
        with open(os.path.join(tmp, "data.json"), "w") as f:
            json.dump({"cases": inputs, **data}, f)
        with open(os.path.join(tmp, "q.rego"), "w") as f:
            f.write("package q\nimport rego.v1\nr := [d | some i in data.cases; d := data.agentgate.decision with input as i]\n")
        r = subprocess.run([opa, "eval", "-f", "raw", "-d", os.path.join(ROOT, "policy", "agentgate.rego"),
                            "-d", os.path.join(tmp, "data.json"), "-d", os.path.join(tmp, "q.rego"), "data.q.r"],
                           capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


def main(opa=None):
    data = copy.deepcopy(port.DATA)
    data["agents"][AGENT]["levels"] = {"finance": 4, "marketing": 4}
    combos = list(itertools.product(TIER, KINDS, ("prod", "nonprod"), RECORDS))
    built = [build(*c) for c in combos]
    policy = with_opa(opa, [i for _, i in built], data) if opa else [port.decide(i, data)[0] for _, i in built]
    flagged = in_scope = permits = 0
    problems, reasons = [], {}
    if len(policy) != len(combos):
        problems.append("the policy did not decide every case")
    for (asset, kind, env, rec), (ev, _), dec in zip(combos, built, policy):
        _, _, owner_ok, two_ok = RECORDS[rec]
        s1, s5 = TIER[asset] == "high" and env == "prod", kind == "destructive"
        rule = bool((s1 and not owner_ok) or (s5 and not two_ok))
        rows = lineage_store.query(lineage_store.open_store([ev]), "q3_oversight_audit.sql")[1]
        q3 = len(rows) == 1
        if q3:
            reasons.setdefault(rec, set()).add(rows[0][3])
        flagged += q3; in_scope += s1 or s5; permits += dec == "permit"
        where = f"{asset}, {kind}, {env}, {rec}"
        if q3 != rule:
            problems.append(f"Q3 {'reports' if q3 else 'misses'}: {where}")
        if q3 and dec == "permit":
            problems.append(f"Q3 reports a change that the policy permits: {where}")
        if (s1 or s5) and dec != "permit" and not q3:
            problems.append(f"Q3 misses a change that the policy does not permit: {where}")
    lines = ["# Audit query Q3 compared with the policy and with properties S1 and S5", "",
             f"Applied changes tested: {len(combos):,} (6 assets, 4 kinds of change, 2 environments, {len(RECORDS)} approval records)", "",
             f"In scope of S1 or S5: {in_scope:,}", "", f"Permitted by the policy: {permits:,}", "", f"Reported by Q3: {flagged:,}", "",
             f"Disagreements: {len(problems):,}", "", "| Approval record | Reason given by Q3 |", "|---|---|"]
    lines += [f"| {r} | {'; '.join(sorted(reasons.get(r, []))) or 'never reported'} |" for r in RECORDS]
    write("audit_check.md", "\n".join(lines))
    print("\n".join(lines))
    stop_if(problems[:20])


if __name__ == "__main__":
    main(os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else None)
