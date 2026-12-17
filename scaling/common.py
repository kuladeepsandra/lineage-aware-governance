"""Synthetic graphs, the request, and the OPA server process used by scale.py and large.py."""
import ctypes, http.client, json, math, os, socket, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from results_dir import ROOT

OPA = os.path.abspath(sys.argv[1])
POLICY = {"B5": os.path.join(ROOT, "control_removal", "baseline_policies", "B5", "agentgate.rego"), "Complete": os.path.join(ROOT, "policy", "agentgate.rego")}
q = lambda a, p: sorted(a)[math.ceil(p * len(a)) - 1]


def peak_mib(pid):
    """Largest resident memory of the OPA process so far, including the runtime and the loaded graph."""
    if os.name == "nt":
        class Counters(ctypes.Structure):
            _fields_ = [("cb", ctypes.c_ulong), ("faults", ctypes.c_ulong)] + [(n, ctypes.c_size_t) for n in ("peak", "now", "a", "b", "c", "d", "e", "f")]
        k, c = ctypes.WinDLL("kernel32"), Counters()
        k.OpenProcess.restype = ctypes.c_void_p
        h = ctypes.c_void_p(k.OpenProcess(0x1000, False, pid))
        c.cb = ctypes.sizeof(c)
        if not k.K32GetProcessMemoryInfo(h, ctypes.byref(c), c.cb):
            raise OSError("no memory information")
        k.CloseHandle(h)
        return c.peak / 2**20
    with open(f"/proc/{pid}/status") as f:
        return next(int(line.split()[1]) for line in f if line.startswith("VmHWM")) / 1024


def tree(n, k):
    g = {str(i): [] for i in range(n)}
    for i in range(1, n):
        g[str((i - 1) // k)].append(str(i))
    return g


def world(g):
    last = str(len(g) - 1)
    return {"assets": {a: {"domain": "d", "risk_tier": "high" if a == last else "low", "classification": "internal", "owner": "approver:owner"} for a in g},
            "lineage": g, "agents": {"bot": {"role": "repair", "levels": {"d": 3}}}, "role_actions": {"repair": ["read", "create", "modify"]},
            "validators": ["validator"], "freeze": {"d": False}, "budgets": {"bot": {"remaining": 5}}}


def body(asset):
    return json.dumps({"input": {"agent": {"id": "bot"}, "asset": {"name": asset}, "action": {"kind": "modify", "environment": "prod", "digest": "sha256:x"},
                                 "validation": {"contracts": "pass", "canary": "not_run", "attestedBy": "validator", "actionDigest": "sha256:x"},
                                 "rollback": {"planId": "r"}, "contextSources": [{"label": "system", "source": "s"}],
                                 "approval": {"mode": "policy", "status": "not_required"}}})


class Server:
    def __init__(self, policy, data_file):
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
        self.p = subprocess.Popen([OPA, "run", "-s", "--addr", f"127.0.0.1:{port}", "--log-level", "error", "--skip-version-check", POLICY[policy], data_file])
        self.c = http.client.HTTPConnection("127.0.0.1", port, timeout=120)
        for _ in range(1200):
            try:
                self.c.request("GET", "/health"); self.c.getresponse().read()
                return
            except OSError:
                self.c.close(); time.sleep(.05)
        raise RuntimeError("OPA did not start")

    def ask(self, path, text):
        """One request: the full answer and its time in milliseconds."""
        t = time.perf_counter_ns()
        self.c.request("POST", path, text, {"Content-Type": "application/json"})
        answer = json.loads(self.c.getresponse().read())
        return answer, (time.perf_counter_ns() - t) / 1e6

    def stop(self):
        self.c.close(); self.p.kill(); self.p.wait()
