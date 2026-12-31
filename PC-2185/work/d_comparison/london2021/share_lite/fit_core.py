"""Conditional destination and directed-pair fits from the London audit."""

import numpy as np
from scipy.optimize import root
from scipy.special import expit, logsumexp


def conditional_destination_fit(counts, log_distance, mask):
    """Profile origin effects as conditional multinomial normalizers."""
    n = counts.shape[0]
    origin, destination = np.where(mask)
    design = np.zeros((len(origin), n))
    present = destination < n - 1
    design[np.arange(len(origin))[present], destination[present]] = 1.0
    design[:, -1] = -log_distance[mask]
    observed = counts[mask].astype(float)
    total = observed.sum()
    locations = [np.flatnonzero(origin == i) for i in range(n)]

    def evaluate(theta):
        value = 0.0
        gradient = np.zeros(n)
        hessian = np.zeros((n, n))
        for indices in locations:
            z = design[indices]
            y = observed[indices]
            eta = z @ theta
            log_denominator = logsumexp(eta)
            probabilities = np.exp(eta - log_denominator)
            row_total = y.sum()
            mean_design = probabilities @ z
            value += row_total * log_denominator - y @ eta
            gradient += row_total * mean_design - y @ z
            hessian += row_total * ((z.T * probabilities) @ z - np.outer(mean_design, mean_design))
        return value / total, gradient / total, hessian / total

    result = root(lambda value: evaluate(value)[1], np.zeros(n),
                  jac=lambda value: evaluate(value)[2], method="hybr",
                  options={"xtol": 1e-11, "maxfev": 500})
    max_gradient = float(np.max(np.abs(evaluate(result.x)[1])))
    if max_gradient > 1e-9:
        raise RuntimeError(f"destination fit did not converge: {result.message}, {max_gradient}")
    return float(result.x[-1]), max_gradient, bool(result.success)


def conditional_pair_fit(counts, log_distance, mask):
    """Profile a separate fixed effect for each directed two-year pair."""
    n = counts.shape[1]
    origin, destination = np.where(mask)
    design = np.zeros((len(origin), 2 * n))
    design[np.arange(len(origin)), origin] = 1.0
    present = destination < n - 1
    design[np.arange(len(origin))[present], n + destination[present]] = 1.0
    design[:, -1] = -log_distance[mask]
    old = counts[0][mask].astype(float)
    new = counts[1][mask].astype(float)
    trials = old + new
    total = trials.sum()

    def evaluate(theta):
        eta = design @ theta
        probability = expit(eta)
        value = np.sum(trials * np.logaddexp(0, eta) - new * eta) / total
        gradient = design.T @ (trials * probability - new) / total
        hessian = (design.T * (trials * probability * (1 - probability))) @ design / total
        return value, gradient, hessian

    result = root(lambda value: evaluate(value)[1], np.zeros(2 * n),
                  jac=lambda value: evaluate(value)[2], method="hybr",
                  options={"xtol": 1e-11, "maxfev": 500})
    max_gradient = float(np.max(np.abs(evaluate(result.x)[1])))
    if max_gradient > 1e-9:
        raise RuntimeError(f"pair fit did not converge: {result.message}, {max_gradient}")
    return float(result.x[-1]), max_gradient, bool(result.success)
