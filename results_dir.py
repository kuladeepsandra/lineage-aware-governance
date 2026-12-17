"""Where scripts write their output: results/new, or the folder named in RESULTS_DIR.

results/reference holds the published results and is never written to by a script. compare_results.py
compares the two.
"""
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.environ.get("RESULTS_DIR") or os.path.join(ROOT, "results", "new"))
os.makedirs(OUT, exist_ok=True)


def write(name, text):
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
        f.write(text.rstrip("\n") + "\n")


def stop_if(problems):
    """End with a failing exit status if any check found a problem."""
    if problems:
        raise SystemExit("CHECK FAILED\n- " + "\n- ".join(problems))
