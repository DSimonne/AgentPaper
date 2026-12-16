"""Fig. 5: blind repetition vs training campaign, both against the expert."""
import sys
import matplotlib.pyplot as plt
import pandas as pd

table = sys.argv[1]  # BlindRerun/Comparison/ComparisonTable.csv (not published)
t = pd.read_csv(table)
t = t[t["expert_final"].astype(bool) & t["bE10_dice"].notna()]
names = {"H6": "twinned", "P4": "moderately strained", "P2": "strongly strained"}
colors = {"H6": "#1b9e77", "P4": "#d95f02", "P2": "#7570b3"}
fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.8), sharex=True)
x0 = 0
for p in ["H6", "P4", "P2"]:
    s = t[t["particle"] == p].sort_values("bE10_dice").reset_index(drop=True)
    x = x0 + s.index.values
    flagged = s["blind_status"] != "phased"
    for ax, b, c in [(axes[0], "bE10_dice", "paper_dice"), (axes[1], "bE10_corr", "paper_corr")]:
        ax.scatter(x, s[c], s=14, color="0.7", zorder=1, label="training campaign" if p == "H6" else None)
        ax.scatter(x[~flagged], s[b][~flagged], s=18, color=colors[p], zorder=2, label=f"blind, {names[p]}")
        ax.scatter(x[flagged], s[b][flagged], s=18, facecolors="none", edgecolors=colors[p], zorder=2)
    x0 += len(s) + 2
axes[0].set_ylabel("Dice coefficient")
axes[1].set_ylabel("strain correlation")
for ax, lab in zip(axes, "ab"):
    ax.set_xticks([])
    ax.set_xlabel("scans, sorted within each crystal")
    ax.text(-0.15, 1.02, lab, transform=ax.transAxes, fontweight="bold")
axes[0].set_ylim(0.8, 1.0)
axes[1].set_ylim(0.6, 1.0)
axes[1].legend(fontsize=6.5, loc="lower right", frameon=False)
fig.tight_layout()
fig.savefig(sys.argv[2])
if len(sys.argv) > 3:
    fig.savefig(sys.argv[3], dpi=110)
