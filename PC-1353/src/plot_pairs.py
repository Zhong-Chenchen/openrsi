"""Plot the 15 paired layouts, keeping the two sampling grids distinct."""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from review_pairs import ROOT, DATA, BLOCKS, MODES, PLACEMENTS, SEEDS, read

result = json.loads((ROOT / "check_output.txt").read_text())
blocks = read(BLOCKS)
fig, axes = plt.subplots(1, 2, figsize=(10.8, 4.8))
fig.subplots_adjust(left=.09, right=.985, top=.79, bottom=.21, wspace=.27)
fig.suptitle("Mobility near off-lattice pins", x=.09, y=.98, ha="left",
             fontsize=16, fontweight="bold", color="#162e45")
fig.text(.09, .872, "15 matched pin maps   •   Γ = 85.47   •   lag = 16 Brownian times   •   7 pins / 1,400 particles",
         color="#435267", fontsize=10)


def panel(ax, title, labels, groups, summaries, color):
    ax.set_title(title, loc="left", fontsize=11, weight="bold", pad=10)
    ax.axhline(0, color="#495967", linewidth=.9, linestyle="--")
    ax.grid(axis="y", color="#dce2e8", linewidth=.65)
    ax.set_axisbelow(True)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(length=0, pad=7, labelsize=9)
    ax.set_xticks(range(len(labels)), labels)
    ax.set_xlim(-.35, len(labels) - .65)
    for values in np.array(groups).T:
        ax.plot(range(len(labels)), values, color="#788d9f", lw=.75, alpha=.48,
                marker="o", markersize=3, markeredgewidth=0)
    for i, row in enumerate(summaries):
        val = row["mean"]
        err = [[val - row["t_low"]], [row["t_high"] - val]]
        ax.errorbar(i, val, yerr=err, color=color, fmt="o", markersize=6, capsize=4, lw=2)


def paired(mode, seed):
    contrasts = []
    for placement in PLACEMENTS:
        rows = [r for r in blocks if r["mode"] == mode and int(r["seed"]) == seed
                and r["placement"] == placement]
        def pooled(band):
            return sum(float(r[band+"_sum"]) for r in rows) / sum(int(r[band+"_n"]) for r in rows)
        contrasts.append(pooled("near") - pooled("far"))
    return contrasts[0] - contrasts[1]


primary = read(DATA / "series-summary/primary.csv")
summary = read(DATA / "series-summary/primary_summary.csv")
groups, estimates = [], []
for name in ("lattice", "offsite"):
    group = sorted((r for r in primary if r["stage"] == "0" and r["start"] == name),
                   key=lambda r: int(r["seed"]))
    groups.append([float(r["excess"]) for r in group])
    row, = [r for r in summary if r["stage"] == "0" and r["start"] == name and r["metric"] == "excess"]
    estimates.append({k: float(row[k]) for k in ("mean", "t_low", "t_high")})
panel(axes[0], "Near − far MSD  ·  240 origins", ["Lattice", "Offsite"], groups, estimates, "#126d77")
axes[0].set_ylabel("MSD contrast in squared particle radii", fontsize=10)
panel(axes[1], "Offsite − lattice contrast  ·  16 restarts",
      ["Open", "Fixed 5–7\ncount", "Fixed total\n|6 − degree|", "Frozen\ngraph"],
      [[paired(mode, s) for s in SEEDS] for mode in MODES],
      [result["branches"]["paired"][mode] for mode in MODES], "#ac4929")
fig.text(.09, .036, "Each gray line follows one pin map. Colored points show equal-map means with 95% t intervals.",
         fontsize=9, color="#435267")
fig.savefig(DATA / "paired-trajectory/contrasts.png", dpi=180)
