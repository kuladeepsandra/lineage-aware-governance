"""Decision time of the corrected and the earlier policy on several inputs, with `opa bench`.

Usage: python timing.py path/to/opa        (writes timing.md and timing_raw.json to results/new)
"""
import json, os, platform, subprocess, sys, tempfile
import port
from results_dir import write
from timing_cases import CASES

HERE = os.path.dirname(os.path.abspath(__file__))
inputs = {n: i for n, _, i, _ in port.tests()}
RUNS = 3
RAW = []             # every run, as measured
COUNTS = []          # (operations, seconds) of every run


def bench(policy, data, path, name):
    r = subprocess.run([OPA, "bench", "--format", "json", "-d", policy, "-d", data, "-i", path, "data.agentgate.decision"],
                       capture_output=True, text=True, check=True)
    d = json.loads(r.stdout)
    COUNTS.append((d["N"], d["T"] / 1e9))
    RAW.append(dict(input=name, policy=os.path.relpath(policy, HERE).replace(os.sep, "/"), operations=d["N"], nanoseconds=d["T"]))
    return d["T"] / d["N"] / 1e6


OPA = os.path.abspath(sys.argv[1])
out = ["# Mean time per decision (milliseconds), range of %d runs, one process" % RUNS, "",
       "| Input | Corrected policy | Earlier policy | B1 | B2 | B3 | B4 | B5 |", "|---|---|---|---|---|---|---|---|"]
for label, name in CASES:
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(inputs[name], f)
    cells = []
    for pol, data in ((os.path.join(HERE, "..", "policy", "agentgate.rego"), os.path.join(HERE, "..", "policy", "data.json")),
                      (os.path.join(HERE, "policy_variants", "earlier_policy", "agentgate.rego"), os.path.join(HERE, "policy_variants", "earlier_policy", "data.json")),
                      *[(os.path.join(HERE, "baseline_policies", b, "agentgate.rego"), os.path.join(HERE, "..", "policy", "data.json")) for b in ("B1", "B2", "B3", "B4", "B5")]):
        v = [bench(pol, data, f.name, name) for _ in range(RUNS)]
        cells.append(f"{min(v):.2f} to {max(v):.2f}")
    os.unlink(f.name)
    out.append(f"| {label} | " + " | ".join(cells) + " |"); print(out[-1], flush=True)
ops, secs = [c[0] for c in COUNTS], [c[1] for c in COUNTS]
version = subprocess.run([OPA, "version"], capture_output=True, text=True).stdout.split("\n")[0]
out += ["", f"Runs: {len(COUNTS)}; operations per run: {min(ops):,} to {max(ops):,}; measured time per run: {min(secs):.2f} to {max(secs):.2f} s.",
        f"System: {platform.system()} {platform.release()}, {platform.processor()}, Python {platform.python_version()}, OPA {version}."]
print("\n".join(out[-2:]))
write("timing.md", "\n".join(out))
write("timing_raw.json", json.dumps(dict(command="opa bench --format json", runs_per_input=RUNS, system=out[-1], runs=RAW), indent=1))
