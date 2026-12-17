"""What the forensic queries lose if parts of the lineage record are missing.

Usage: python records_removal.py        (writes records_removal.md to results/new)
"""
import glob, json, os
import port                      # puts the package folder on the path
import lineage_store
from results_dir import stop_if, write

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
EVENTS = [json.load(open(p, encoding="utf-8")) for p in sorted(glob.glob(os.path.join(ROOT, "events", "*.json")))]
QUERIES = sorted(os.listdir(os.path.join(ROOT, "queries")))


def counts(events):
    db = lineage_store.open_store(events)
    return [len(lineage_store.query(db, q)[1]) for q in QUERIES]


def no_inherited_labels(e):
    e = json.loads(json.dumps(e))
    for s in e.get("run", {}).get("facets", {}).get("ainp_agentAction", {}).get("contextSources", []):
        if "inheritedFrom" in s:
            s["label"] = "platform_metadata"; del s["inheritedFrom"]
    return e


rows = [("Complete record", counts(EVENTS)),
        ("Without refused attempts", counts([e for e in EVENTS if e["eventType"] != "ABORT"])),
        ("Without inherited labels", counts([no_inherited_labels(e) for e in EVENTS]))]
out = ["# Rows returned by each query", "", "| Record | Q1 | Q2 | Q3 | Q4 |", "|---|---|---|---|---|"]
out += [f"| {n} | " + " | ".join(map(str, c)) + " |" for n, c in rows]
write("records_removal.md", "\n".join(out))
print("\n".join(out))
stop_if(["unexpected row counts"] * ([c for _, c in rows] != [[1, 4, 0, 4], [1, 4, 0, 2], [1, 4, 0, 3]]))
