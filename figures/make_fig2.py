"""Draw Fig. 2 (decision time and lineage size) from results/reference/scaling.csv and scaling_large.csv.

The two files come from separate runs with different sampling, so each has its own panel.
"""
import csv, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"], "font.size": 8, "pdf.fonttype": 42})
HERE = os.path.dirname(os.path.abspath(__file__))


def read(name):
    with open(os.path.join(HERE, "..", "results", "reference", name), encoding="utf-8") as f:
        return list(csv.DictReader(f))


first = [x for x in read("scaling.csv") if x["graph"] in ("chain", "tree", "star")]
second = [x for x in read("scaling_large.csv") if x["query"] == "decision"]
DESIGNS = (("Complete", "Complete policy", "#B8471B", "-"), ("B5", "B5", "#1F5A99", "--"))
SHAPES = (("chain", "o"), ("tree", "^"), ("star", "s"))
fig, axes = plt.subplots(1, 2, figsize=(3.5, 2.55), sharey=True)
for ax, rows, title in ((axes[0], first, "(a) 3 rounds of 1,000"), (axes[1], second, "(b) 3 rounds of 100")):
    for pol, _, color, line in DESIGNS:
        for shape, mark in SHAPES:
            r = [x for x in rows if x["graph"] == shape and x["policy"] == pol]
            assert len(r) == 4
            ax.plot([int(x["assets"]) for x in r], [float(x["median_ms"]) for x in r], linestyle=line if shape == "chain" else "none",
                    marker=mark, ms=3.8, mfc="white" if pol == "B5" else color, mec=color, color=color, lw=1)
    ax.set_xscale("log"); ax.set_yscale("log")
    ticks = sorted({int(x["assets"]) for x in rows})
    ax.set_xticks(ticks, [f"{t // 1000}k" if t >= 1000 else str(t) for t in ticks])
    ax.set_xlim(ticks[0] / 1.6, ticks[-1] * 1.6)
    ax.set_title(title, fontsize=7.5, pad=3)
    ax.grid(alpha=.25, lw=.5); ax.spines[["top", "right"]].set_visible(False)
axes[0].set_yticks([5, 10, 50, 100, 500, 1000], ["5", "10", "50", "100", "500", "1,000"])
for ax in axes:
    ax.minorticks_off()
axes[0].set_ylabel("Median decision time (ms)")
fig.supxlabel("Assets in the downstream set", fontsize=8, y=.115)
keys = [Line2D([], [], color=c, ls=l, lw=1, marker="o", ms=3.8, mfc="white" if p == "B5" else c, label=n) for p, n, c, l in DESIGNS]
keys += [Line2D([], [], color="#555555", ls="none", marker=m, ms=3.8, label=s) for s, m in SHAPES]
fig.legend(handles=keys, ncol=5, frameon=False, fontsize=6.8, loc="lower center", handlelength=1.6, columnspacing=.9, handletextpad=.35, borderpad=0)
fig.tight_layout(pad=.4, w_pad=.8, rect=(0, .13, 1, 1))
fig.savefig(os.path.join(HERE, "fig2_scaling.pdf"), metadata={"CreationDate": None}); fig.savefig(os.path.join(HERE, "fig2_scaling.png"), dpi=300)
