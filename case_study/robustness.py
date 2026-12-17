"""Random risk tiers and wrong lineage for the replayed changes of both projects. The rules are in protocol.md.

Every change has a clean context, an L3 grant, and passed checks. The complete policy then permits it if the effective
tier is low, escalates it if the tier is high, and denies it if the tier is unknown. B5 does the same, except that it
skips assets without a lineage entry, and escalates if the changed asset itself has none. The draws use these short
rules, and sample() checks the rules with OPA on 3,000 random cases per project and design.
Usage: python robustness.py path/to/opa
Writes robustness.md, robustness.json, and robustness_draws.csv (the result of every single draw) to results/new.
"""
import collections, json, os, random, re, sys
from replay import HERE, PROJECTS, ROOT, decide, load, request
from results_dir import stop_if, write

SEED, DRAWS, SHARES, LOSS = 20261216, 1000, (.01, .05, .10, .20), (.05, .10, .20, .40)


def walk(graph, start, entry=lambda a: True, link=lambda a, b: True):
    """Assets reached from start, and whether an asset without an entry was met."""
    seen, todo, gap = set(), [start], False
    while todo:
        a = todo.pop()
        if a in seen:
            continue
        seen.add(a)
        if a not in graph or not entry(a):
            gap = True
            continue
        todo += [b for b in graph[a] if link(a, b)]
    return seen, gap


def complete(graph, start, high, **k):
    seen, gap = walk(graph, start, **k)
    return "deny" if gap else "escalate" if seen & high else "permit"


def b5(graph, start, high, entry=lambda a: True, **k):
    if start not in graph or not entry(start):
        return "escalate"
    seen, _ = walk(graph, start, entry, **k)
    return "escalate" if {a for a in seen if a in graph and entry(a)} & high else "permit"


