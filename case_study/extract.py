"""Rebuild selected.json, graphs.json, and selection.csv from the public repository, and compare them with the saved files.

Usage: git clone https://github.com/fivetran/dbt_shopify somewhere
       python extract.py somewhere
       git clone https://github.com/tuva-health/tuva-core elsewhere
       python extract.py elsewhere tuva_core

Sample: commits.json lists single-parent commits that touched models/, newest first (95, and the newest 97 for tuva_core). For each, the .sql files under
models/ that exist before and after and differ (outer white space aside) are eligible. One file per commit is taken, the
one with the smallest SHA-256 of commit identifier and path, until there are 50 commits.
Graph: an edge runs from a model to every model whose SQL names it in a literal, one-argument ref(), in the parent
commit. Comments are removed first. Both branches of a condition count, and references built by macros are missed.
"""
import csv, hashlib, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def models(repo, sha):
    git = ["git", "-C", repo]
    names = subprocess.run(git + ["ls-tree", "-r", "--name-only", sha, "models/"], capture_output=True, check=True).stdout.decode().split("\n")
    names = [n for n in names if n.endswith(".sql")]
    raw = subprocess.run(git + ["cat-file", "--batch"], input="".join(f"{sha}:{n}\n" for n in names).encode(), capture_output=True, check=True).stdout
    out, at = {}, 0
    for n in names:
        end = raw.index(b"\n", at)
        size = int(raw[at:end].split()[2])
        out[n] = raw[end + 1:end + 1 + size].decode("utf-8")
        at = end + size + 2
    return out


def graph(sql):
    stem = lambda f: f.rsplit("/", 1)[1][:-4]
    g = {stem(f): [] for f in sql}
    if len(g) != len(sql):
        sys.exit("two models share a name")
    for f, s in sql.items():
        s = re.sub(r"\{#.*?#\}|/\*.*?\*/|--[^\n]*", "", s, flags=re.S)
        for a in sorted(set(re.findall(r"""\bref\s*\(\s*['"](\w+)['"]\s*\)""", s))):
            if a in g:
                g[a].append(stem(f))
    return g


def main(repo, folder=""):
    sha256 = lambda s: hashlib.sha256(s.encode()).hexdigest()
    load = lambda n: json.load(open(os.path.join(HERE, folder, n), encoding="utf-8"))
    rows, graphs, seen = [], {}, []
    for sha, parent, date in load("commits.json"):
        real = subprocess.run(["git", "-C", repo, "show", "-s", "--format=%P", sha], capture_output=True, text=True, check=True).stdout.split()
        if real != [parent]:
            sys.exit(f"{sha}: parent differs")
        now, old = models(repo, sha), models(repo, parent)
        changed = [f for f in now if f in old and now[f].strip() != old[f].strip()]
        seen.append([sha, parent, date, str(len(changed))])
        if changed:
            f = min(changed, key=lambda p: sha256(sha + p))
            graphs[sha] = graph(old)
            rows.append(dict(sha=sha, parent=parent, date=date, model=f.rsplit("/", 1)[1][:-4], path=f, before=sha256(old[f]), after=sha256(now[f])))
        if len(rows) == 50:
            break
    norm = lambda gs: {s: {k: sorted(v) for k, v in g.items()} for s, g in gs.items()}
    saved = [r for r in csv.reader(open(os.path.join(HERE, folder, "selection.csv"), encoding="utf-8")) if r][1:]
    checks = {"selected changes": rows == load("selected.json"), "graphs": norm(graphs) == norm(load("graphs.json")), "commits visited": seen == saved}
    print(checks)
    sys.exit(not all(checks.values()))


if __name__ == "__main__":
    main(*sys.argv[1:3])
