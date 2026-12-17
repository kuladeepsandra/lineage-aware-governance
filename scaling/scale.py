"""How decision time grows with the lineage graph, for B5 and the complete policy.

A fresh OPA server holds one synthetic graph, and one client sends requests over local HTTP. The time of a request
includes local communication and excludes start-up and loading. Every request must escalate: the changed asset is
declared low risk, and the last asset downstream of it is high.
  Part 1: chain, four-way tree, and star of 10 to 10,000 assets; the whole graph is downstream of the changed asset.
  Part 2: a chain of 10,000 assets; the changed asset has 1 to 1,000 assets in its downstream set, itself included.
Each cell is measured in three separate rounds, with the order of the policies alternating, after 20 warm-up requests.
Usage: python scale.py path/to/opa [requests per round, default 1000]      (about an hour or more; keep the computer idle)
Writes scaling.csv, scaling.md, and scaling_samples.csv.gz to results/new.
"""
import csv, gzip, io, json, os, platform, subprocess, sys, tempfile, time
from common import OPA, Server, body, peak_mib, q, tree, world
from results_dir import OUT, write

RUNS, ROUNDS, WARM = int(sys.argv[2]) if len(sys.argv) > 2 else 1000, 3, 20


def measure(server, asset):
    text, ms = body(asset), []
    for i in range(-WARM, RUNS):
        t = time.perf_counter_ns()
        server.c.request("POST", "/v1/data/agentgate/decision", text, {"Content-Type": "application/json"})
        d = json.loads(server.c.getresponse().read())["result"]
        t = time.perf_counter_ns() - t
        if d != "escalate":
            raise SystemExit("CHECK FAILED: unexpected decision " + d)
        if i >= 0:
            ms.append(t / 1e6)
    return ms


samples, memory = {}, {}
jobs = [(shape, n, tree(n, k), [(n, "0")]) for n in (10, 100, 1000, 10000) for shape, k in (("chain", 1), ("tree", 4), ("star", n))]
jobs.append(("part of a 10,000-asset chain", 10000, tree(10000, 1), [(r, str(10000 - r)) for r in (1, 10, 100, 1000)]))
for rnd in range(ROUNDS):
    for j, (shape, n, g, targets) in enumerate(jobs):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "data.json")
            with open(path, "w") as f:
                json.dump(world(g), f)
            for pol in (("B5", "Complete") if (rnd + j) % 2 else ("Complete", "B5")):
                s = Server(pol, path)
                try:
                    for reach, asset in targets:
                        key = (shape, n, reach, pol)
                        a = measure(s, asset)
                        samples.setdefault(key, []).append(a)
                        print(rnd + 1, *key, f"mean {sum(a) / len(a):.2f} p95 {q(a, .95):.2f}", flush=True)
                    key = (shape, n, pol)
                    memory[key] = max(memory.get(key, 0), peak_mib(s.p.pid))
                finally:
                    s.stop()
buf = io.StringIO()
w = csv.writer(buf, lineterminator="\n")
w.writerow(["graph", "assets", "downstream_set", "policy", "requests", "mean_ms", "median_ms", "p95_ms", "p99_ms", "p95_lowest_round", "p95_highest_round", "peak_memory_MiB"])
for (shape, n, reach, pol), rounds in samples.items():
    a = [x for r in rounds for x in r]
    w.writerow([shape, n, reach, pol, len(a), *[f"{x:.3f}" for x in (sum(a) / len(a), q(a, .5), q(a, .95), q(a, .99), min(q(r, .95) for r in rounds), max(q(r, .95) for r in rounds))],
                f"{memory[shape, n, pol]:.1f}"])
write("scaling.csv", buf.getvalue())
rows = list(csv.reader(io.StringIO(buf.getvalue())))
version = subprocess.run([OPA, "version"], capture_output=True, text=True).stdout.split("\n")[0]
write("scaling.md", "\n".join(["# Decision time and lineage size", "", "| " + " | ".join(rows[0]) + " |", "|" + "---|" * len(rows[0]), *["| " + " | ".join(r) + " |" for r in rows[1:]], "",
      f"{ROUNDS} rounds of {RUNS:,} requests after {WARM} warm-up requests; percentiles over all rounds.", f"System: {platform.system()} {platform.release()}, {platform.processor()}, OPA {version}."]))
with gzip.open(os.path.join(OUT, "scaling_samples.csv.gz"), "wt", newline="\n") as f:
    f.write("graph,assets,downstream_set,policy,round,ms\n")
    for (shape, n, reach, pol), rounds in samples.items():
        for k, r in enumerate(rounds, 1):
            f.writelines(f'"{shape}",{n},{reach},{pol},{k},{x:.4f}\n' for x in r)
print("done")
