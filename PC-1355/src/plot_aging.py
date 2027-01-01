"""Plot both disorder realizations and clearly label the finite histories."""
import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def read(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def main():
    rows = read("results/final-56.csv")
    fig, axes = plt.subplots(3, 1, figsize=(8.3, 8.2), sharex=True, layout="constrained")
    for protocol, prefix, linestyle in (("CP", "base-cp", "--"), ("RP", "matched-rp", "-")):
        for seed, color in ((135510, "#2676a1"), (135511, "#c35d3a")):
            name = f"{prefix}-{seed}"
            data = [r for r in rows if r["run"] == name and r["stage"] in ("high", "age")]
            data.sort(key=lambda r: (0 if r["stage"] == "high" else 1, int(r["frame"])))
            x = [(4000+500*(int(r["frame"])+1) if r["stage"] == "high"
                  else 8000+2000*(int(r["frame"])+1))/1000 for r in data]
            for ax, field in zip(axes, ("psi6", "psiT", "gb_fraction")):
                ax.plot(x, [float(r[field]) for r in data], linestyle, color=color,
                        marker=".", markersize=3, linewidth=0.9, alpha=0.9,
                        label=f"{protocol}, map {seed}")
    for ax in axes:
        ax.axvline(8, color="0.55", linewidth=0.7, linestyle=":")
        ax.grid(alpha=0.15)
    axes[0].set_ylabel(r"Global $\psi_6$")
    axes[1].set_ylabel(r"Fixed-axis $\psi_T$")
    axes[2].set_ylabel("Linked defect fraction")
    axes[2].set_xlabel("Sweeps since heating / 1,000")
    axes[0].legend(ncol=2, fontsize=8, frameon=False)
    axes[0].set_title("Finite histories for two independent pin maps per protocol")
    fig.savefig("results/aging-diagnostics.png", dpi=180)
    print("results/aging-diagnostics.png")


if __name__ == "__main__":
    main()
