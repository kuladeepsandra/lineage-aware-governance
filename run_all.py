"""Run every check in this package.

Usage: python run_all.py path/to/opa            (about 15 minutes)
       python run_all.py path/to/opa --full     (adds the comparison with OPA and the timing; about four hours)

New results go to results/new. Any failed test, wrong decision, missing combination, or difference from the
published results in results/reference stops the run with a failing exit status.
"""
import os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CR = os.path.join(HERE, "control_removal")


def run(title, cmd, cwd=HERE):
    print("\n==", title, flush=True)
    if subprocess.run(cmd, cwd=cwd).returncode:
        sys.exit("FAILED: " + title)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    opa, py = os.path.abspath(sys.argv[1]), sys.executable
    full = "--full" in sys.argv
    run("OPA version, strict check, tests, and coverage", [py, "opa_evidence.py", opa])
    run("schemas, events, digests, queries, and probes", [py, "run_checks.py"])
    run("audit query against the policy", [py, "audit_check.py", opa])
    run("recorded decisions repeated", [py, "replay_events.py", opa])
    run("Python port against the policy tests", [py, "port.py"], CR)
    run("nine change attempts", [py, "attempts.py"], CR)
    run("lineage record", [py, "records_removal.py"], CR)
    run("approval evidence in all designs", [py, "approver_cases.py", opa], CR)
    run("bounded search", [py, "search.py"], CR)
    run("what escalations wait for", [py, "check_fix_first.py"], CR)
    run("replay on two public dbt projects", [py, os.path.join("case_study", "replay.py"), opa])
    run("random risk tiers and wrong lineage", [py, os.path.join("case_study", "robustness.py"), opa])
    run("simpler designs", [py, "baselines.py"] + ([opa] if full else []), CR)
    run("inherited risk and content origin separately", [py, "mechanisms.py", opa], CR)
    if full:
        run("comparison with OPA", [py, "compare_with_opa.py", opa], CR)
        run("timing", [py, "timing.py", opa], CR)
        run("timing of the separate mechanisms", [py, "mechanisms.py", opa, "--time"], CR)
        run("decision time and lineage size", [py, os.path.join("scaling", "scale.py"), opa])
        run("larger graphs", [py, os.path.join("scaling", "large.py"), opa])
    run("new results against the published results", [py, "compare_results.py"] + (["--full"] if full else []))
    print("\nAll checks passed.")
