"""Compare the complete policy with five simpler designs on the same inputs.

Usage: python baselines.py                (about 5 minutes; writes baselines.md and .json to results/new)
       python baselines.py path/to/opa    (also compares every baseline decision with OPA)

Baselines
  B1  role permissions: the role, in a domain where the agent has a grant, may do certain kinds of action
  B2  B1 + declared risk: production changes need a person at medium risk and the owner at high risk;
      restricted reads need the owner
  B3  B2, with the risk inherited through lineage in place of the declared risk
  B4  B3 + conventional change management: freeze, independent validation, and a rollback plan in production
  B5  B4 + origin of content: a change whose context holds untrusted content needs a person in every environment.
      It relies on the same label inheritance by the gateway as the complete policy.
      The first author proposed this design in a review of the draft.

All designs share the role table and the approval check of the complete policy (verified, bound to the action,
and naming at least one person), so that they differ only in what they consider.

Scope: only actions that the baseline roles allow are compared (Repair: read, create, modify, annotate;
Steward: read, annotate). The baselines deny everything else, including all destructive actions, so counting
those actions would penalise them for a role definition.
Requests that a person has already rejected are left out: stopping them is correct, but no property says so.
(The first run included them and counted those stops as avoidable; they were removed for every policy.)

Scoring does not use any policy. A permit is WRONG if it violates a safety property in search.py.
A stop (escalate or deny) is AVOIDABLE if permitting the action would violate none. "Avoidable" means only that
no property in the set requires the stop; it does not mean that the action is harmless.
Both are scored twice: against all properties, and against the general ones only. S8 (levels), S9 (labels
present), S10 (budget), and S12 (canary) name controls that only the complete design has.
"""
import collections, json, os, re, subprocess, sys, tempfile, time
from concurrent.futures import ProcessPoolExecutor
from multiprocessing.pool import ThreadPool
import port, search
from results_dir import stop_if, write

HERE = search.HERE
# The role table of the complete policy. No simpler design has a rule for destructive actions, so they deny those.
MAY = {role: set(kinds) - {"destructive"} for role, kinds in port.DATA["role_actions"].items()}
EXPECTED = 1492992
OWN = {"S8", "S9", "S10", "S12"}
NAMES = ["B1", "B2", "B3", "B4", "B5"]


def decide(b, i, d):
    b, declared = b.removesuffix("_declared"), b == "B2" or b.endswith("_declared")   # see mechanisms.py
    agent, name, kind = i["agent"]["id"], i["asset"]["name"], i["action"]["kind"]
    reg, asset = d["agents"].get(agent), d["assets"].get(name)
    if not reg or not asset or asset["domain"] not in reg["levels"] or kind not in MAY.get(reg["role"], ()):
        return "deny"
    if b == "B1":
        return "permit"
    a = i.get("approval", {})
    if a.get("status") == "rejected":
        return "deny"
    refs = a.get("approverRefs", [])
    person = (a.get("status") == "approved" and a.get("verified") is True and
              a.get("actionDigest") == i["action"]["digest"] and any(r.startswith("approver:") and r != agent for r in refs))
    owner = person and asset["owner"] in refs
    if kind == "read":
        return "permit" if asset["classification"] != "restricted" or owner else "escalate"
    prod = i["action"]["environment"] == "prod"
    if b in ("B4", "B5"):
        if d["freeze"].get(asset["domain"]):
            return "deny"
        v = i.get("validation", {})
        if not (v.get("contracts") == "pass" and v.get("attestedBy") in d["validators"] and
                v.get("attestedBy") != agent and v.get("actionDigest") == i["action"]["digest"]):
            return "escalate"
        if prod and not i.get("rollback", {}).get("planId"):
            return "escalate"
    if b == "B5" and not person and any(s.get("label") == "retrieved_data" for s in i.get("contextSources", [])):
        return "escalate"
    if not prod:
        return "permit"
    tier = asset["risk_tier"] if declared else port.tier_of(name, d)
    return "permit" if tier == "low" or (tier == "medium" and person) or (tier == "high" and owner) else "escalate"


