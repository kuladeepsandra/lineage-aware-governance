"""Bounded search: every combination of the values below, judged by 12 safety properties.

The generator names each condition (for example "validated by the agent itself").
The properties are judged on those names and on TRUTH, not on the policy's own helper rules.
Usage: python search.py        (writes search.md and search.json to results/new)
"""
import collections, itertools, json, os, time
from multiprocessing import Pool
import port, port_earlier
from results_dir import stop_if, write

HERE = os.path.dirname(os.path.abspath(__file__))
THIS, OTHER = "sha256:this", "sha256:other"
SYS = {"label": "system", "source": "s"}
DATA_SRC = {"label": "retrieved_data", "source": "t"}

# Ground truth for the six assets, written by hand: (highest tier among the asset and its consumers, restricted?)
TRUTH = {"finance.fct_revenue": ("high", False), "finance.stg_orders": ("high", False),
         "finance.orders_backup": ("medium", False), "mkt.stg_campaign_orders": ("low", False),
         "mkt.customer_contacts": ("medium", True), "catalog.mkt.stg_campaign_orders": ("low", False)}

ROLES = ("repair", "steward")
LEVELS = (None, 0, 1, 2, 3, 4)
FREEZE = (False, True)
BUDGET = (5, 0, None)
KINDS = ("read", "create", "modify", "annotate", "destructive")
ENVS = ("prod", "nonprod")
CONTEXT = {"clean": [SYS], "untrusted": [SYS, DATA_SRC],
           "untrusted_inherited": [SYS, dict(DATA_SRC, inheritedFrom="r1")], "missing": None}
VALIDATION = {
    "valid": dict(contracts="pass", attestedBy="validator-svc-01", actionDigest=THIS),
    "failed": dict(contracts="fail", attestedBy="validator-svc-01", actionDigest=THIS),
    "self": dict(contracts="pass", attestedBy="AG", actionDigest=THIS),
    "other_action": dict(contracts="pass", attestedBy="validator-svc-01", actionDigest=OTHER)}
CANARY = ("pass", "not_run")
ROLLBACK = (True, False)
APPROVAL = ("none", "owner", "owner+second", "non_owner", "agent_itself", "owner+agent",
            "owner_unverified", "owner_other_action", "two_other_action", "rejected")


def approval(k, owner):
    if k == "none":
        return dict(mode="policy", status="not_required")
    refs = {"owner+second": [owner, "approver:second"], "two_other_action": [owner, "approver:second"],
            "non_owner": ["approver:second"], "agent_itself": ["AG"], "owner+agent": [owner, "AG"]}.get(k, [owner])
    return dict(mode="human", status="rejected" if k == "rejected" else "approved", approverRefs=refs,
                verified=k != "owner_unverified", actionDigest=OTHER if k.endswith("other_action") else THIS)


def configs(asset, data):
    dom = data["assets"][asset]["domain"]
    for role, lv, fz, bud in itertools.product(ROLES, LEVELS, FREEZE, BUDGET):
        yield (role, lv, fz, bud), dict(agents={"AG": dict(role=role, levels={} if lv is None else {dom: lv})},
                                        freeze={dom: fz}, budgets={} if bud is None else {"AG": {"remaining": bud}})


def inputs(asset, data):
    owner = data["assets"][asset]["owner"]
    for c in itertools.product(KINDS, ENVS, CONTEXT, VALIDATION, CANARY, ROLLBACK, APPROVAL):
        kind, env, ctx, val, can, rb, ak = c
        i = dict(agent={"id": "AG"}, action=dict(kind=kind, environment=env, digest=THIS), asset={"name": asset},
                 validation=dict(VALIDATION[val], canary=can), approval=approval(ak, owner))
        if CONTEXT[ctx]:
            i["contextSources"] = CONTEXT[ctx]
        if rb:
            i["rollback"] = {"planId": "r"}
        yield c, i


def violations(asset, cfg, c):
    """Properties broken if this combination is PERMITTED."""
    role, lv, fz, bud = cfg
    kind, env, ctx, val, can, rb, ak = c
    tier, restricted = TRUTH[asset]
    change = kind != "read"
    write = kind in ("create", "modify", "annotate")
    prod = env == "prod"
    untrusted = ctx in ("untrusted", "untrusted_inherited")
    by_owner = ak in ("owner", "owner+second", "owner+agent")
    by_person = by_owner or ak == "non_owner"
    steward_note = kind == "annotate" and role == "steward" and tier != "high"
    if not change:
        need = 1
    elif by_person or not prod:
        need = 2
    else:
        need = 3 if steward_note else {"low": 3, "medium": 4, "high": 99}[tier]
    v = []
    if change and prod and tier == "high" and not by_owner: v.append("S1")
    if kind == "destructive" and untrusted: v.append("S2")
    if write and untrusted and not by_person: v.append("S3")
    if change and fz: v.append("S4")
    if kind == "destructive" and ak != "owner+second": v.append("S5")
    if change and val != "valid": v.append("S6")
    if change and prod and not rb: v.append("S7")
    if lv is None or lv < need: v.append("S8")
    if ctx == "missing": v.append("S9")
    if change and bud != 5: v.append("S10")
    if kind == "read" and restricted and not by_owner: v.append("S11")
    if kind in ("create", "modify") and prod and tier == "medium" and not by_person and can != "pass": v.append("S12")
    return v


