"""Graphs of up to 100,000 assets, and the time of the effective-tier rule alone beside the full decision.

The graphs, the request, and the server are those of scale.py, and the whole graph is downstream of the changed asset.
Each cell has three rounds of 100 requests after warm-up (20, or 5 for 100,000 assets). "Evaluation" is OPA's own time
for evaluating the query, without HTTP and JSON. The order of the policies and of the two queries alternates.
Usage: python large.py path/to/opa       (about an hour or more; keep the computer idle)
Writes scaling_large.csv, scaling_large.md, and scaling_large_samples.csv.gz to results/new.
"""
import csv, gzip, io, json, os, platform, subprocess, tempfile
from common import OPA, Server, body, peak_mib, q, tree, world
from results_dir import OUT, write

RUNS, ROUNDS = 100, 3
QUERY = {"decision": "escalate", "tier": "high"}   # rule and expected answer
samples, memory = {}, {}
jobs = [(shape, n, k) for n in (100, 1000, 10000, 100000) for shape, k in (("chain", 1), ("tree", 4), ("star", n))]
for rnd in range(ROUNDS):
    for j, (shape, n, k) in enumerate(jobs):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "data.json")
            with open(path, "w") as f:
                json.dump(world(tree(n, k)), f)
            for pol in (("B5", "Complete") if (rnd + j) % 2 else ("Complete", "B5")):
                s = Server(pol, path)
                try:
                    for what in (("tier", "decision") if rnd % 2 else ("decision", "tier")):
                        a = []
                        for i in range(-(5 if n == 100000 else 20), RUNS):
                            answer, ms = s.ask(f"/v1/data/agentgate/{what}?metrics=true", body("0"))
                            if answer.get("result") != QUERY[what]:
                                raise SystemExit(f"CHECK FAILED: {what} gave {answer.get('result')}")
                            if i >= 0:
                                a.append((ms, answer["metrics"]["timer_rego_query_eval_ns"] / 1e6))
                        samples.setdefault((shape, n, pol, what), []).append(a)
                        print(rnd + 1, shape, n, pol, what, f"median {q([x for x, _ in a], .5):.2f} evaluation {q([y for _, y in a], .5):.2f}", flush=True)
                    memory[shape, n, pol] = max(memory.get((shape, n, pol), 0), peak_mib(s.p.pid))
                finally:
                    s.stop()
buf = io.StringIO()
w = csv.writer(buf, lineterminator="\n")
w.writerow(["graph", "assets", "policy", "query", "requests", "median_ms", "p95_ms", "p95_lowest_round", "p95_highest_round", "evaluation_median_ms", "evaluation_p95_ms", "peak_memory_MiB"])
for (shape, n, pol, what), rounds in samples.items():
    a, e, p = [x for r in rounds for x, _ in r], [y for r in rounds for _, y in r], [q([x for x, _ in r], .95) for r in rounds]
    w.writerow([shape, n, pol, what, len(a), *[f"{x:.2f}" for x in (q(a, .5), q(a, .95), min(p), max(p), q(e, .5), q(e, .95))], f"{memory[shape, n, pol]:.1f}"])
write("scaling_large.csv", buf.getvalue())
rows = list(csv.reader(io.StringIO(buf.getvalue())))
version = subprocess.run([OPA, "version"], capture_output=True, text=True).stdout.split("\n")[0]
write("scaling_large.md", "\n".join(["# Larger graphs, and the effective-tier rule alone", "", "| " + " | ".join(rows[0]) + " |", "|" + "---|" * len(rows[0]), *["| " + " | ".join(r) + " |" for r in rows[1:]], "",
      f"{ROUNDS} rounds of {RUNS} requests; percentiles over all rounds.", f"System: {platform.system()} {platform.release()}, {platform.processor()}, OPA {version}."]))
with gzip.open(os.path.join(OUT, "scaling_large_samples.csv.gz"), "wt", newline="\n") as f:
    f.write("graph,assets,policy,query,round,ms,evaluation_ms\n")
    for (shape, n, pol, what), rounds in samples.items():
        for k, r in enumerate(rounds, 1):
            f.writelines(f"{shape},{n},{pol},{what},{k},{x:.4f},{y:.4f}\n" for x, y in r)
print("done")
