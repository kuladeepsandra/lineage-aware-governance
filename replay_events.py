"""Repeat the decision of every recorded change attempt from its event and the governance state at that time.

The policy input is rebuilt from the event alone. The state (registry, role table, catalogue, lineage, freeze,
and budget) and the policy version come from replay/manifest.json.
Usage: python replay_events.py path/to/opa      (writes replay.md)
"""
import hashlib, json, os, subprocess, sys, tempfile

import action_digest
from results_dir import ROOT, stop_if, write


def at(p):
    return os.path.join(ROOT, *p.split("/"))


def load(p):
    with open(at(p), encoding="utf-8") as f:
        return json.load(f)


def to_input(ev):
    a, o = ev["run"]["facets"]["ainp_agentAction"], ev["outputs"][0]
    c = o["facets"]["ainp_agentChange"]
    return {"agent": a["agent"], "action": a["action"], "asset": {"name": o["name"]}, "contextSources": a["contextSources"],
            "approval": a["approval"], "validation": c["validation"], "rollback": c["rollback"]}


def main(opa):
    man, problems = load("replay/manifest.json"), []
    rows = ["# Recorded decisions repeated from the events", "",
            "| Event | Freeze in finance | Recorded | Repeated | Digest recomputed |", "|---|---|---|---|---|"]
    for e in man["events"]:
        ev, b = load(e["event"]), man["bundles"][e["bundleVersion"]]
        facet = ev["run"]["facets"]["ainp_agentAction"]
        with open(at(b["policy"]), "rb") as f:
            got = "sha256:" + hashlib.sha256(f.read().replace(b"\r", b"")).hexdigest()
        if got != b["policyDigest"]:
            problems.append("the policy file is not the recorded version")
        if ev["run"]["runId"] != e["runId"] or facet["policyDecision"]["bundleVersion"] != e["bundleVersion"]:
            problems.append(e["event"] + ": manifest does not match the event")
        state = load(b["state"])
        state["freeze"] = e["freeze"]
        state["budgets"][facet["agent"]["id"]] = {"remaining": e["budgetRemaining"]}
        with tempfile.TemporaryDirectory() as tmp:
            for n, x in (("data.json", state), ("input.json", to_input(ev))):
                with open(os.path.join(tmp, n), "w") as f:
                    json.dump(x, f)
            r = subprocess.run([opa, "eval", "-f", "raw", "-d", at(b["policy"]), "-d", os.path.join(tmp, "data.json"),
                                "-i", os.path.join(tmp, "input.json"), "data.agentgate.decision"],
                               capture_output=True, text=True, check=True)
        recorded, repeated = facet["policyDecision"]["result"], r.stdout.strip()
        same = action_digest.digest(action_digest.from_event(ev)) == facet["action"]["digest"]
        if not recorded == repeated == e["expected"]:
            problems.append(f"{e['event']}: recorded {recorded}, repeated {repeated}")
        if not same:
            problems.append(f"{e['event']}: digest does not match the recorded action")
        rows.append(f"| {e['event']} | {'yes' if e['freeze']['finance'] else 'no'} | {recorded} | {repeated} | {'matches' if same else 'DIFFERS'} |")
    write("replay.md", "\n".join(rows))
    print("\n".join(rows))
    if len(man["events"]) != 9:
        problems.append("expected nine events")
    stop_if(problems)


if __name__ == "__main__":
    main(os.path.abspath(sys.argv[1]))
