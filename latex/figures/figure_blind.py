"""Fig. 5: blind repetition vs training campaign, both against the expert."""
import sys

import matplotlib.pyplot as plt
import pandas as pd

table = sys.argv[1]  # BlindRerun/Comparison/ComparisonTable.csv (not published)
t = pd.read_csv(table)
flags = pd.read_csv(sys.argv[3], sep="\t")  # BlindRerun/phasing/flags_step2.tsv
t = t.merge(flags[["particle", "folder", "scan", "flag"]], how="left", on=["particle", "folder", "scan"])
route = t["flag"].fillna("").str.startswith(("R3b", "donor"))
t["kind"] = "standard"
t.loc[t["blind_status"] != "phased", "kind"] = "flagged"
t.loc[route, "kind"] = "route"
t = t[t["expert_final"].astype(bool) & t["bE10_dice"].notna()]
names = {"P2": "strongly\nstrained", "P4": "moderately\nstrained", "H6": "twinned"}
colors = {"P2": "#1f77b4", "P4": "#d62728", "H6": "#2ca02c"}  # as Fig. 2
fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.8), sharex=True)
x0 = 0
ticks = []
for p in ["P2", "P4", "H6"]:
    s = t[t["particle"] == p].sort_values("bE10_dice").reset_index(drop=True)
    x = x0 + s.index.values
    for ax, b, c in [(axes[0], "bE10_dice", "paper_dice"), (axes[1], "bE10_corr", "paper_corr")]:
        ax.scatter(x, s[c], s=14, color="0.7", zorder=1)
        for kind, marker, face in [("standard", "o", colors[p]), ("route", "s", colors[p]), ("flagged", "o", "none")]:
            k = (s["kind"] == kind).values
            ax.scatter(x[k], s[b][k], s=18, marker=marker, facecolors=face, edgecolors=colors[p], zorder=2)
    ticks.append((x0 + (len(s) - 1) / 2, names[p]))
    x0 += len(s) + 2
axes[0].set_ylabel("Dice coefficient")
axes[1].set_ylabel("strain correlation")
for ax, lab in zip(axes, "ab"):
    ax.set_xticks([t_[0] for t_ in ticks])
    ax.set_xticklabels([t_[1] for t_ in ticks])
    ax.set_title(lab, loc="left", fontweight="bold")
axes[0].set_ylim(0.8, 1.0)
axes[1].set_ylim(0.6, 1.0)
for marker, face, lab in [("o", "k", "blind, no flag"), ("s", "k", "blind, strained-crystal route"),
                          ("o", "none", "blind, data or quality flag")]:
    axes[1].scatter([], [], s=18, marker=marker, facecolors=face, edgecolors="k", label=lab)
axes[1].scatter([], [], s=14, color="0.7", label="training campaign")
axes[1].legend(fontsize=6.5, loc="lower right", frameon=False)
fig.tight_layout()
fig.savefig(sys.argv[2])
if len(sys.argv) > 4:
    fig.savefig(sys.argv[4], dpi=110)
