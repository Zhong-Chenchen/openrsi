"""Transfer the unsmeared Super-K IBD proxy to the five 1987 marks.

See submission/fallback.md for the assumptions about the plotted interaction
rate, and the exact Poisson rank scan conditional on a given search window.
"""
import csv
from collections import defaultdict
from dataclasses import dataclass
import json
from math import exp, expm1, log, prod
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.special import gammainc, gammaincc, gammaincinv, ndtr

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import joint_likelihood as jl

NAMES = ("kamiokande", "baksan")
MASS = (2.14, .280)
RATES = (.187, .0345)
RES = (.60, .72)
EMAX = (.932, .8)
SUBDIVISIONS = 100
SCENARIOS = ("midpoint", "normalized", "envelope")


@dataclass
class Template:
    name: str
    bins: np.ndarray
    total: float
    unit: float


def models():
    by_key = defaultdict(list)
    with (ROOT/"data/akaho_rates.csv").open() as stream:
        for r in csv.DictReader(stream):
            label = "_".join([r["mass_solar"], r["ordering"], r["mdot_milli_solar_per_s"]])
            by_key[label].append(r)
    assert len(by_key) == 14
    result = []
    for label, rows in by_key.items():
        assert [int(r["bin_low_MeV"]) for r in rows] == list(range(70))
        q = np.array([float(r["bin_per_s"]) for r in rows])
        total = float(rows[0]["total_per_s"])
        assert .03 < 1-q.sum()/total < .047
        result.append(Template(label, q, total, float(rows[0]["per_plot_unit"])))
    return result


def observations(start):
    events = []
    for name in NAMES:
        tab = jl.RAW_EVENTS[name]
        observed = sorted(y+.05 for t, y in zip(tab["times"], tab["energies"]) if start <= t <= 13.)
        assert observed
        events.append(np.array(observed))
    return events


def background(d, observed):
    # Normalize the analytic energy shapes to the independently quoted total rates.
    high = np.inf if d == 0 else 50.
    def density(y):
        return float(jl.bkg_density(NAMES[d], y))
    area = quad(density, 0., high, epsabs=1.e-12, epsrel=1.e-11)[0]
    return np.array([quad(density, 0., y, epsabs=1.e-12)[0]/area for y in observed])


def nominal(template, d, y, normalize):
    """Both figures are already weighted by the interaction cross section."""
    e = np.maximum(.511, np.arange(70)+.5-jl.Q)
    weights = template.bins * (jl.kami_eff(e) if d == 0 else jl.baksan_eff(e))
    assert not np.any(weights[:2])
    if normalize:
        weights = weights * (template.total/template.bins.sum())
    soft = ndtr((y[:, None]-e)/(RES[d]*np.sqrt(e))) @ weights
    return float(weights.sum()), soft, soft/weights.sum()


def subcells(d, y):
    # For a cell [l,h], efficiency increases and P(Y<=y | e) decreases.
    nu = np.linspace(0., 70., 70*SUBDIVISIONS+1)
    e = np.maximum(.511, nu-jl.Q)
    eff = jl.kami_eff(e) if d == 0 else jl.baksan_eff(e)
    eff[nu < jl.Q+.511] = 0
    low = eff[:-1].reshape(70, -1)
    high = eff[1:].reshape(70, -1)
    upper_cdf = ndtr((y[:, None]-e)/(RES[d]*np.sqrt(e)))
    return low, high, upper_cdf[:, :-1].reshape(len(y), 70, -1), upper_cdf[:, -1]


def envelope(template, d, cells):
    """Lower mass in each bin, arbitrary placement of all remaining rate."""
    low, high, cdf, tail = cells
    # A full plotting unit on each bin and 0.1/s on the independent Fig. 9 rate.
    q = np.maximum(0., template.bins-template.unit-1.e-8)
    spare = template.total+.10000001-q.sum()
    assert spare > 0
    total = q @ high[:, -1]+spare*EMAX[d]
    soft, conditional = [], []
    for prob, end in zip(cdf, tail):
        def signed_bound(p):
            gap = prob-p
            upper = np.where(gap > 0, high, low)*gap
            remainder = max(0., upper.max(), EMAX[d]*(end-p))
            return float(q @ upper.max(axis=1) + spare*remainder)
        soft.append(signed_bound(0.))
        root = brentq(signed_bound, 0., 1., xtol=1.e-13)
        assert signed_bound(root+1.e-10) < 0
        conditional.append(min(1., root+1.e-10))
    return float(total), np.array(soft), np.array(conditional)


def energy_tails(cdf):
    logs = -np.cumsum(np.log(np.sort(cdf)[::-1]))
    return gammaincc(np.arange(1, len(cdf)+1), logs).tolist()