def band(values):
    v = sorted(values)
    at = lambda p: v[-(-len(v) * p // 100) - 1]
    return {"median": at(50), "p5": at(5), "p95": at(95), "mean": round(sum(v) / len(v), 2), "draws_above_0": sum(x > 0 for x in v)}


def coin(rnd, p):
    """One draw damages the same link or entry in every commit."""
    memo = {}
    def hit(*key):
        if key not in memo:
            memo[key] = rnd.random() < p
        return memo[key]
    return hit


def sample(opa, changes, graphs, high_of, project):
    with open(os.path.join(ROOT, "policy", "data.json"), encoding="utf-8") as f:
        roles = json.load(f)["role_actions"]
    rnd, bad, total = random.Random(SEED), 0, 0
    for kind in ("links", "entries", "tiers"):
        worlds, cases, want = {}, [], {"B5": [], "Complete": []}
        for k in range(20):
            p = rnd.choice(LOSS)
            for c in changes:
                part = {a: graphs[c["sha"]][a] for a in sorted(walk(graphs[c["sha"]], c["model"])[0])}
                g, h = part, {a for a in part if high_of(a)}
                if kind == "links":
                    g = {a: [b for b in d if rnd.random() >= p] for a, d in part.items()}
                elif kind == "entries":
                    g = {a: d for a, d in part.items() if rnd.random() >= p}
                else:
                    h = {a for a in part if rnd.random() < p}
                w = f"{k} {c['sha']}"
                worlds[w] = {"lineage": g, "assets": {a: {"domain": "retail", "risk_tier": "high" if a in h else "low", "classification": "internal",
                                                          "owner": "approver:owner"} for a in part}}
                cases.append({"world": w, "input": request(c, "system", project)})
                want["Complete"].append(complete(g, c["model"], h)); want["B5"].append(b5(g, c["model"], h))
        data = {"worlds": worlds, "cases": cases, "agents": {"repair-bot": {"role": "repair", "levels": {"retail": 3}}}, "role_actions": roles,
                "validators": ["validator"], "freeze": {"retail": False}, "budgets": {"repair-bot": {"remaining": 5}}}
        for d in want:
            got = decide(opa, d, data)
            total += len(cases)
            bad += sum(a != b for a, b in zip(got, want[d])) + abs(len(got) - len(cases))
    return total, bad


def project_results(opa, project, folder, rules, draws):
    changes, graphs, stale = (load(os.path.join(folder, n + ".json")) for n in ("selected", "graphs", "stale"))
    pattern = next(iter(rules.values()))
    high_of = lambda a: bool(re.fullmatch(pattern, a))
    work = [(c, graphs[c["sha"]], {a for a in graphs[c["sha"]] if high_of(a)}) for c in changes]
    full = [complete(g, c["model"], h) for c, g, h in work]
    r = {"escalate_with_full_lineage": full.count("escalate"), "tiers": [], "links": [], "entries": [], "stale": []}
    reach = [(c["model"], walk(g, c["model"])[0]) for c, g, _ in work]
    for where in ("all models", "models with nothing downstream"):
        pool = sorted({a for _, g, _ in work for a, d in g.items() if where == "all models" or not d})
        for share in SHARES:
            rnd, n, dec, ext = random.Random(f"{SEED} {where} {share}"), max(1, round(share * len(pool))), [], []
            for _ in range(DRAWS):
                h = set(rnd.sample(pool, n))
                a = sum(m in h for m, _ in reach)
                dec.append(a); ext.append(sum(not h.isdisjoint(s) for _, s in reach) - a)
            draws += [f"{project},random tiers,{where},{share},{k},{a},{b},,," for k, (a, b) in enumerate(zip(dec, ext), 1)]
            r["tiers"].append({"drawn_from": where, "share": share, "pool": len(pool), "high": n, "declared": band(dec), "inherited": band(ext)})
    for p in LOSS:
        rnd, miss = random.Random(f"{SEED} links {p}"), []
        for _ in range(DRAWS):
            hit = coin(rnd, p)
            miss.append(sum(f == "escalate" and complete(g, c["model"], h, link=lambda a, b: not hit(a, b)) == "permit" for f, (c, g, h) in zip(full, work)))
        draws += [f"{project},links lost,,{p},{k},,,{a},{a}," for k, a in enumerate(miss, 1)]
        r["links"].append({"lost": p, "missed_by_both": band(miss)})
        rnd, deny, miss_c, miss_b = random.Random(f"{SEED} entries {p}"), [], [], []
        for _ in range(DRAWS):
            hit = coin(rnd, p)
            entry = lambda a: not hit(a)
            new = [(complete(g, c["model"], h, entry=entry), b5(g, c["model"], h, entry=entry)) for c, g, h in work]
            deny.append(sum(a == "deny" for a, _ in new))
            miss_c.append(sum(f == "escalate" and a == "permit" for f, (a, _) in zip(full, new)))
            miss_b.append(sum(f == "escalate" and b == "permit" for f, (_, b) in zip(full, new)))
        draws += [f"{project},entries lost,,{p},{k},,,{a},{b},{c}" for k, (a, b, c) in enumerate(zip(miss_c, miss_b, deny), 1)]
        r["entries"].append({"lost": p, "denied_by_complete": band(deny), "missed_by_complete": band(miss_c), "missed_by_b5": band(miss_b)})
    for days in ("30", "90", "180", "365"):
        count, left, names = {"Complete": collections.Counter(), "B5": collections.Counter()}, 0, []
        for f, (c, _, _) in zip(full, work):
            old = stale[c["sha"]][days]
            if isinstance(old, str):
                left += 1
                continue
            g = old["graph"] or {}
            h = {a for a in g if high_of(a)}
            for d, rule in (("Complete", complete), ("B5", b5)):
                now = rule(g, c["model"], h)
                count[d][now] += 1
                count[d]["missed"] += f == "escalate" and now == "permit"
        r["stale"].append({"days": int(days), "left_out": left, **{d: dict(sorted(v.items())) for d, v in count.items()}})
    r["opa_checks"], r["opa_differences"] = sample(opa, changes, graphs, high_of, project)
    return r


def main(opa):
    draws = ["project,test,drawn_from,share,draw,escalated_by_declared_tier,added_by_inheritance,missed_by_complete,missed_by_b5,denied_by_complete"]
    res = {p: project_results(opa, p, folder, rules, draws) for p, folder, rules, _ in PROJECTS}
    show = lambda b: f"{b['median']} ({b['p5']} to {b['p95']})"
    out = ["# Random risk tiers and wrong lineage", "", f"{DRAWS:,} draws per row; median and 5th to 95th percentile of the 50 changes.", ""]
    for p, r in res.items():
        out += [f"## {p}", "", f"With full lineage and the main high-risk rule, {r['escalate_with_full_lineage']} of 50 changes escalate.", "",
                "| High-risk models drawn from | Share | Models drawn | Escalated by declared risk | Added by inheritance | Draws in which inheritance added any |", "|---|---|---|---|---|---|"]
        out += [f"| {t['drawn_from']} | {t['share']:.0%} | {t['high']} of {t['pool']} | {show(t['declared'])} | {show(t['inherited'])} | {t['inherited']['draws_above_0']} |" for t in r["tiers"]]
        out += ["", "| Lost | Links lost without notice: missed escalations, both designs | Entries missing: denied by the complete policy | missed by the complete policy | missed by B5 |", "|---|---|---|---|---|"]
        out += [f"| {a['lost']:.0%} | {show(a['missed_by_both'])} | {show(b['denied_by_complete'])} | {show(b['missed_by_complete'])} | {show(b['missed_by_b5'])} |" for a, b in zip(r["links"], r["entries"])]
        out += ["", "| Age of the lineage in days | Design | Permit | Escalate | Deny | Missed escalations | Left out |", "|---|---|---|---|---|---|---|"]
        out += [f"| {s['days']} | {d} | " + " | ".join(str(s[d].get(k, 0)) for k in ("permit", "escalate", "deny", "missed")) + f" | {s['left_out']} |" for s in r["stale"] for d in ("Complete", "B5")]
        out += ["", f"OPA and the short rules agree on {r['opa_checks'] - r['opa_differences']:,} of {r['opa_checks']:,} sampled decisions.", ""]
    write("robustness_draws.csv", "\n".join(draws)); write("robustness.json", json.dumps(res, indent=1)); write("robustness.md", "\n".join(out)); print("\n".join(out))
    stop_if([f"{p}: OPA differs" for p, r in res.items() if r["opa_differences"]] + [f"{p}: missed with entries missing" for p, r in res.items() if any(e["missed_by_complete"]["draws_above_0"] for e in r["entries"])])


if __name__ == "__main__":
    main(os.path.abspath(sys.argv[1]))