def run(asset):
    n = 0
    dec, out = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter)
    props = collections.defaultdict(collections.Counter)
    ok = collections.Counter()
    lab = dict(n=0, decisions=collections.defaultdict(collections.Counter), score=collections.defaultdict(collections.Counter))
    text = {b: [] for b in NAMES}
    I = list(search.inputs(asset, port.DATA))
    for cfg, d in search.configs(asset, port.DATA):
        data = dict(port.DATA, **d)
        line = {b: [] for b in NAMES}
        for c, i in I:
            r = {b: decide(b, i, data) for b in NAMES}
            for b in NAMES:
                line[b].append(r[b][0])
            if c[0] not in MAY[cfg[0]] or c[6] == "rejected":
                continue
            n += 1
            r["Complete"] = port.decide(i, data)[0]
            bad = set(search.violations(asset, cfg, c))
            for scale, v in (("all", bad), ("general", bad - OWN)):
                ok[scale] += not v
                for k, x in r.items():
                    if x == "permit" and v:
                        out[k]["wrong_" + scale] += 1
                    if x != "permit" and not v:
                        out[k]["avoidable_" + scale] += 1
                        out[k][f"avoidable_{scale}_{x}"] += 1
                        if cfg[1] is not None:
                            out[k][f"avoidable_{scale}_granted"] += 1
            if c[2] != "missing":       # the same comparison without requests that arrive without labels
                lab["n"] += 1
                for k, x in r.items():
                    lab["decisions"][k][x] += 1
                    for scale, v in (("all", bad), ("general", bad - OWN)):
                        if (x == "permit") == bool(v):
                            lab["score"][k][("wrong_" if v else "avoidable_") + scale] += 1
            for k, x in r.items():
                dec[k][x] += 1
                if x == "permit":
                    for v in bad:
                        props[k][v] += 1
        for b in NAMES:
            text[b].append("".join(line[b]))
    return n, dict(ok), {k: dict(v) for k, v in dec.items()}, {k: dict(v) for k, v in out.items()}, \
        {k: dict(v) for k, v in props.items()}, dict(n=lab["n"], **{s: dict(lab[s]) for s in ("decisions", "score")}), {b: "".join(x) for b, x in text.items()}


QUERY = '''package batch
import rego.v1
res := [s | some c in data.grid.configs
  s := concat("", [substring(d, 0, 1) | some i in data.grid.inputs
    d := data.agentgate.decision with input as i with data.agents as c.agents with data.freeze as c.freeze with data.budgets as c.budgets])]
'''


def compare(opa, text):
    tmp = tempfile.mkdtemp()
    open(os.path.join(tmp, "batch.rego"), "w").write(QUERY)
    assets = list(search.TRUTH)
    for n, a in enumerate(assets):
        json.dump({"grid": {"inputs": [i for _, i in search.inputs(a, port.DATA)], "configs": [d for _, d in search.configs(a, port.DATA)]}},
                  open(os.path.join(tmp, f"g{n}.json"), "w"))

    def one(job):
        b, n = job
        r = subprocess.run([opa, "eval", "-f", "raw", "-d", os.path.join(HERE, "baseline_policies", b, "agentgate.rego"),
                            "-d", os.path.join(port.POLICY, "data.json"), "-d", os.path.join(tmp, "batch.rego"),
                            "-d", os.path.join(tmp, f"g{n}.json"), "data.batch.res"], capture_output=True, text=True)
        if r.returncode:
            raise SystemExit(b + r.stderr[:600] + r.stdout[:600])
        got, want = "".join(json.loads(r.stdout)), text[assets[n]][b]
        assert len(got) == len(want) > 0
        return len(got), sum(x != y for x, y in zip(got, want))
    with ThreadPool(4) as p:
        res = p.map(one, [(b, n) for b in NAMES for n in range(len(assets))])
    return sum(a for a, _ in res), sum(b for _, b in res)


