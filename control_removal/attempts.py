"""Nine change attempts and all policy tests, with one control removed at a time.

Usage: python attempts.py        (writes attempts.md to results/new)
"""
import copy, re
import port, search
from results_dir import stop_if, write

T = list(port.tests())
CASES = [t for t in T if re.match(r"c\d", t[0])]


def drop_inherited(i):
    """Simulate a gateway that loses inherited labels: the content arrives as platform metadata."""
    i = copy.deepcopy(i)
    for s in i.get("contextSources", []):
        if "inheritedFrom" in s:
            s["label"] = "platform_metadata"; del s["inheritedFrom"]
    return i


rows = ["# Change attempts and tests with one control removed", "",
        "| Version | Change attempts with a different decision | Tests failing (of %d) |" % len(T), "|---|---|---|"]
problems = [n for n, _, i, d in CASES if port.decide(i, d)[0] != n.rsplit("_", 1)[1]]
base = {n: port.decide(i, d)[0] for n, _, i, d in CASES}
for name, off in search.VERSIONS.items():
    if name == "earlier_policy":
        continue
    f = frozenset(off)
    change = drop_inherited if name.startswith("gateway") else (lambda i: i)
    diff = [f"{n}: {base[n]} to {port.decide(change(i), d, f)[0]}" for n, _, i, d in CASES if port.decide(change(i), d, f)[0] != base[n]]
    fail = [n for n, e, i, d in T if not port.ok(e, port.decide(change(i), d, f))]
    if name in search.CONTROLS and not fail or name == "corrected" and fail:
        problems.append(f"{name}: {len(fail)} failing tests")
    rows.append(f"| {name} | {'; '.join(diff) or 'none'} | {len(fail)}: {', '.join(fail) or 'none'} |")
write("attempts.md", "\n".join(rows))
print("\n".join(rows))
stop_if(problems)
