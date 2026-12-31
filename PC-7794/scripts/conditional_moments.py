"""Analytic first two moments of the Simon conditional collision statistic."""
from collections import Counter
import json
from pathlib import Path

import numpy as np
from numba import njit
from baseline import tokens_from


@njit
def thinning(m, r):
    # E[(unselected)_p (selected)_q] / (population)_(p+q) for indexed slots.
    factor = np.zeros((5,5))
    factor[0,0] = 1.
    for p in range(1,min(4,m-r)+1):
        factor[p,0] = factor[p-1,0]*(m-r-p+1)/(m-p+1)
    for p in range(min(4,m-r)+1):
        for q in range(1,min(4-p,r)+1):
            factor[p,q] = factor[p,q-1]*(r-q+1)/(m-p-q+1)
    return factor


@njit
def analytic(discoveries, blocks, count, low, high):
    # f[p,b] = E[(N_b)_p]. The three pair tables use combined orders
    # on the diagonal. g[p,b] = E[T (N_b)_p], where T is the partial sum.
    f = np.zeros((5,count))
    f[0] = 1.
    pair11 = np.zeros((count,count))
    pair21 = np.zeros((count,count))
    pair22 = np.zeros((count,count))
    g = np.zeros((3,count))
    first = 0.
    second = 0.
    m = 0
    used = 0
    for t in range(len(discoveries)-1,-1,-1):
        b = blocks[t]
        n = discoveries[t]
        if n == 0:
            # This repeat site becomes eligible as we sweep to the left.
            for i in range(count):
                if i == b:
                    continue
                pair22[b,i] += 2*pair21[i,b]
                pair22[i,b] = pair22[b,i]
                pair21[b,i] += 2*pair11[b,i]
                pair21[i,b] += f[2,i]
                pair11[b,i] += f[1,i]
                pair11[i,b] = pair11[b,i]
            for p in range(4,0,-1):
                f[p,b] += p*f[p-1,b]
            pair11[b,b] = f[2,b]
            pair21[b,b] = f[3,b]
            pair22[b,b] = f[4,b]
            g[2,b] += 2*g[1,b]
            g[1,b] += first
            m += 1
            continue
        if n == 1:
            continue
        r = n-1
        assert 0 < r <= m
        a = thinning(m,r)
        if low <= n <= high:
            used += 1
            scale = 1./(n*(n-1))
            mean_u = a[0,2]*f[2].sum() + 2*a[0,1]*f[1,b]
            mixed = a[0,2]*g[2].sum() + 2*a[0,1]*g[1,b]
            # Square of sum_i (K_i)_2 + 2 K_b, including overlapping pairs.
            mean_square = (a[0,4]*pair22.sum() + 4*a[0,3]*f[3].sum()
                           + 2*a[0,2]*f[2].sum() + 4*a[0,3]*pair21[:,b].sum()
                           + 12*a[0,2]*f[2,b] + 4*a[0,1]*f[1,b])
            second += 2*scale*mixed + scale**2*mean_square
            first += scale*mean_u
            for i in range(count):
                g[1,i] = (a[1,0]*g[1,i] + scale*(
                    a[1,2]*pair21[:,i].sum() + 2*a[1,1]*pair11[i,b]))
                g[2,i] = (a[2,0]*g[2,i] + scale*(
                    a[2,2]*pair22[i,:].sum() + 2*a[2,1]*pair21[i,b]))
        else:
            g[1] *= a[1,0]
            g[2] *= a[2,0]
        for p in range(1,5):
            f[p] *= a[p,0]
        pair11 *= a[2,0]
        pair21 *= a[3,0]
        pair22 *= a[4,0]
        m -= r
    assert m == 0 and used > 0
    return first/used, (second-first**2)/used**2


def moments(tokens, count=20, low=10, high=100):
    counts = Counter(tokens)
    discoveries = np.zeros(len(tokens),dtype=np.int64)
    for i, word in enumerate(tokens):
        discoveries[i] = counts.pop(word,0)
    boundaries = np.arange(count+1)*len(tokens)//count
    blocks = np.repeat(np.arange(count),np.diff(boundaries))
    return analytic(discoveries,blocks,count,low,high)


def main():
    report = []
    primary = json.loads(Path("results/diagnostics.json").read_text())
    manifest = json.loads(Path("data/manifest.json").read_text())
    draws = np.load("results/null_samples.npz")
    for source, test in zip(manifest,primary["results"]):
        key = source["id"]
        assert test["id"] == key
        tokens = tokens_from(Path("data/raw")/(key+".txt"),source["sha256"])
        mu, var = moments(tokens)
        sample = draws["simon_"+key]
        q = test["q_observed"]
        assert q>mu and var>0
        z = (q-mu)/np.sqrt(var)
        delta = (sample.mean()-mu)/np.sqrt(var/len(sample))
        ratio = sample.var(ddof=1)/var
        bound = 1/(1+z*z)
        print(key,source["split"],"mean %.9g SD %.9g z %.6f Cantelli %.9g MC_mean_SE %.4f MC_var_ratio %.4f"
              % (mu,np.sqrt(var),z,bound,delta,ratio),flush=True)
        report.append(dict(id=key,split=source["split"],observed=q,mean=mu,variance=var,
                           standardized=z,cantelli_upper=bound,simulation_mean_se=delta,
                           simulation_variance_ratio=ratio))
    bounds = [r["cantelli_upper"] for r in report if r["split"]!="train"]
    print("six held-out statistics: maximum bound",max(bounds),"sum",sum(bounds))
    Path("results/conditional_moments.json").write_text(json.dumps(report,indent=2)+"\n")


if __name__=="__main__":
    main()
