"""Render observed GDP, the fitted arithmetic mean and the refitted K3 distribution."""
import csv
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from metro_field import OUT, get_field

folder = OUT / "logistic_500"
model, ly = get_field(500, "logistic")
with (folder / "fit.csv").open() as f:
    fitted = next(csv.DictReader(f))
with (folder / "draws_6727403.csv").open() as f:
    draws = [float(row["k3"]) for row in csv.DictReader(f)]
audit = json.loads((folder / "verified.json").read_text())
fig, (left, right) = plt.subplots(1, 2, figsize=(10.6, 4.8))
fig.subplots_adjust(left=.097, right=.98, top=.79, bottom=.23, wspace=.3)
fig.suptitle("GDP scaling across 381 US metropolitan areas", x=.095, y=.98,
             ha="left", fontsize=16, fontweight="bold", color="#162e45")
fig.text(.095, .87, "2013   •   arithmetic conditional mean   •   tilted logistic spatial model   •   500 km range",
         color="#435267", fontsize=10)
for ax in (left, right):
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(labelsize=9)
    ax.grid(axis="y", linewidth=.65, color="#dce2e8")
    ax.set_axisbelow(True)
left.scatter(model.x, np.exp(ly), s=11, color="#126d77", linewidths=0, alpha=.61)
order = np.argsort(model.x)
mu = np.exp(float(fitted["intercept"]) + audit["beta"] * model.t)
left.plot(model.x[order], mu[order], lw=2.3, color="#b04928", label=f'Mean, β = {audit["beta"]:.3f}')
left.set(xscale="log", yscale="log", xlabel="Population", ylabel="GDP (million USD)")
left.legend(frameon=False, loc="upper left", fontsize=10)
right.hist(draws, bins=np.arange(0, max(draws) + .4, .4), color="#79acb0", edgecolor="white", lw=.5)
right.axvline(float(fitted["k3"]), color="#b04928", lw=2.3, label=f'Observed = {float(fitted["k3"]):.2f}')
right.legend(frameon=False, loc="upper right", fontsize=10)
right.set(xlabel="Innovation compatibility statistic K₃", ylabel="Refitted simulations")
right.text(.97, .79, f'Bootstrap p = {audit["calibration"]["k3"]:.4f}', transform=right.transAxes,
           ha="right", fontsize=10, color="#435267")
fig.text(.095, .035, "Each point is one metropolitan area. The histogram uses 399 draws with refitting at fixed populations and locations.",
         color="#435267", fontsize=9)
fig.savefig(folder / "metro.png", dpi=180)
