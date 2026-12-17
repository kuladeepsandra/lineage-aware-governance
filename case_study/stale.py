"""Build stale.json, or compare it: for each selected change, the project's lineage 30, 90, 180, and 365 days before the parent commit.

Usage: python stale.py path/to/clone [tuva_core] [--write]
The older commit is the newest first-parent ancestor of the parent commit that is at least that old. Only the part of
the older graph downstream of the changed model is saved; null means that the model had no entry in it yet.
"""
import datetime, json, os, subprocess, sys
from extract import HERE, graph, models


def main(repo, folder="", save=False):
    git = lambda *a: subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True, check=True).stdout.strip()
    path, seen, out = os.path.join(HERE, folder), {}, {}
    with open(os.path.join(path, "selected.json"), encoding="utf-8") as f:
        changes = json.load(f)
    for c in changes:
        out[c["sha"]] = {}
        for days in (30, 90, 180, 365):
            t = datetime.datetime.fromisoformat(git("show", "-s", "--format=%cI", c["parent"])) - datetime.timedelta(days=days)
            old = git("rev-list", "-1", "--first-parent", "--before=" + t.isoformat(), c["parent"])
            if not old:
                out[c["sha"]][str(days)] = "before the project"
                continue
            if old not in seen:
                try:
                    seen[old] = graph(models(repo, old))
                except SystemExit:
                    seen[old] = "two models share a name"
            g = seen[old]
            if isinstance(g, str) or not g:
                out[c["sha"]][str(days)] = g or "before the project"
                continue
            part, todo = {}, [c["model"]]
            while todo:
                a = todo.pop()
                if a in g and a not in part:
                    part[a] = sorted(g[a]); todo += g[a]
            out[c["sha"]][str(days)] = {"commit": old, "graph": part or None}
    name = os.path.join(path, "stale.json")
    if save:
        with open(name, "w", encoding="utf-8", newline="\n") as f:
            json.dump(out, f, indent=0, sort_keys=True)
    with open(name, encoding="utf-8") as f:
        same = json.load(f) == out
    print("stale.json:", same)
    sys.exit(not same)


if __name__ == "__main__":
    a = [x for x in sys.argv[2:] if x != "--write"]
    main(sys.argv[1], *a[:1], save="--write" in sys.argv)
