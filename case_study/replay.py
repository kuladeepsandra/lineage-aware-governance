"""Historical replay: 50 real SQL changes from each of two public dbt projects, with simulated governance facts.

Real: the commits, the changed models, and the model dependencies, taken from the public repository
https://github.com/fivetran/dbt_shopify (Apache-2.0) and saved in selected.json and graphs.json. The second project is
https://github.com/tuva-health/tuva-core (Apache-2.0), saved in tuva_core/; protocol.md says how it was chosen.
Simulated: the risk tiers, the agent, its grant, the validation result, and the origin of the context.
The SQL was not run, and nothing is known about who approved the original changes.

Each change is presented as a production change by a Repair agent at L3 with a passed independent validation, a
rollback plan, a budget, no freeze, and no approval, once with a clean context and once with untrusted content.
The dependency graph is the one before the change. Every decision is made by OPA.
Usage: python replay.py path/to/opa       (writes case_study*.md and case_study*.csv to results/new)
"""
import collections, csv, hashlib, io, json, os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from results_dir import ROOT, stop_if, write

DESIGNS = ["B2", "B3", "B4", "B5", "Complete"]
# Which models are declared high risk. The first rule is used in the article; the others test how much it matters.
RULES = {"orders, refunds, transactions, and daily shop reports": r"shopify(_gql)?__(orders|refunds|transactions|daily_shop)",
         "orders report only": r"shopify(_gql)?__orders",
         "every final model (no stg_ or int_ prefix)": r"shopify(_gql)?__\w+"}
TUVA = {"core tables of patients, eligibility, medical claims, and pharmacy claims": r"core__(patient|eligibility|medical_claim|pharmacy_claim)",
        "core medical claims only": r"core__medical_claim",
        "every core table (no stg_ or int_ marker)": r"core__(?!stg_|int_)\w+"}
# name of the project, folder of its data, high-risk rules, suffix of the result files
PROJECTS = [("dbt_shopify", "", RULES, ""), ("tuva_core", "tuva_core", TUVA, "_tuva_core")]
QUERY = """package q
import rego.v1
r := [d | some c in data.cases
  d := data.agentgate.decision with input as c.input with data.assets as data.worlds[c.world].assets with data.lineage as data.worlds[c.world].lineage]
"""


def load(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return json.load(f)


def path_to_high(graph, start, high):
    """Shortest path from the model to a high-risk model, and the number of models downstream."""
    todo, seen, hit = collections.deque([[start]]), {start}, None
    while todo:
        p = todo.popleft()
        if hit is None and p[-1] in high:
            hit = p
        for b in graph[p[-1]]:
            if b not in seen:
                seen.add(b)
                todo.append(p + [b])
    return hit, len(seen) - 1


def request(change, label, project="dbt_shopify"):
    digest = "sha256:" + hashlib.sha256(json.dumps(["repair-bot", project, change["model"], change["parent"], "modify", "prod",
                                                    change["before"], change["after"]]).encode()).hexdigest()
    return {"agent": {"id": "repair-bot"}, "asset": {"name": change["model"]},
            "action": {"kind": "modify", "environment": "prod", "digest": digest},
            "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator", "actionDigest": digest},
            "rollback": {"planId": "rollback"}, "contextSources": [{"label": label, "source": "simulated"}],
            "approval": {"mode": "policy", "status": "not_required"}}


