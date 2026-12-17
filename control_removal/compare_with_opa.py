"""Compare the Python port with Open Policy Agent on every combination of search.py.

Usage: python compare_with_opa.py path/to/opa        (writes compare_with_opa.md to results/new)
Covers the corrected policy, each version with one control removed, and the earlier policy.
Takes about an hour on a laptop and needs about 8 GB of memory.
"""
import json, os, subprocess, sys, tempfile, time
from concurrent.futures import ProcessPoolExecutor
from multiprocessing.pool import ThreadPool
import port, port_earlier, search
from results_dir import stop_if, write

HERE = os.path.dirname(os.path.abspath(__file__))
VERSIONS = ["corrected"] + search.CONTROLS + ["earlier_policy"]
ASSETS = list(search.TRUTH)
QUERY = '''package batch
import rego.v1
res := [s | some c in data.grid.configs
  s := concat("", [substring(d, 0, 1) | some i in data.grid.inputs
    d := data.agentgate.decision with input as i with data.agents as c.agents with data.freeze as c.freeze with data.budgets as c.budgets])]
'''


def port_side(job):
    version, n = job
    mod = port_earlier if version == "earlier_policy" else port
    I = [i for _, i in search.inputs(ASSETS[n], mod.DATA)]
    off = frozenset(search.VERSIONS[version])
    out = []
    for _, d in search.configs(ASSETS[n], mod.DATA):
        data = dict(mod.DATA, **d)
        out.append("".join((mod.decide(i, data) if mod is port_earlier else mod.decide(i, data, off))[0][0] for i in I))
    return "".join(out)


def main(opa):
    start = time.time()
    tmp = tempfile.mkdtemp()
    open(os.path.join(tmp, "batch.rego"), "w").write(QUERY)
    for n, a in enumerate(ASSETS):
        json.dump({"grid": {"inputs": [i for _, i in search.inputs(a, port.DATA)],
                            "configs": [d for _, d in search.configs(a, port.DATA)]}},
                  open(os.path.join(tmp, f"grid{n}.json"), "w"))
    jobs = [(v, n) for v in VERSIONS for n in range(len(ASSETS))]
    with ProcessPoolExecutor(6) as ex:
        expected = dict(zip(jobs, ex.map(port_side, jobs)))
    print("port finished", round(time.time() - start), "s", flush=True)

    def opa_side(job):
        version, n = job
        data = os.path.join(HERE, "policy_variants", "earlier_policy", "data.json") if version == "earlier_policy" else \
            os.path.join(HERE, "..", "policy", "data.json")
        r = subprocess.run([opa, "eval", "-f", "raw", "-d", os.path.join(HERE, "policy_variants", version, "agentgate.rego"),
                            "-d", data, "-d", os.path.join(tmp, "batch.rego"), "-d", os.path.join(tmp, f"grid{n}.json"),
                            "data.batch.res"], capture_output=True, text=True)
        if r.returncode:
            raise SystemExit(version + r.stderr[:500] + r.stdout[:500])
        return job, "".join(json.loads(r.stdout))

    count, parts = {v: [0, 0] for v in VERSIONS}, {}
    with ThreadPool(4) as pool:
        for job, got in pool.imap_unordered(opa_side, jobs):
            want = expected[job]
            assert len(want) == len(got) > 0
            count[job[0]][0] += len(got)
            diff = sum(x != y for x, y in zip(want, got))
            count[job[0]][1] += diff
            parts[job] = (len(got), diff, got.count("p"), got.count("e"), got.count("d"))
            print(job, round(time.time() - start), "s", flush=True)
    lines = ["# Python port compared with Open Policy Agent", "", "| Version | Decisions compared | Different |", "|---|---|---|"]
    lines += [f"| {v} | {a:,} | {b:,} |" for v, (a, b) in count.items()]
    lines += ["", f"Total: {sum(a for a, _ in count.values()):,} decisions, {sum(b for _, b in count.values()):,} different."]
    lines += ["", "## Every run of OPA", "", "| Version | Asset | Decisions | Different | Permit | Escalate | Deny |", "|---|---|---|---|---|---|---|"]
    lines += [f"| {v} | {ASSETS[n]} | " + " | ".join(f"{x:,}" for x in parts[v, n]) + " |" for v, n in jobs]
    write("compare_with_opa.md", "\n".join(lines))
    print("\n".join(lines))
    stop_if([f"{v}: {b} different decisions" for v, (_, b) in count.items() if b]
            + [f"{v}: {a:,} decisions, expected {search.EXPECTED:,}" for v, (a, _) in count.items() if a != search.EXPECTED])


if __name__ == "__main__":
    main(os.path.abspath(sys.argv[1]))
