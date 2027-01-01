"""Finite-sample upper envelope on the fast component of two detected tails.

The contrast is conditional on counts, before looking at spacings. The
exponential scale is in detector seconds. See submission/gaps.md for the
confidence-set argument and the assumptions behind each analysis window.
"""
import argparse
from fractions import Fraction
import json
from math import exp, expm1, log
from pathlib import Path

import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq, minimize_scalar

from gap_scan import data, DETECTORS, product_cdf


STARTS = (1.5, 2., 2.5, 3., 4., 6.)
SCALES = (1., 2., 3.5, 5., 10., 20.)


def observation(times, start, given_last):
    rows = []
    for detector in DETECTORS:
        events = [t / 1000 for t in times[detector] if start < t/1000 <= 13.]
        stop = 13.
        if given_last and detector == "KII":
            stop = events.pop()
        assert events and start < events[0] < stop
        rows.append(dict(detector=detector, n=len(events), first=events[0],
                         duration=stop-start, wait=events[0]-start, stop=stop))
    return rows


def scores(rows, tau):
    counts, log_uniform, attenuation = [], 0., []
    for row in rows:
        width, wait, n = row["duration"], row["wait"], row["n"]
        flat = (width-wait)/width
        tail = exp(-wait/tau) * expm1(-(width-wait)/tau) / expm1(-width/tau)
        assert 0 < tail < flat
        counts.append(n)
        log_uniform += n * log(flat)
        attenuation.append(1 - tail/flat)
    return np.array(counts, dtype=float), log_uniform, np.array(attenuation)


def independent_bound(weights, loss, budget):
    # Eliminate r_B. Optimize a bounded scalar function of r_K, also checking
    # both endpoints and the corner where the Baksan constraint saturates.
    w1, w2 = weights
    k1, k2 = loss
    upper = min(1., -expm1(-budget/w1)/k1)
    corner = -expm1(-(budget + w2*log(1-k2))/w1)/k1

    def mean_fraction(r1):
        available = budget + w1*log(1-k1*r1)
        r2 = np.clip(-expm1(-available/w2)/k2, 0., 1.)
        return (w1*r1+w2*r2)/(w1+w2)

    optimum = minimize_scalar(lambda r: -mean_fraction(r), bounds=(0., upper),
                              method="bounded", options={"xatol":1e-14})
    assert optimum.success
    points = (0., upper, float(np.clip(corner, 0., upper)), float(optimum.x))
    return max(float(mean_fraction(r)) for r in points)


def scan_cutoff(a, b):
    """5% critical product for every pair of local cut times."""
    def cdf(z):
        if z == 0:
            return 0.
        def integrand(x):
            return a * (1-x)**(a-1) * (1-(1-z/x)**b)
        partial, _ = quad(integrand, z, 1., epsabs=1e-13, epsrel=1e-13)
        return 1-(1-z)**a + partial
    threshold = brentq(lambda z:cdf(z)-.05, 0., .05, xtol=1e-16)
    exact = product_cdf(Fraction(threshold), a, b)
    assert abs(exact["p"]-.05) < 1e-12
    return threshold


def upper_bound(rows, tau, cutoff):
    n, base, loss = scores(rows, tau)
    critical = log(cutoff)
    budget = base-critical
    if budget < 0:
        return dict(empty=True, maximum=None)
    def allocation(level):
        return np.clip(1/loss-level, 0., 1.)
    def excess(level):
        return -float(n @ np.log1p(-loss*allocation(level)))-budget
    level = 0. if excess(0.) <= 0 else brentq(excess, 0., float(max(1/loss)), xtol=1e-14)
    r = allocation(level)
    upper = float(n @ r / n.sum())
    alt = independent_bound(n, loss, budget)
    assert abs(upper-alt) < 1e-8
    assert excess(level) < 1e-10
    joint = float(base + n @ np.log1p(-loss*r))
    if upper < 1-1e-12:
        assert abs(joint-critical) < 2e-10
    null = float(base + n @ np.log1p(-loss))
    return dict(empty=False, maximum=upper, independent_maximum=alt,
                fractions=dict(zip(DETECTORS, r.tolist())), level=level,
                reference_if_all_fast=exp(null)*(1-null))


def run():
    times = data()
    analyses = []
    cutoffs = []
    fixed = brentq(lambda z: z*(1-log(z))-.05, 1.e-12, 1., xtol=1e-16)
    six = brentq(lambda z: z*(1-log(z))-.05/len(STARTS), 1.e-12, 1., xtol=1e-16)
    for given_last in (False, True):
        a = len(times["KII"])-1-int(given_last)
        b = len(times["Baksan"])-1
        scan = scan_cutoff(a, b)
        cutoffs.append(dict(condition_last_KII=given_last, sizes=[a,b],
                            fixed=fixed, six=six, all_pairs=scan))
        for start in STARTS:
            rows = observation(times, start, given_last)
            records = []
            for tau in SCALES:
                records.append(dict(tau_s=tau, pointwise=upper_bound(rows, tau, fixed),
                                    simultaneous_six_starts=upper_bound(rows, tau, six),
                                    arbitrary_starts=upper_bound(rows, tau, scan)))
            analyses.append(dict(start_s=start, condition_last_KII=given_last,
                                 observations=rows, bounds=records))
    return dict(confidence=.95, starts=STARTS, scales=SCALES, cutoffs=cutoffs, analyses=analyses)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    assert __debug__
    results = run()
    args.output.write_text(json.dumps(results, indent=2)+"\n")
    for trial in results["analyses"]:
        print("KII last conditioned", trial["condition_last_KII"], "start", trial["start_s"])
        for row in trial["bounds"]:
            print("  tau", row["tau_s"], "pointwise", row["pointwise"]["maximum"],
                  "six starts", row["simultaneous_six_starts"]["maximum"],
                  "any starts", row["arbitrary_starts"]["maximum"])