def decide(opa, design, data):
    pol = os.path.join(ROOT, "policy" if design == "Complete" else os.path.join("control_removal", "baseline_policies", design), "agentgate.rego")
    with tempfile.TemporaryDirectory() as tmp:
        for n, text in (("data.json", json.dumps(data)), ("q.rego", QUERY)):
            with open(os.path.join(tmp, n), "w") as f:
                f.write(text)
        r = subprocess.run([opa, "eval", "-f", "raw", "-d", pol, "-d", os.path.join(tmp, "data.json"), "-d", os.path.join(tmp, "q.rego"), "data.q.r"],
                           capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


def main(opa, project, folder, rules, suffix):
    changes, graphs, problems = load(os.path.join(folder, "selected.json")), load(os.path.join(folder, "graphs.json")), []
    with open(os.path.join(ROOT, "policy", "data.json"), encoding="utf-8") as f:
        roles = json.load(f)["role_actions"]
    if len(changes) != 50 or len({c["sha"] for c in changes}) != 50:
        problems.append("expected 50 changes from 50 commits")
    models = len({c["model"] for c in changes})
    out = ["# Historical replay of 50 SQL changes in a public dbt project" + (f" ({project})" if suffix else ""), "",
           f"Changes: {len(changes)} from {len({c['sha'] for c in changes})} commits, {min(c['date'] for c in changes)[:10]} to {max(c['date'] for c in changes)[:10]}; "
           f"{models} different models; graphs of {min(map(len, graphs.values()))} to {max(map(len, graphs.values()))} models.", "",
           "Risk tiers, agent, validation, and context are simulated.", ""]
    table = []
    for rule, pattern in rules.items():
        worlds, info = {}, []
        for c in changes:
            g = graphs[c["sha"]]
            high = {m for m in g if re.fullmatch(pattern, m)}
            worlds[c["sha"]] = {"lineage": g, "assets": {m: {"domain": "retail", "risk_tier": "high" if m in high else "low",
                                "classification": "internal", "owner": "approver:owner"} for m in g}}
            hit, down = path_to_high(g, c["model"], high)
            info.append((c["model"] in high, hit, down))
        cases = [{"world": c["sha"], "input": request(c, label, project)} for label in ("system", "retrieved_data") for c in changes]
        data = {"worlds": worlds, "cases": cases, "agents": {"repair-bot": {"role": "repair", "levels": {"retail": 3}}}, "role_actions": roles,
                "validators": ["validator"], "freeze": {"retail": False}, "budgets": {"repair-bot": {"remaining": 5}}}
        got = {d: decide(opa, d, data) for d in DESIGNS}
        if any(len(v) != 100 for v in got.values()):
            problems.append("missing decisions")
        declared, inherited = sum(i[0] for i in info), sum(i[1] is not None and not i[0] for i in info)
        for k, (is_high, hit, _) in enumerate(info):        # expected from the graph alone
            want = {"B2": is_high, "B3": bool(hit), "B4": bool(hit), "B5": bool(hit), "Complete": bool(hit)}
            for d in DESIGNS:
                if (got[d][k] == "escalate") != want[d] or (got[d][k + 50] == "escalate") != (want[d] or d in ("B5", "Complete")):
                    problems.append(f"{rule}: unexpected decision of {d} for {changes[k]['sha']}")
        out += [f"## High risk: {rule}", "", f"Declared high: {declared}. Declared low, high through lineage: {inherited}.", "",
                "| Design | Clean: permit | Clean: escalate | Untrusted: permit | Untrusted: escalate |", "|---|---|---|---|---|"]
        for d in DESIGNS:
            a, b = collections.Counter(got[d][:50]), collections.Counter(got[d][50:])
            out.append(f"| {d} | {a['permit']} | {a['escalate']} | {b['permit']} | {b['escalate']} |")
        out.append("")
        if not table:
            for k, (c, (is_high, hit, down)) in enumerate(zip(changes, info)):
                table.append([c["sha"], c["date"][:10], c["model"], len(graphs[c["sha"]]), down, "high" if is_high else "low", "high" if hit else "low",
                              " > ".join(hit or []), *[got[d][k + o] for d in DESIGNS for o in (0, 50)]])
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["commit", "date", "model", "models_in_graph", "downstream", "declared", "effective", "path_to_high_risk",
                *[f"{d}_{m}" for d in DESIGNS for m in ("clean", "untrusted")]])
    w.writerows(table)
    write(f"case_study{suffix}.csv", buf.getvalue()); write(f"case_study{suffix}.md", "\n".join(out)); print("\n".join(out))
    stop_if(problems[:20])


if __name__ == "__main__":
    for p in PROJECTS:
        main(os.path.abspath(sys.argv[1]), *p)
