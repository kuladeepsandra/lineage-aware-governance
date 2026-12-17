"""Check `fix_first` on every combination of search.py.

For each escalation, an approval is added: verified, bound to the action, from the owner and a second person.
If `fix_first` is empty, that approval must permit the action. If it is not empty, it must not.
Usage: python check_fix_first.py        (writes fix_first.md to results/new)
"""
from multiprocessing import Pool
import port, search
from results_dir import stop_if, write


def run(asset):
    owner = port.DATA["assets"][asset]["owner"]
    full = search.approval("owner+second", owner)
    n = wait = fix = wrong = 0
    I = [i for _, i in search.inputs(asset, port.DATA)]
    for _, d in search.configs(asset, port.DATA):
        data = dict(port.DATA, **d)
        for i in I:
            n += 1
            dec, _, first = port.decide(i, data)
            if dec != "escalate":
                continue
            after = port.decide(dict(i, approval=full), data)[0]
            if first:
                fix += 1; wrong += after == "permit"
            else:
                wait += 1; wrong += after != "permit"
    return n, wait, fix, wrong


if __name__ == "__main__":
    with Pool(6) as p:
        n, wait, fix, wrong = (sum(x) for x in zip(*p.map(run, search.TRUTH)))
    text = (f"# What an escalation is waiting for\n\nCombinations: {n:,}\n\n- Escalations that wait only for approval: {wait:,}\n"
            f"- Escalations with something to fix first: {fix:,}\n- Cases where `fix_first` was wrong: {wrong:,}\n")
    write("fix_first.md", text)
    print(text)
    stop_if(["`fix_first` was wrong"] * bool(wrong) + ["unexpected number of combinations"] * (n != search.EXPECTED))
