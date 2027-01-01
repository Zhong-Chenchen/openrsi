"""Independent finite checks of the maximum-mark envelope, not a proof of coverage.

The count distribution below is evaluated as a Poisson sum, independently of
the recurrence in maximum_mark.last_cdf.  Random nonnegative mixtures and
within-bin placements probe the template envelopes and the optional IMB term.
"""
from math import exp, log
import json
from pathlib import Path

import numpy as np
from scipy.special import gammainc, gammaincinv, ndtr
from scipy.stats import poisson

import fallback as fb
import maximum_mark as mm


def direct_last(mu, threshold):
    n = np.arange(1, 101)
    x = np.minimum(mu, gammaincinv(n, threshold))
    terms = poisson.pmf(n, mu) * (x / mu) ** n
    # The omitted terms are bounded by P(N>100).
    assert poisson.sf(100, mu) < 1e-30
    return terms.sum()


def main():
    seed = 127920127
    rng = np.random.default_rng(seed)
    data = json.loads((fb.ROOT / "results/fallback.json").read_text())
    case = data["envelope"]
    templates = fb.models()
    lower = mm.projected_minima()
    names = [t.name for t in templates]
    env = [mm.envelope(case, lower, names, d) for d in range(2)]
    boxes = [mm.cover(e, mm.PARTS) for e in env]
    upper = mm.joint(env, mm.PARTS)
    max_cdf_error = max_violation = 0.0
    ntrials = 512
    for _ in range(ntrials):
        mix = rng.dirichlet(np.ones(len(templates))) * rng.uniform()
        es, masses = [], []
        for weight, t in zip(mix, templates):
            required = np.maximum(0., t.bins-t.unit-1e-8)
            spare = (t.total+.10000001-required.sum()) * rng.uniform()
            es.extend(np.arange(70)+rng.uniform(size=70))
            masses.extend(weight*required)
            # Include placements below the IBD threshold and above the figures.
            es.extend(rng.uniform(0., 120., 12))
            masses.extend(weight*spare*rng.dirichlet(np.ones(12)))
        nu, m = np.array(es), np.array(masses)
        e = np.maximum(.511, nu-fb.jl.Q)
        m = np.where(nu >= fb.jl.Q+.511, m, 0.)
        eff = [fb.jl.kami_eff(e), fb.jl.baksan_eff(e)]
        imb = (case["duration"] * (m @ (.86*fb.jl.imb_eff(e, -1., -1.)))
               * mm.MASS[2]/(32.5*25.))
        ps, caps, upper_ps, upper_caps, ib = [], [], [], [], []
        for d in range(2):
            scale = case["duration"]*fb.MASS[d]/(32.5*25.)
            sig = scale * (m @ eff[d])
            threshold = case["marks"][d][-1]
            cdf = ndtr((threshold-e)/(fb.RES[d]*np.sqrt(e)))
            soft = scale * (m @ (eff[d]*cdf))
            i = min(int(sig / env[d]["maximum"] * mm.PARTS), mm.PARTS-1)
            assert 0 <= sig <= env[d]["maximum"]+1e-10 and i >= 0
            b = env[d]["background"]
            mu = b+sig
            cumulative = env[d]["bsoft"]+soft
            score = gammainc(env[d]["n"], cumulative)
            p = direct_last(mu, score)
            recurrence = float(mm.last_cdf(np.array([mu]), np.array([score]))[0])
            max_cdf_error = max(max_cdf_error, abs(p-recurrence))
            bound = boxes[d]["bound"][i]
            max_violation = max(max_violation, cumulative-boxes[d]["soft"][i],
                                p-bound, boxes[d]["imb"][i]-imb)
            ps.append(p)
            caps.append(-np.expm1(-mu))
            upper_ps.append(bound)
            upper_caps.append(boxes[d]["cap"][i])
            ib.append(boxes[d]["imb"][i])
        p = np.prod(ps)
        product_tail = p*(1+log(np.prod(caps)/p))
        q = np.prod(upper_ps)
        box_tail = q*(1+log(np.prod(upper_caps)/q))
        max_violation = max(max_violation, product_tail-box_tail,
                            box_tail-upper["0.0"]["upper"],
                            box_tail*exp(-max(ib))-upper["1.0"]["upper"])
    print("seed", seed, "mixtures", ntrials, "counts summed 1..100")
    print("max |Poisson sum - recurrence|", max_cdf_error)
    print("max envelope violation", max_violation)
    print("full-overlap IMB check assumes the very same fluence and live exposure")
    assert max_cdf_error < 1e-12 and max_violation < 1e-12
    print("PASS finite independent checks; no global-coverage claim")


if __name__ == "__main__":
    main()
