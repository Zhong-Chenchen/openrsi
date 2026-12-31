"""Independent tail/annual-average audit; no use of reversibility.py."""
from pathlib import Path
import json
import math

import h5py
import numpy as np
from scipy.integrate import quad
from numpy.lib.stride_tricks import sliding_window_view
import verify_alarms

ROOT = Path(__file__).resolve().parents[1]
BRANCHES = ("0600", "1500", "1550")
DRAWS = 9999
SEED = 99212027


def changes(x):
    # Scalar arithmetic, using the common start-year set for both increments.
    return np.array([((float(x[i+2])-float(x[i]))**2 -
                      (float(x[i+5])-float(x[i]))**2)/2
                     for i in range(len(x)-5)])


def bootstrap(z, length, rng):
    # Explicit indexed blocks, unlike the saved cumulative-sum implementation.
    n = len(z)
    k = math.ceil(n/length)
    start = rng.integers(0, n, size=(DRAWS, k))
    indices = (start[:, :, None] + np.arange(length)[None, None, :]) % n
    return z[indices.reshape(DRAWS, -1)[:, :n]].mean(axis=1)


def annual_average_check():
    # For a single spectral mode C(t)=exp(-rate*abs(t)), numerically integrate
    # the uniform-within-year covariance and check its exact lag ratio.
    cases = []
    for rate in (0.03, .3, 2.):
        def avg(h):
            return quad(lambda u: quad(lambda v: math.exp(-rate*abs(h+v-u)),
                                       0, 1, epsabs=1e-12)[0],
                        0, 1, epsabs=1e-12)[0]
        c2, c5 = avg(2), avg(5)
        assert abs(c5/c2-math.exp(-3*rate)) < 1e-11
        assert c5 < c2
        cases.append(dict(rate=rate, C2=c2, C5=c5, ratio=c5/c2))
    return cases


def main():
    records = {}
    for b in BRANCHES:
        with h5py.File(ROOT / "data" / ("branch_"+b+".nc")) as f:
            years, x = f["time"][:].astype(int), f["Transport"][:]
        records[b] = (years, x)
    old = json.loads((ROOT/"results/reversibility.json").read_text())
    for b in BRANCHES:
        got = changes(records[b][1][-300:]).mean()
        np.testing.assert_allclose(got, old["tails"]["300"]["estimate_Sv2"][b], atol=1e-13)
    rng = np.random.default_rng(SEED)
    tails = {}
    for n, blocks in ((100, (5, 10, 20, 25, 50)), (300, (20,))):
        z = {b:changes(records[b][1][-n:]) for b in BRANCHES}
        point = {b:float(z[b].mean()) for b in BRANCHES}
        point["mean"] = float(np.mean(list(point.values())))
        intervals = {}
        for length in blocks:
            draws = {b:bootstrap(z[b], length, rng) for b in BRANCHES}
            draws["mean"] = np.stack(list(draws.values())).mean(axis=0)
            intervals[str(length)] = {b:np.quantile(v, [.025,.975]).tolist()
                                      for b,v in draws.items()}
        tails[str(n)] = dict(point_Sv2=point, intervals_Sv2=intervals,
                             years={b:records[b][0][-n:].tolist()[::n-1] for b in BRANCHES})
        print("tail", n, "points", point)
        for length, ci in intervals.items():
            print("block",length,"mean percentile CI",ci["mean"])

    # Audit the final 100 monitored years without discarding the lookback.
    # The saved 500-year analysis contains the required trailing history.
    primary = json.loads((ROOT/"results/alarms.json").read_text())[0]
    _, _, training = verify_alarms.audit_scores("AMOC_hysteresis_4400", 50)
    thresholds = np.percentile(training, 95, axis=0)
    names = verify_alarms.METHODS
    alarm_tail = {}
    for b in BRANCHES:
        key = "branch_"+b
        year, x, score = verify_alarms.audit_scores(key, 50)
        lower = int(year[-100])
        dates = year[49:]
        above = score > thresholds
        independent = sliding_window_view(above, 5, axis=0).all(axis=2)
        years_flag = dates[4:]
        alarm_tail[b] = {}
        for j, name in enumerate(names):
            audit = years_flag[independent[:, j] & (years_flag >= lower)].tolist()
            saved = [t for t in primary["runs"][key]["scores"][name]["flagged"] if t>=lower]
            assert audit == saved
            alarm_tail[b][name] = dict(count=len(audit), flagged=audit)
        print("fixed branch", b, "final100", lower, int(year[-1]),
              {name:alarm_tail[b][name]["count"] for name in names})
    out = dict(seed=SEED, draws=DRAWS, tails=tails, annual_average_modes=annual_average_check(),
               final100_alarms=alarm_tail)
    (ROOT/"results/tail-audit.json").write_text(json.dumps(out, indent=2)+"\n")
    print("PASS independent scalar contrast, independent indexed bootstrap, annual-average quadrature and every last-100 alarm date")


if __name__ == "__main__":
    main()
