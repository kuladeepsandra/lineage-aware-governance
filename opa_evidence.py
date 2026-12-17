"""Save what Open Policy Agent itself reports: version, strict check, every test, and coverage.

Usage: python opa_evidence.py path/to/opa       (writes opa_*.txt and opa_coverage.json)
"""
import hashlib, json, os, re, subprocess, sys

from results_dir import ROOT, stop_if, write

TESTS, EARLIER_TESTS = 95, 40
opa, problems = os.path.abspath(sys.argv[1]), []
EARLIER = "control_removal/policy_variants/earlier_policy"


def run(*args):
    r = subprocess.run([opa, *args], cwd=ROOT, capture_output=True, text=True)
    if r.returncode:
        problems.append("opa " + " ".join(args) + " failed")
    return r.stdout + r.stderr


with open(opa, "rb") as f:
    sha = hashlib.sha256(f.read()).hexdigest()
write("opa_version.txt", run("version") + f"\nsha256 of the executable used: {sha}")
write("opa_check_strict.txt", "opa check --strict policy\n" + (run("check", "--strict", "policy").strip() or "no errors"))
for name, path, want in (("opa_tests.txt", "policy", TESTS), ("opa_tests_earlier_policy.txt", EARLIER, EARLIER_TESTS)):
    text = run("test", "-v", path)
    results = sorted(re.findall(r"^data\.(\S+: \w+)", text, re.M))      # sorted, and without the durations
    write(name, "\n".join([f"opa test -v {path}", *results, *re.findall(r"^(?:PASS|FAIL|ERROR): .*", text, re.M)]))
    if f"PASS: {want}/{want}" not in text:
        problems.append(f"{path}: expected {want} passing tests")
cov = json.loads(run("test", "policy", "--coverage"))
write("opa_coverage.json", json.dumps(cov, indent=1).replace("\\\\", "/"))
if cov["coverage"] != 100:
    problems.append("coverage is below 100")
print(f"{TESTS} tests and {EARLIER_TESTS} tests of the earlier policy; coverage {cov['coverage']}")
stop_if(problems)