def crossing(total, score):
    """Probability of any rank crossing under a unit Poisson process on [0,total]."""
    assert 0 < score <= 1 and total > 0
    alive = np.ones(1)
    previous, hit, j = 0., 0., 0
    while previous < total:
        j += 1
        edge = min(float(gammaincinv(j, score)), total)
        assert previous < edge and j <= 500
        delta = edge-previous
        need = j-np.arange(len(alive))
        hit += float(alive @ gammainc(need, delta))
        increments = np.cumprod(np.r_[exp(-delta), delta/np.arange(1, j)])
        alive = np.convolve(alive, increments)[:j]
        previous = edge
    assert abs(hit+alive.sum()-1.) < 2.e-12
    return hit


def capped_product(p, cap):
    z, top = prod(p), prod(cap)
    assert 0 < z <= top+1.e-12
    return z*(1+log(top/z))


def count_test(signal, marks, bkg, duration, scale=1., rates=RATES, unknown_shape=False):
    """Test an upper envelope on soft counts, including the two backgrounds."""
    details = []
    for d, (total, soft) in enumerate(signal):
        eff = scale*MASS[d]/32.5*(10./50.)**2
        mu = duration*(total*eff+rates[d])
        bg = 1. if unknown_shape else bkg[d]
        cum = duration*(soft*eff+rates[d]*bg)
        assert np.all(np.diff(cum) >= 0) and cum[-1] <= mu+1.e-12
        ranks = np.arange(1, len(marks[d])+1)
        local = gammainc(ranks, cum)
        details.append(dict(total_mean=mu, soft_counts=cum.tolist(), unscanned=local.tolist(),
                            fixed_tail_cap=float(gammainc(len(ranks), mu)),
                            crossing=crossing(mu, float(min(local))), any_cap=-expm1(-mu)))
    fixed = capped_product([x["unscanned"][-1] for x in details],
                           [x["fixed_tail_cap"] for x in details])
    scan = capped_product([x["crossing"] for x in details], [x["any_cap"] for x in details])
    return dict(detectors=details, fixed_last_rank=fixed, all_ranks=scan)


def analyze(templates, mode, start=7., energy_scale=1.):
    marks = observations(start)
    bkg = [background(i, y) for i, y in enumerate(marks)]
    scaled = [y*energy_scale for y in marks]
    cells = [subcells(i, y) for i, y in enumerate(scaled)]
    duration = 13.-start
    fits = {}
    for t in templates:
        per_detector = []
        for d in (0, 1):
            if mode == "envelope":
                estimates = envelope(t, d, cells[d])
            else:
                estimates = nominal(t, d, scaled[d], mode == "normalized")
            per_detector.append(estimates)
        fits[t.name] = per_detector

    def combine(fit):
        signal = [(mu, s) for mu, s, _ in fit]
        cdf = np.concatenate([p for _, _, p in fit])
        return dict(cdf=cdf.tolist(), label_tails=energy_tails(cdf),
                    joint=count_test(signal, marks, bkg, duration))

    groups = {}
    for label in ("normal", "inverted", "any"):
        choices = [x for name, x in fits.items() if label == "any" or label in name]
        # Allow a different maximizing template for each detector, energy and total.
        upper = [(max(x[d][0] for x in choices), np.max([x[d][1] for x in choices], axis=0),
                  np.max([x[d][2] for x in choices], axis=0)) for d in (0, 1)]
        groups[label] = combine(upper)
        if label == "any":
            signal = [(mu, s) for mu, s, _ in upper]
            groups[label]["unknown_background"] = count_test(signal, marks, bkg, duration, unknown_shape=True)
            groups[label]["outer_baksan"] = count_test(signal, marks, bkg, duration, rates=(.187, .1055))
            groups[label]["no_signal"] = count_test(signal, marks, bkg, duration, scale=0.)
            def scaled_test(factor):
                return count_test(signal, marks, bkg, duration, scale=factor)["all_ranks"]
            if scaled_test(0.) < .05:
                groups[label]["first_scale_at_05"] = brentq(lambda x: scaled_test(x)-.05, 0., 20.)
    return dict(start=start, duration=duration, signal_threshold_multiplier=energy_scale,
                marks=[x.tolist() for x in marks], groups=groups,
                templates={name: combine(fit) for name, fit in fits.items()})


def main(path):
    templates = models()
    cases = {key:analyze(templates, key) for key in SCENARIOS}
    for start in [6., 8., 9.]:
        cases[f"envelope_start_{int(start)}"] = analyze(templates, "envelope", start)
    for gain in (1.05, 1.10):
        cases[f"envelope_gain_{gain}"] = analyze(templates, "envelope", energy_scale=gain)
    for key, case in cases.items():
        group = case["groups"]["any"]
        print(key, "fixed", group["joint"]["fixed_last_rank"], "scan", group["joint"]["all_ranks"],
              "unknown background shape", group["unknown_background"]["all_ranks"],
              "scale at .05", group.get("first_scale_at_05"))
    path.write_text(json.dumps(cases, indent=2, sort_keys=True)+"\n")


if __name__ == "__main__":
    assert __debug__
    main(Path(sys.argv[1]))