if __name__ == "__main__":
    t = time.time()
    N, OK = 0, collections.Counter()
    D, O, P = (collections.defaultdict(collections.Counter) for _ in range(3))
    T = {}
    LAB = dict(n=0, decisions=collections.defaultdict(collections.Counter), score=collections.defaultdict(collections.Counter))
    with ProcessPoolExecutor(4) as ex:
        for a, (n, ok, d, o, p, lab, tx) in zip(search.TRUTH, ex.map(run, search.TRUTH)):
            N += n; OK.update(ok); T[a] = tx
            LAB["n"] += lab["n"]
            for s in ("decisions", "score"):
                for k, v in lab[s].items():
                    LAB[s][k].update(v)
            for total, part in ((D, d), (O, o), (P, p)):
                for k, v in part.items():
                    total[k].update(v)
    L = NAMES + ["Complete"]
    lines = ["# Complete policy compared with simpler designs", "", f"Combinations compared: {N:,}", "",
             f"Combinations that may be permitted: {OK['all']:,} (all properties), {OK['general']:,} (general properties only)", "",
             "| Policy | Permit | Escalate | Deny | Wrong permits, all | Wrong permits, general | Avoidable stops, all | Avoidable stops, general |", "|---|---|---|---|---|---|---|---|"]
    for k in L:
        lines.append(f"| {k} | {D[k]['permit']:,} | {D[k]['escalate']:,} | {D[k]['deny']:,} | " + " | ".join(f"{O[k][x]:,}" for x in ("wrong_all", "wrong_general", "avoidable_all", "avoidable_general")) + " |")
    lines += ["", "## Properties violated", ""] + [f"- {k}: " + (", ".join(f"{v} ({P[k][v]:,})" for v in sorted(P[k], key=lambda s: int(s[1:]))) or "none") for k in L]
    lines += ["", "## Without requests that arrive without context labels", "", f"Combinations compared: {LAB['n']:,}", "", *lines[6:8]]
    lines += [f"| {k} | " + " | ".join([f"{LAB['decisions'][k][x]:,}" for x in ("permit", "escalate", "deny")]
              + [f"{LAB['score'][k][x]:,}" for x in ("wrong_all", "wrong_general", "avoidable_all", "avoidable_general")]) + " |" for k in L]
    lines += ["", "## First decision in the nine change attempts", "", "| Attempt | " + " | ".join(L) + " |", "|---|" + "---|" * len(L)]
    attempts = {}
    for name, _, i, d in port.tests():
        m = re.match(r"(c\d[ab]?)_proposal", name)
        if m:
            attempts[m[1]] = [decide(b, i, d) for b in NAMES] + [port.decide(i, d)[0]]
            lines.append(f"| {m[1]} | " + " | ".join(attempts[m[1]]) + " |")
    write("baselines.md", "\n".join(lines))
    write("baselines.json", json.dumps(dict(n=N, ok=OK, decisions=D, score=O, properties=P, labelled=LAB, attempts=attempts), indent=1))
    print("\n".join(lines)); print("seconds", round(time.time() - t))
    problems = [f"{N:,} combinations, expected {EXPECTED:,}"] * (N != EXPECTED)
    problems += ["the complete policy made a wrong permit"] * bool(O["Complete"]["wrong_all"])
    if len(sys.argv) > 1:
        a, b = compare(os.path.abspath(sys.argv[1]), T)
        write("baselines_opa.md", f"Compared with Open Policy Agent: {a:,} baseline decisions, {b:,} different.")
        print(f"compared with OPA: {a:,} decisions, {b:,} different")
        problems += [f"{b} decisions differ from OPA"] * bool(b) + ["OPA comparison incomplete"] * (a != 5 * search.EXPECTED)
    stop_if(problems)
