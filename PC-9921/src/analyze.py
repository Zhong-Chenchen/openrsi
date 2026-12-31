#!/usr/bin/env python3
"""Reproduce the cubic baseline and test CESM pre-collapse fluctuations."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/tmp/pc9921-matplotlib")

import h5py
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq


ROOT = Path(__file__).resolve().parents[1]
TRAIN = (451, 900)
TEST = [(1001, 1200), (1201, 1400), (1401, 1600)]


def parameters(fold, recovery, state_fold, state_recovery):
    width = fold - recovery
    beta = (27 * width**2 / 16) ** (1 / 3)
    scale = (width / 4) ** (1 / 3)
    a1 = 2 * scale / (state_recovery - state_fold)
    a0 = -scale * (state_recovery + state_fold) / (state_recovery - state_fold)
    mu0 = -(fold + recovery) / 2
    return beta, a0, a1, mu0


def roots(force, pars):
    beta, a0, a1, mu0 = pars
    raw = np.roots([-1, 0, beta, mu0 + force])
    real = np.real(raw[np.abs(np.imag(raw)) < 1e-7])
    real.sort()
    return (real - a0) / a1


def rates(forcing, pars):
    beta, a0, a1, _ = pars
    # The lower cubic-coordinate branch is the high-AMOC stable branch.
    state = np.array([roots(float(f), pars)[0] for f in forcing])
    coordinate = a0 + a1 * state
    return 3 * coordinate**2 - beta, state


def detrend(y):
    n = y.shape[-1]
    u = np.arange(n, dtype=float)
    u -= u.mean()
    mean = y.mean(axis=-1, keepdims=True)
    slope = np.sum((y - mean) * u, axis=-1, keepdims=True) / np.sum(u * u)
    return y - mean - slope * u


def statistics(y):
    y = detrend(np.asarray(y))
    total = np.sum(y * y, axis=-1)
    variance = total / y.shape[-1]
    rho = [np.sum(y[..., :-lag] * y[..., lag:], axis=-1) / total for lag in (1, 2, 5)]
    return np.stack([variance, *rho, rho[2] - rho[1]], axis=-1)


def load_series():
    with h5py.File(ROOT / "data/AMOC_hysteresis_4400.nc") as f:
        time, data = f["time"][:], f["Transport"][:]
    with h5py.File(ROOT / "data/AMOC_transport_depth_0-1000m.nc") as f:
        first_half = f["Transport"][:]
    assert np.array_equal(time, np.arange(1, 4401))
    difference = float(np.max(np.abs(data[:2200] - first_half)))
    assert difference < 1e-6
    return data, difference


def fit(data, pars):
    start, end = TRAIN
    residual = detrend(data[start - 1:end])
    train_stats = statistics(data[start - 1:end])
    # t -> t+1, with years used as recorded in the NetCDF file.
    t = np.arange(start, end)
    lambdas, _ = rates(t * 0.0003, pars)
    target = float(train_stats[1])
    inertia = brentq(lambda c: np.mean(np.exp(-lambdas / c)) - target, 0.01, 100)
    phi = np.exp(-lambdas / inertia)
    eta = residual[1:] - phi * residual[:-1]
    rate = lambdas / inertia
    factor = -np.expm1(-2 * rate) / (2 * rate)
    sigma = float(np.sqrt(np.mean(eta**2 / factor)))

    # The observed residual innovations fit a causal annual AR(10) process.
    order = 10
    design = np.stack([eta[order-k-1:len(eta)-k-1] for k in range(order)], axis=1)
    coefficients = np.linalg.lstsq(design, eta[order:], rcond=None)[0]
    innovation_sd = float(np.sqrt(np.mean((eta[order:] - design @ coefficients)**2)))
    characteristic = np.r_[1.0, -coefficients]
    max_root = float(np.max(np.abs(np.roots(characteristic))))
    assert max_root < 1
    return inertia, sigma, coefficients, innovation_sd, train_stats, max_root


def paper_baseline():
    pars = parameters(2.3, 0.4, 8.4, 10.85)
    beta, a0, a1, mu0 = pars
    initial = float(roots(0, pars)[0])
    fold_residual = -(a0 + a1 * 8.4)**3 + beta * (a0 + a1 * 8.4) + mu0 + 2.3
    return_residual = -(a0 + a1 * 10.85)**3 + beta * (a0 + a1 * 10.85) + mu0 + 0.4
    assert abs(initial - 7.06) < 0.01
    assert max(abs(fold_residual), abs(return_residual)) < 1e-12

    # Fig. 2: cp=50, fixed forcing, 15 years, Euler step of 0.1 year.
    initial_x = 8.0
    forcing = 2.0
    def drift(x):
        z = a0 + a1 * x
        return (-z**3 + beta * z + mu0 + forcing) / 50
    explicit = initial_x
    for _ in range(150):
        explicit += 0.1 * drift(explicit)
    exact = solve_ivp(lambda t, y: [drift(y[0])], (0, 15), [initial_x],
                      rtol=1e-11, atol=1e-12).y[0, -1]
    return {"beta": beta, "a0": a0, "a1": a1, "mu0": mu0,
            "X_PI": initial, "fold_residual": float(fold_residual),
            "return_residual": float(return_residual),
            "fig2_example_initial_X": initial_x, "fig2_example_forcing": forcing,
            "euler_end_X": float(explicit), "ivp_end_X": float(exact)}


def simulate(pars, inertia, sigma, coefficients, innovation_sd, n, seed, dt):
    beta, a0, a1, mu0 = pars
    rng = np.random.default_rng(seed)
    first, last = TRAIN[0], TEST[-1][1]
    years = np.arange(first, last)
    lambdas, equilibria = rates(years * 0.0003, pars)
    phi = np.exp(-lambdas / inertia)
    step_count = int(round(1 / dt))
    if abs(dt * step_count - 1) > 1e-10:
        raise ValueError("dt must divide one year")
    y_white = np.zeros(n)
    y_color = np.zeros(n)
    full = np.full(n, equilibria[0])
    history = np.zeros((len(coefficients), n))
    alive = np.ones(n, dtype=bool)
    samples = {kind: np.empty((n, last - TEST[0][0] + 1), dtype=np.float32)
               for kind in ("white_linear", "colored_linear", "white_nonlinear")}
    training = {kind: np.empty((n, TRAIN[1] - TRAIN[0] + 1), dtype=np.float32)
                for kind in samples}
    training["white_linear"][:, 0] = y_white
    training["colored_linear"][:, 0] = y_color
    training["white_nonlinear"][:, 0] = full
    survives = np.empty((n, len(TEST)), dtype=bool)
    first_escape = np.full(n, 0, dtype=int)
    test_ends = {end: index for index, (_, end) in enumerate(TEST)}
    for index, year in enumerate(years):
        rate = lambdas[index] / inertia
        q = sigma * np.sqrt(-np.expm1(-2 * rate) / (2 * rate))
        y_white = phi[index] * y_white + q * rng.standard_normal(n)
        eta = coefficients @ history + innovation_sd * rng.standard_normal(n)
        history[1:] = history[:-1].copy()
        history[0] = eta
        y_color = phi[index] * y_color + eta

        for substep in range(step_count):
            f = 0.0003 * (year + substep * dt)
            z = a0 + a1 * full
            drift = (-z**3 + beta * z + mu0 + f) / (a1 * inertia)
            full += drift * dt + sigma * np.sqrt(dt) * rng.standard_normal(n)
        candidates = roots((year + 1) * 0.0003, pars)
        if len(candidates) == 3:
            newly_escaped = alive & (full <= candidates[1])
            first_escape[newly_escaped] = year + 1
            alive &= ~newly_escaped
        output_year = year + 1
        if output_year <= TRAIN[1]:
            pos = output_year - TRAIN[0]
            training["white_linear"][:, pos] = y_white
            training["colored_linear"][:, pos] = y_color
            training["white_nonlinear"][:, pos] = full
        if output_year >= TEST[0][0]:
            pos = output_year - TEST[0][0]
            samples["white_linear"][:, pos] = y_white
            samples["colored_linear"][:, pos] = y_color
            samples["white_nonlinear"][:, pos] = full
        if output_year in test_ends:
            survives[:, test_ends[output_year]] = alive
    return samples, training, survives, first_escape


def distribution(samples, training, survives, first_escape, observed):
    quantiles = [0.025, 0.5, 0.975]
    result = {}
    for kind, values in samples.items():
        matrices = []
        for start, end in TEST:
            segment = values[:, start - TEST[0][0]:end - TEST[0][0] + 1]
            matrices.append(statistics(segment))
        series = np.stack(matrices, axis=1)
        # Keep all stochastic paths, including those that escaped their basin.
        # Survival counts are reported separately.
        value = np.mean(series[:, :, 4], axis=1)
        obs = float(np.mean(observed[:, 4]))
        result[kind] = {
            "eligible": len(series),
            "training_quantiles": np.quantile(statistics(training[kind]), quantiles, axis=0).tolist(),
            "window_quantiles": np.quantile(series, quantiles, axis=0).tolist(),
            "aggregate_D_quantiles": np.quantile(value, quantiles).tolist(),
            "aggregate_D_mean": float(np.mean(value)),
            "mc_upper_tail_p": float((1 + np.sum(value >= obs)) / (len(value) + 1)),
        }
        if kind == "white_nonlinear":
            conditional = []
            for i in range(len(TEST)):
                survivor_stats = series[survives[:, i], i, :]
                conditional.append(np.quantile(survivor_stats, quantiles, axis=0).tolist()
                                   if len(survivor_stats) else None)
            result[kind]["window_quantiles_given_survival_to_window_end"] = conditional
    result["survivors_by_window_end"] = np.sum(survives, axis=0).tolist()
    escaped = first_escape[first_escape > 0]
    result["escaped_by_1600"] = len(escaped)
    result["first_escape_year_quantiles"] = (np.quantile(escaped, quantiles).tolist()
                                              if len(escaped) else None)
    return result


def plot(results, filename):
    fig, axes = plt.subplots(2, 2, figsize=(10, 7), constrained_layout=True)
    years = np.arange(1, 4401)
    data = np.asarray(results["series"])
    axes[0, 0].plot(years, data, color="#244b70", lw=0.7)
    axes[0, 0].axvspan(451, 900, color="#95b8cc", alpha=.4, label="Noise fit")
    axes[0, 0].axvspan(1001, 1600, color="#e9b576", alpha=.35, label="Held-out blocks")
    axes[0, 0].set(xlabel="CESM model year", ylabel="AMOC (Sv)")
    axes[0, 0].legend(frameon=False)
    x = np.arange(3)
    obs = np.asarray(results["observed_blocks"])
    colors = {"white_nonlinear": "#cb6541", "colored_linear": "#578b68"}
    labels = {"white_nonlinear": "White-noise cubic", "colored_linear": "Colored-noise tangent"}
    for ax, col, ylabel in zip(axes.flat[1:], [0, 1, 4], ["Variance (Sv²)", "Lag-1 correlation", "Lag-5 minus lag-2 correlation"]):
        for kind in colors:
            q = np.array(results["simulations"][kind]["window_quantiles"])
            ax.plot(x, q[1, :, col], color=colors[kind], lw=1.3, label=labels[kind])
            ax.fill_between(x, q[0, :, col], q[2, :, col], color=colors[kind], alpha=.16)
        ax.plot(x, obs[:, col], "o-", color="black", label="CESM")
        ax.set(xticks=x, xticklabels=["1001–1200", "1201–1400", "1401–1600"], ylabel=ylabel)
        ax.tick_params(axis="x", labelrotation=15)
    axes[1, 1].legend(fontsize=8, frameon=False)
    fig.savefig(filename, dpi=160)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--replicates", type=int, default=5000)
    parser.add_argument("--seed", type=int, default=9921)
    parser.add_argument("--dt", type=float, default=0.2)
    parser.add_argument("--name", default="results")
    args = parser.parse_args()
    data, discrepancy = load_series()
    # Fixed choices reflecting published collapse/recovery onsets, not identified
    # static folds. End-point states are retrospective 50/40-year means.
    state_fold = float(data[1700:1750].mean())
    state_recovery = float(data[4050:4090].mean())
    pars = parameters(.525, .093, state_fold, state_recovery)
    inertia, sigma, coefficients, innovation_sd, train_stats, max_root = fit(data, pars)
    observed = np.stack([statistics(data[start - 1:end]) for start, end in TEST])
    samples, training, survivors, first_escape = simulate(
        pars, inertia, sigma, coefficients, innovation_sd, args.replicates, args.seed, args.dt)
    simulation_results = distribution(samples, training, survivors, first_escape, observed)
    forcing = np.array([.0003 * np.mean([start, end]) for start, end in [TRAIN, *TEST]])
    _, mean_prediction = rates(forcing, pars)
    actual_means = [float(data[start - 1:end].mean()) for start, end in [TRAIN, *TEST]]
    result = {
        "arguments": vars(args), "baseline": paper_baseline(),
        "source_series_max_difference": discrepancy,
        "calibration": {"fold_forcing": .525, "recovery_forcing": .093,
                        "state_fold": state_fold, "state_recovery": state_recovery,
                        "beta": pars[0], "a0": pars[1], "a1": pars[2], "mu0": pars[3],
                        "inertia_prime": inertia, "sigma_X_per_sqrt_year": sigma,
                        "colored_innovation_ar10": coefficients.tolist(),
                        "colored_innovation_sd": innovation_sd, "colored_max_root": max_root,
                        "train_statistics": train_stats.tolist()},
        "columns": ["variance", "r1", "r2", "r5", "r5_minus_r2"],
        "observed_blocks": observed.tolist(),
        "observed_aggregate_D": float(np.mean(observed[:, 4])),
        "branch_comparison": {"forcing": forcing.tolist(), "observed_mean": actual_means,
                              "cubic_equilibrium": mean_prediction.tolist()},
        "simulations": simulation_results, "series": data.tolist(),
    }
    output = ROOT / "results" / (args.name + ".json")
    output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    plot(result, ROOT / "results" / (args.name + ".png"))
    concise = {k: v for k, v in result.items() if k != "series"}
    print(json.dumps(concise, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