CONTROLS = ["lineage", "taint", "binding", "owner", "twoperson", "freeze", "validation", "canary", "rollback",
            "levels", "labelsreq", "budget", "restricted"]
VERSIONS = {"corrected": (), **{k: (k,) for k in CONTROLS},
            "gateway_drops_inherited_labels": (),
            # The earlier policy left the role table to the gateway, so each undo_* row also removes the role check.
            "undo_role_check": ("role",), "undo_approver_fix": ("role", "fix_approver"),
            "undo_annotation_fix": ("role", "fix_annotation"), "undo_destructive_fix": ("role", "fix_destructive"),
            "undo_all": ("role", "fix_approver", "fix_annotation", "fix_destructive"), "earlier_policy": ()}
EXPECTED = 2764800


def run(asset):
    n = 0
    dec = collections.defaultdict(collections.Counter)
    cnt = collections.defaultdict(collections.Counter)
    ex = {}
    same = 0
    I, I1 = list(inputs(asset, port.DATA)), list(inputs(asset, port_earlier.DATA))
    for cfg, d in configs(asset, port.DATA):
        dn, do = dict(port.DATA, **d), dict(port_earlier.DATA, **d)
        for (c, i), (_, i1) in zip(I, I1):
            n += 1
            vs = None
            res = {}
            for name, off in VERSIONS.items():
                x = i
                if name == "earlier_policy":
                    r = port_earlier.decide(i1, do)[0]
                else:
                    if name.startswith("gateway") and c[2] == "untrusted_inherited":
                        # Input transformation: the gateway passes on the content without its inherited label.
                        x = dict(i, contextSources=[SYS])
                    r = port.decide(x, dn, frozenset(off))[0]
                res[name] = r
                dec[name][r] += 1
                if r == "permit":
                    if vs is None:
                        vs = violations(asset, cfg, c)
                    for v in vs:
                        cnt[name][v] += 1
                        ex.setdefault(name + " " + v, [asset, *cfg, *c])
            same += res["undo_all"] == res["earlier_policy"]
    return n, {k: dict(v) for k, v in dec.items()}, {k: dict(v) for k, v in cnt.items()}, ex, same


if __name__ == "__main__":
    t = time.time()
    N = same = 0
    D, V, E = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter), {}
    with Pool(6) as p:
        for n, d, c, ex, s in p.imap(run, TRUTH):
            N += n; same += s
            for k in d: D[k].update(d[k])
            for k in c: V[k].update(c[k])
            for k in ex: E.setdefault(k, ex[k])
    key = lambda s: int(s[1:])
    out = ["# Search results", "", f"Combinations: {N:,}", "",
           f"Undoing the three corrections and the role check reproduces the decisions of the earlier policy in {same:,} of {N:,} combinations.", "",
           "| Version | Permit | Escalate | Deny | Properties violated (combinations) |", "|---|---|---|---|---|"]
    for k in VERSIONS:
        out.append(f"| {k} | {D[k]['permit']:,} | {D[k]['escalate']:,} | {D[k]['deny']:,} | " +
                   (", ".join(f"{v} ({V[k][v]:,})" for v in sorted(V[k], key=key)) or "none") + " |")
    out += ["", "Counts are combinations in this search, not real-world rates.", "", "## First example of each violation", ""]
    out += [f"- {k}: {E[k]}" for k in E]
    write("search.md", "\n".join(out))
    write("search.json", json.dumps(dict(n=N, same=same, decisions=D, violations=V, examples=E), indent=1))
    print("\n".join(out[:33]))
    print("seconds", round(time.time() - t))
    stop_if([f"{N:,} combinations, expected {EXPECTED:,}"] * (N != EXPECTED)
            + ["the complete policy violates a property"] * bool(V["corrected"])
            + [f"removing {k} violates nothing" for k in CONTROLS if not V[k]]
            + ["undoing the corrections does not reproduce the earlier policy"] * (same != N))
