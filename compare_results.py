"""Compare newly generated results with the published ones.

Usage: python compare_results.py [--full]     (writes results/comparison.md; fails if anything differs)
Timing and the OPA executable differ between computers and are not compared. --full also requires the files
that only `run_all.py --full` produces.
"""
import os, re, sys

from results_dir import OUT, ROOT

REF = os.path.join(ROOT, "results", "reference")
MACHINE = {"timing.md", "timing_raw.json", "mechanisms_timing.md", "opa_version.txt", "scaling.csv", "scaling.md", "scaling_samples.csv.gz",
           "scaling_large.csv", "scaling_large.md", "scaling_large_samples.csv.gz"}
FULL_ONLY = {"compare_with_opa.md", "baselines_opa.md"}


def text(folder, name):
    with open(os.path.join(folder, name), encoding="utf-8") as f:
        return re.sub(r"SQLite \d+(\.\d+)+", "SQLite", f.read().replace("\r", "")).strip()


rows, bad = [], 0
for name in sorted(os.listdir(REF)):
    new = os.path.exists(os.path.join(OUT, name))
    if name in MACHINE:
        state = "not compared (depends on the computer)"
    elif not new and name in FULL_ONLY and "--full" not in sys.argv:
        state = "not run (needs --full)"
    elif not new:
        state, bad = "MISSING", bad + 1
    elif text(REF, name) == text(OUT, name):
        state = "same"
    else:
        state, bad = "DIFFERENT", bad + 1
    rows.append(f"| {name} | {state} |")
report = "\n".join(["# New results compared with the published results", "", "| File | Result |", "|---|---|", *rows, "",
                    f"Files that differ or are missing: {bad}"])
print(report)
with open(os.path.join(ROOT, "results", "comparison.md"), "w", encoding="utf-8", newline="\n") as f:
    f.write(report + "\n")
sys.exit(1 if bad or not rows else 0)
