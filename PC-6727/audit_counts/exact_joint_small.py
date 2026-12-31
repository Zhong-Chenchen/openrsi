"""Exact small-state enumeration of the two-layer joint law.

The enumeration is a software check.  It uses four synthetic locations and
enumerates every binary mask and every positive mark up to K.  No empirical
Brazil value is generated or interpreted.
"""
from __future__ import annotations

import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from counts import Layer, SpatialCounts, margins, ordered_neighbors  # noqa: E402


def main():
    rng = np.random.default_rng(6727605)
    n = 4
    x = np.array([500., 700., 900., 1200.])
    coords = np.array([[-23., -46.], [-22., -47.], [-20., -44.], [-18., -48.]])
    y_reference = np.array([1., 2., 4., 8.])
    model = SpatialCounts(x, y_reference, coords)
    p = np.array([0.0, 1.05, 0.7, 0.15, 8.0, 12.0, math.log(10000.)])
    log0, _, _, _ = margins(model.t, np.zeros(n), p)
    q = np.exp(log0)
    theta_status, theta_mark, log_range = p[4], p[5], p[6]
    status_weights = model.status.weights(log_range)
    status_total = 0.0
    joint_total = 0.0
    kmax = 20
    for mask in itertools.product((False, True), repeat=n):
        positive = np.array(mask, dtype=bool)
        prior_lo = np.where(positive, q, 0.)
        prior_mass = np.where(positive, 1. - q, q)
        p_zero = q * model.status.multiplier(theta_status, status_weights,
                                             prior_lo, prior_mass, np.zeros(n), q)
        p_pos = (1. - q) * model.status.multiplier(theta_status, status_weights,
                                                   prior_lo, prior_mass, q, 1. - q)
        status_prob = float(np.prod(np.where(positive, p_pos, p_zero)))
        status_total += status_prob
        idx = np.flatnonzero(positive)
        if len(idx) == 0:
            joint_total += status_prob
            continue
        amount = Layer(*ordered_neighbors(model.xyz[idx], k=8))
        amount_weights = amount.weights(log_range)
        t = model.t[idx]
        lower_by_k = []
        mass_by_k = []
        for k in range(1, kmax + 1):
            _, _, lower, mass = margins(t, np.full(len(idx), k), p)
            lower_by_k.append(lower)
            mass_by_k.append(mass)
        for marks in itertools.product(range(kmax + 1), repeat=len(idx)):
            # product(range) includes zero as a sentinel for an omitted state.
            # It is excluded below, keeping all positive mark cells explicit.
            if any(mark == 0 for mark in marks):
                continue
            mark_index = np.array(marks) - 1
            prior_lo = np.array([lower_by_k[j][i] for i, j in enumerate(mark_index)])
            prior_mass = np.array([mass_by_k[j][i] for i, j in enumerate(mark_index)])
            target_lo = prior_lo.copy()
            target_mass = prior_mass.copy()
            factors = amount.multiplier(theta_mark, amount_weights, prior_lo, prior_mass,
                                        target_lo, target_mass)
            mark_prob = float(np.prod(target_mass * factors))
            joint_total += status_prob * mark_prob
    out = {
        "n": n,
        "kmax": kmax,
        "status_mask_total": status_total,
        "joint_truncated_total": joint_total,
        "status_abs_error": abs(status_total - 1.),
        "joint_deficit": 1. - joint_total,
        "note": "joint deficit is only the omitted positive-count tail, not a data discrepancy",
    }
    path = ROOT / "audit_counts" / "exact_joint_small.json"
    path.write_text(json.dumps(out, indent=2) + "\n")
    with (ROOT / "audit_counts" / "log.md").open("a") as handle:
        handle.write("2026-12-30T04:16:00Z UTC | GPT-6.1 Terra ultra | exact small-state enumeration\n")
        handle.write(f"Enumerated all binary masks and positive mark cells through K={kmax} for n={n}; status total and truncated joint total are in exact_joint_small.json. Synthetic software check only.\n")


if __name__ == "__main__":
    main()
