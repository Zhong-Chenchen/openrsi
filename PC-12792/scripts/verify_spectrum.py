"""Independent quadrature, exhaustive subset tests and rejection-sampled marks."""
from itertools import combinations
import json
from math import exp, log, sqrt
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import quad_vec
from scipy.special import ndtr
from scipy.stats import chi2


SEED = 127920103
DRAWS = 250_000
OBSERVED = np.array([8.6, 13., 8.9, 17., 20.1])
SIGMA = np.array([.60, .60, .60, .72, .72])
MODES = {"printed": OBSERVED, "rounded": OBSERVED+.05,
         "up_5_percent": 1.05*(OBSERVED+.05), "up_10_percent": 1.10*(OBSERVED+.05)}
ALPHAS = np.linspace(2., 3., 101)


def integrate(mean):
    """Integrate the original positive density over the entire physical support."""
    thresholds = np.array(list(MODES.values()))

    def kernel(e):
        nu = e+1.293
        beta = -.07056 + .02018*log(nu) - .001953*log(nu)**3
        area = e*sqrt(e**2-.511**2) * nu**beta
        kam = .932/sqrt(1+(34/((e-3)*(e-4)))**2) if e > 4 else 0.
        bak = .8*(1-exp(-(e/10.17)**9))
        response = ndtr((thresholds-e)/(SIGMA*sqrt(e)))
        y = np.vstack((np.ones(5), response)) * np.array([kam]*3+[bak]*2)
        spectrum = (nu/mean)**ALPHAS * np.exp(-(1+ALPHAS)*nu/mean)
        return area*y[:, :, None]*spectrum

    result, error = quad_vec(kernel, .511, np.inf, points=[4., 10., 20., 50., 100.],
                             norm="max", epsrel=2.e-11, epsabs=1.e-11)
    assert np.all(result[0] > 0) and error < 1.e-6
    return result[1:]/result[0], float(error)


def brute_force(tails):
    # Enumerate all 31 nonempty label subsets and apply a chi-square reference.
    raw = []
    for k in range(1, 6):
        smallest = min(-2*sum(log(u) for u in subset) for subset in combinations(tails, k))
        raw.append(float(chi2.sf(smallest, 2*k)))
    return raw


def direct_draws(rng, mean, alpha, is_kam):
    # Exact acceptance-rejection in real arithmetic. Proposal absorbs E_nu^2
    # from the cross section. Use the original IBD recoil multiplier in the ratio.
    batches = []
    accepted = 0
    while accepted < DRAWS:
        nu = rng.gamma(alpha+3, mean/(alpha+1), 65536)
        nu = nu[nu > .511+1.293]
        e = nu-1.293
        if is_kam:
            efficiency = np.zeros_like(e)
            t = e[e > 4.]
            efficiency[e > 4.] = .932 / np.hypot(1., 34/((t-3)*(t-4)))
        else:
            efficiency = -.8*np.expm1(-(e/10.17)**9)
        beta = -.07056 + .02018*np.log(nu) - .001953*np.log(nu)**3
        accept = efficiency*(e/nu)*np.sqrt((e/nu)**2-(.511/nu)**2)*nu**beta
        assert np.all((0 <= accept) & (accept <= 1))
        chosen = e[rng.random(len(e)) <= accept]
        accepted += len(chosen)
        batches.append(chosen)
    true = np.concatenate(batches)[:DRAWS]
    return rng.normal(true, (.60 if is_kam else .72)*np.sqrt(true))


def verify(report):
    rng = np.random.default_rng(SEED)
    direct, rows = [], []
    for mean_str, scenarios in sorted(report["by_mean"].items(), key=lambda x: int(x[0])):
        mean = int(mean_str)
        cdf, error = integrate(mean)
        for index, mode in enumerate(MODES):
            checked = scenarios[mode]
            upper = np.array(checked["cdf_upper"], dtype=float)
            exact_grid = np.max(cdf[index], axis=1)
            slack = upper/exact_grid-1
            assert np.all(slack > 0) and np.max(slack) < .04
            raw = brute_force(upper)
            np.testing.assert_allclose(checked_float(checked["p_upper"]), raw, rtol=0, atol=3.e-11)
            closed = np.maximum.accumulate(raw[::-1])[::-1]
            np.testing.assert_allclose(checked_float(checked["fixed_mean_stepdown"]), closed,
                                       rtol=0, atol=3.e-11)
            rows.append(dict(mean=mean, scenario=mode, grid_cdf=exact_grid.tolist(),
                             grid_p=brute_force(exact_grid), error_estimate=error,
                             largest_relative_slack=float(max(slack))))
        if mean in (14, 17, 20):
            for index in (0, 37, 100):
                for is_kam, column in ((True, range(3)), (False, range(3, 5))):
                    sample = direct_draws(rng, mean, ALPHAS[index], is_kam)
                    for i in column:
                        count = int(np.sum(sample <= OBSERVED[i]+.05))
                        p = cdf[1, i, index]
                        z = (count-DRAWS*p)/sqrt(DRAWS*p*(1-p))
                        assert abs(z) < 5.
                        direct.append(dict(mean=mean, alpha=float(ALPHAS[index]), mark_index=i,
                                           count=count, expected_p=float(p), z=float(z)))
    assert len(rows) == 48 and len(direct) == 45
    print("PASS 24,240 CDF comparisons, 48 sets of 31 subsets, maximum relative slack",
          max(x["largest_relative_slack"] for x in rows))
    print("PASS 18 simulated samples of", DRAWS, "marks, largest absolute z",
          max(abs(x["z"]) for x in direct))
    return dict(seed=SEED, draws_per_sample=DRAWS, checks=rows, simulated=direct)


def checked_float(items):
    return np.array(items, dtype=float)


if __name__ == "__main__":
    assert __debug__
    source = json.loads(Path(sys.argv[1]).read_text())
    result = verify(source)
    Path(sys.argv[2]).write_text(json.dumps(result, indent=2, sort_keys=True)+"\n")
