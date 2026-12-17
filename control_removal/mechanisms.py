"""Separate the effects of inherited risk and content origin, with the same conventional change controls in all designs.

    B4_declared  neither mechanism (B4 with the declared risk tier)
    B4           inherited risk only
    B5_declared  content origin only (B5 with the declared risk tier)
    B5           both

Three comparisons: the combinations and the scoring of baselines.py, with the six general properties that apply;
the replayed changes of case_study/, with the main high-risk rule; and, with --time, the time per decision.
Every decision of the two new designs is compared with OPA; baselines.py does this for B4 and B5.
Usage: python mechanisms.py path/to/opa [--time]
Writes mechanisms.md and mechanisms.json to results/new, and with --time only mechanisms_timing.md.
"""
import collections, json, os, re, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
import baselines, port, search
from results_dir import stop_if, write

DESIGNS = {"B4_declared": "neither", "B4": "inherited risk", "B5_declared": "content origin", "B5": "both"}
NEW = ["B4_declared", "B5_declared"]


def run(asset):
    t, wrong, text = collections.Counter(), collections.Counter(), {b: [] for b in NEW}
    combos = list(search.inputs(asset, port.DATA))
    for cfg, d in search.configs(asset, port.DATA):
        data, line = dict(port.DATA, **d), {b: [] for b in NEW}
        for c, i in combos:
            r = {b: baselines.decide(b, i, data) for b in DESIGNS}
            for b in NEW:
                line[b].append(r[b][0])
            if c[0] not in baselines.MAY[cfg[0]] or c[6] == "rejected":
                continue
            t["n"] += 1
            bad = sorted(set(search.violations(asset, cfg, c)) - baselines.OWN)
            for b, x in r.items():
                t[f"{b} {x}"] += 1
                if x == "permit" and bad:
                    t[f"{b} wrong"] += 1
                    wrong[f"{b} {' and '.join(bad)}"] += 1
                if x != "permit" and not bad:
                    t[f"{b} avoidable"] += 1
        for b in NEW:
            text[b].append("".join(line[b]))
    return t, wrong, {b: "".join(x) for b, x in text.items()}


def replay(opa):
    sys.path.insert(0, os.path.join(port.HERE, "..", "case_study"))
    import replay as rp
    res = {}
    for project, folder, rules, _ in rp.PROJECTS:
        changes, graphs = (rp.load(os.path.join(folder, n + ".json")) for n in ("selected", "graphs"))
        pattern = next(iter(rules.values()))
        worlds = {c["sha"]: {"lineage": graphs[c["sha"]], "assets": {m: {"domain": "retail", "risk_tier": "high" if re.fullmatch(pattern, m) else "low",
                  "classification": "internal", "owner": "approver:owner"} for m in graphs[c["sha"]]}} for c in changes}
        cases = [{"world": c["sha"], "input": rp.request(c, label, project)} for label in ("system", "retrieved_data") for c in changes]
        data = {"worlds": worlds, "cases": cases, "agents": {"repair-bot": {"role": "repair", "levels": {"retail": 3}}}, "role_actions": port.DATA["role_actions"],
                "validators": ["validator"], "freeze": {"retail": False}, "budgets": {"repair-bot": {"remaining": 5}}}
        got = {b: rp.decide(opa, b, data) for b in DESIGNS}
        assert all(len(v) == 100 for v in got.values())
        res[project] = {b: {"escalated_clean": v[:50].count("escalate"), "escalated_untrusted": v[50:].count("escalate"),
                            "missed_clean": sum(x == "permit" and y == "escalate" for x, y in zip(v[:50], got["B5"][:50])),
                            "missed_untrusted": sum(x == "permit" and y == "escalate" for x, y in zip(v[50:], got["B5"][50:]))} for b, v in got.items()}
    return res


def timing(opa):
    import timing_cases
    out = ["# Mean time per decision (milliseconds), range of 3 runs", "", "| Input | " + " | ".join(DESIGNS) + " |", "|---|" + "---|" * len(DESIGNS)]
    inputs = {n: i for n, _, i, _ in port.tests()}
    for label, name in timing_cases.CASES:
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "input.json")
            with open(path, "w") as f:
                json.dump(inputs[name], f)
            v = {b: [] for b in DESIGNS}
            for _ in range(3):
                for b in DESIGNS:
                    r = subprocess.run([opa, "bench", "--format", "json", "-d", os.path.join(port.HERE, "baseline_policies", b, "agentgate.rego"),
                                        "-d", os.path.join(port.POLICY, "data.json"), "-i", path, "data.agentgate.decision"], capture_output=True, text=True, check=True)
                    d = json.loads(r.stdout)
                    v[b].append(d["T"] / d["N"] / 1e6)
        out.append(f"| {label} | " + " | ".join(f"{min(x):.2f} to {max(x):.2f}" for x in v.values()) + " |")
    write("mechanisms_timing.md", "\n".join(out)); print("\n".join(out))


def main(opa):
    t, wrong, text = collections.Counter(), collections.Counter(), {}
    with ProcessPoolExecutor(4) as ex:
        for a, (x, y, z) in zip(search.TRUTH, ex.map(run, search.TRUTH)):
            t.update(x); wrong.update(y); text[a] = z
    baselines.NAMES = NEW
    checked, differ = baselines.compare(opa, text)
    rep = replay(opa)
    out = ["# Inherited risk and content origin, separately and together", "", f"Combinations compared: {t['n']:,}. Wrong permits and avoidable stops are scored with the six general properties that apply.", "",
           "| Design | Mechanism | Permit | Escalate | Deny | Wrong permits | Avoidable stops |", "|---|---|---|---|---|---|---|"]
    out += [f"| {b} | {m} | " + " | ".join(f"{t[f'{b} {k}']:,}" for k in ("permit", "escalate", "deny", "wrong", "avoidable")) + " |" for b, m in DESIGNS.items()]
    out += ["", "Properties violated by the wrong permits:", ""] + [f"- {b}: " + ("; ".join(f"{k.split(' ', 1)[1]} {v:,}" for k, v in sorted(wrong.items()) if k.split(" ")[0] == b) or "none") for b in DESIGNS]
    out += ["", f"Compared with Open Policy Agent: {checked:,} decisions of the two new designs, {differ:,} different.", "", "## Replay of 50 changes to each project", "",
            "Missed: escalated by B5 and permitted by the design.", "", "| Project | Design | Clean: escalated | Clean: missed | Untrusted: escalated | Untrusted: missed |", "|---|---|---|---|---|---|"]
    out += [f"| {p} | {b} | " + " | ".join(str(r[k]) for k in ("escalated_clean", "missed_clean", "escalated_untrusted", "missed_untrusted")) + " |" for p, d in rep.items() for b, r in d.items()]
    write("mechanisms.md", "\n".join(out)); print("\n".join(out))
    write("mechanisms.json", json.dumps(dict(totals=dict(sorted(t.items())), wrong=dict(sorted(wrong.items())), opa_checked=checked, opa_different=differ, replay=rep), indent=1))
    stop_if([f"{differ} decisions differ from OPA"] * bool(differ) + ["OPA comparison incomplete"] * (checked != 2 * search.EXPECTED)
            + ["unexpected number of combinations"] * (t["n"] != baselines.EXPECTED))


if __name__ == "__main__":
    (timing if "--time" in sys.argv else main)(os.path.abspath(sys.argv[1]))
