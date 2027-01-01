"""Sharp conditional gap tests for nonincreasing detected Poisson rates.

Read the detector CSV directly. All times in the score are integer milliseconds.
Use rational products and a finite polynomial integral, then compare a second
quadrature and simulations of the order statistics. See submission/gaps.md.
"""
import argparse
import csv
from decimal import Decimal, localcontext
from fractions import Fraction
import json
from math import comb, sqrt
from pathlib import Path

import numpy as np
from scipy.integrate import quad


ROOT = Path(__file__).resolve().parents[1]
DETECTORS = ("KII", "Baksan")
SEED = 127920102
REPLICATES = 1_000_000
BATCH = 20_000


def data():
    with (ROOT / "data/events.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    return {d: [int(Decimal(r["time_s"]) * 1000) for r in rows
                if r["detector"] == d and 0 <= Decimal(r["time_s"]) <= 13]
            for d in DETECTORS}


def product_cdf(z, a, b):
    """CDF of a product of two independent sample minima, sizes a and b."""
    assert 0 < z < 1 and a >= 1 and b >= 1
    # Complement integral a (1-x)^(a-1) (1-z/x)^b over z < x < 1.
    constant = Fraction(0)
    log_coefficient = Fraction(0)
    for i in range(a):
        for j in range(b + 1):
            factor = a * comb(a - 1, i) * comb(b, j) * (-1)**(i + j) * z**j
            power = i - j + 1
            if power == 0:
                log_coefficient += factor
            else:
                constant += factor * (1 - z**power) / power
    with localcontext() as ctx:
        ctx.prec = 65
        def dec(q):
            return Decimal(q.numerator) / Decimal(q.denominator)
        value = dec(1 - constant) + dec(log_coefficient) * dec(z).ln()
    # Independently integrate the unexpanded conditional survival function.
    cut = float(z)
    integral, error = quad(lambda x: a * (1-x)**(a-1) * (1-cut/x)**b,
                           cut, 1, epsabs=2e-13, epsrel=2e-13, limit=150)
    assert error < 1e-11 and abs(float(value) - (1-integral)) < 2e-12
    return dict(p=float(value), constant=str(1-constant),
                coefficient_of_log_z=str(log_coefficient), quadrature=1-integral)


def score(times, stop, ranks):
    n = len(times) - 1
    assert times == sorted(set(times)) and times[-1] < stop
    candidates = {}
    for rank in ranks:
        assert 1 <= rank <= n
        left, right = times[n-rank:n-rank+2]
        residual = Fraction(stop-right, stop-left)
        candidates[rank] = residual**rank
    best = min(candidates, key=candidates.get)
    i = n - best
    return candidates[best], dict(start_ms=times[0], stop_ms=stop, n=n,
                                 tested_suffix_sizes=list(ranks),
                                 observed_scores={str(k):float(v) for k,v in candidates.items()},
                                 minimizing_suffix_size=best, gap_ms=times[i:i+2])


def test_case(times, suffix, mode, anchor=None):
    scores, records = [], {}
    for det, k in zip(DETECTORS, suffix):
        t = times[det]
        end = 13000
        if mode == "condition_last" or (mode == "KII_end" and det == "KII"):
            t, end, k = t[:-1], t[-1], k-1
        if anchor is not None:
            t = [anchor] + [s for s in t if s > anchor]
            k = len(t)-1
        ranks = list(range(1, len(t))) if mode == "scan" else [k]
        p, rec = score(t, end, ranks)
        scores.append(p)
        records[det] = rec
    z = scores[0] * scores[1]
    a, b = [len(rec["tested_suffix_sizes"]) for rec in records.values()]
    return dict(detectors=records, z=str(z), observed_product=float(z),
                reference=product_cdf(z, a, b))


def simulate(cases):
    # Uniform event times under the sharp constant-rate null. Generate and sort
    # the event lists instead of drawing the theoretically independent scores.
    # A common quantile coupling checks the direction for declining intensities.
    rng = np.random.default_rng(SEED)
    totals = {k:0 for k in cases}
    for _ in range(REPLICATES // BATCH):
        draws = {}
        for label, case in cases.items():
            joint = np.ones(BATCH)
            for det, rec in case["detectors"].items():
                n = rec["n"]
                key = (det, n)
                if key not in draws:
                    x = np.sort(rng.random((BATCH, n)), axis=1)
                    survival = np.column_stack((np.ones(BATCH), 1-x))
                    rank = np.arange(n, 0, -1)
                    values = (survival[:, 1:] / survival[:, :-1])**rank
                    # Nonincreasing intensity proportional to (1-t) on [0,1].
                    curved = np.sqrt(survival)
                    declining = (curved[:, 1:] / curved[:, :-1])**rank
                    assert np.all(declining >= values - 2e-14)
                    draws[key] = values
                cols = [n-k for k in rec["tested_suffix_sizes"]]
                joint *= np.min(draws[key][:, cols], axis=1)
            totals[label] += int(np.sum(joint <= case["observed_product"]))
    for label, hits in totals.items():
        p = cases[label]["reference"]["p"]
        residual = (hits - REPLICATES*p) / sqrt(REPLICATES*p*(1-p))
        assert abs(residual) < 5
        cases[label]["simulation"] = dict(hits=hits, p=hits/REPLICATES, z=residual)


def run():
    times = data()
    assert [len(times[d]) for d in DETECTORS] == [12, 5]
    suffix = (3, 2)
    cases = {
        "fixed_suffix_3_2":test_case(times, suffix, "fixed"),
        "all_suffix_pairs":test_case(times, suffix, "scan"),
        "fixed_start_2s":test_case(times, suffix, "fixed", anchor=2000),
        "condition_last_event_fixed_gap":test_case(times, suffix, "condition_last"),
        "condition_last_KII_fixed_gap":test_case(times, suffix, "KII_end"),
    }
    simulate(cases)
    return dict(seed=SEED, replicates=REPLICATES, batch=BATCH, cases=cases)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    assert __debug__ and REPLICATES % BATCH == 0
    results = run()
    args.output.write_text(json.dumps(results, indent=2)+"\n")
    for key, case in results["cases"].items():
        print(key, "minimum product", case["observed_product"],
              "sharp p", case["reference"]["p"], "MC", case["simulation"])
