"""Parametric simulation with complete refits and geographic-tree PIT scores."""
import argparse
import csv
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
from scipy import special, stats

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT/'scripts'))
from audit_americas import brazil
from counts import margins, rectangle, residual_stats
from fit import Model, Tree


def levels(tree):
    if tree.n == 0:
        return []
    depth = np.zeros(tree.n, int)
    for node, parent in zip(tree.children, tree.ancestors):
        depth[node] = depth[parent] + 1
    return [np.flatnonzero(depth == i) for i in range(int(depth.max())+1)]


def inverse_frank_interval(theta, random, lower, mass):
    """Sample a Frank copula U given that the other U is in an interval."""
    if theta == 0:
        return random
    denominator = -np.expm1(-theta)
    upper = lower + mass
    a_upper = -np.expm1(-theta*upper)/denominator
    one_minus_a_upper = np.exp(-theta*upper)*(-np.expm1(-theta*(1-upper)))/denominator
    delta_a = np.exp(-theta*lower)*(-np.expm1(-theta*mass))/denominator
    scaled = np.expm1(theta*mass*random)/delta_a
    value = -(np.log1p(-scaled*one_minus_a_upper)-np.log1p(scaled*a_upper))/theta
    if np.any((value < -1e-12) | (value > 1+1e-12) | ~np.isfinite(value)):
        raise ArithmeticError('Frank interval inverse out of range')
    return np.clip(value, 0., np.nextafter(1., 0.))


def simulate(template, p, rng):
    logmu = p[0]+p[1]*template.t
    logr = p[2]+p[3]*template.t
    r = np.exp(logr)
    logp0 = -r*np.logaddexp(0.,logmu-logr)
    p0 = np.exp(logp0)
    active = np.zeros(template.n,dtype=bool)
    for nodes in levels(template.status_tree):
        if nodes[0] == 0:
            q0 = p0[nodes]
        else:
            parent = template.status_tree.parent[nodes]
            parentlo = np.where(active[parent],p0[parent],0.)
            parentmass = np.where(active[parent],-np.expm1(logp0[parent]),p0[parent])
            q0 = p0[nodes]*rectangle(p[4],np.zeros(len(nodes)),p0[nodes],parentlo,parentmass)
        active[nodes] = rng.random(len(nodes)) >= q0
    y = np.zeros(template.n, dtype=float)
    indices = np.flatnonzero(active)
    tree = Tree(template.xyz[indices])
    lo = np.zeros(len(indices))
    mass = np.zeros(len(indices))
    count = np.zeros(len(indices))
    rmark = r[indices]
    logodds = (logmu-logr)[indices]
    p0mark = p0[indices]
    qmark = -np.expm1(logp0[indices])
    for nodes in levels(tree):
        random = rng.random(len(nodes))
        if nodes[0] != 0:
            parent = tree.parent[nodes]
            random = inverse_frank_interval(p[5],random,lo[parent],mass[parent])
        nb_u = np.minimum(p0mark[nodes]+qmark[nodes]*random, np.nextafter(1.,0.))
        count[nodes] = stats.nbinom.ppf(nb_u,rmark[nodes],special.expit(-logodds[nodes]))
        if np.any(count[nodes] < 1) or np.any(~np.isfinite(count[nodes])):
            raise ArithmeticError('Invalid simulated positive count')
        k = count[nodes]
        rr = rmark[nodes]
        lower = 1 - special.betainc(k,rr,special.expit(logodds[nodes]))/qmark[nodes]
        lower[k == 1] = 0.
        logmass = (special.gammaln(k+rr)-special.gammaln(rr)-special.gammaln(k+1)
                   +logp0[indices[nodes]]-k*np.logaddexp(0.,-logodds[nodes])
                   -np.log(qmark[nodes]))
        mass[nodes] = np.exp(logmass)
        lo[nodes] = np.clip(lower,0.,np.maximum(0.,1.-mass[nodes]))
    y[indices] = count
    model = Model.__new__(Model)
    model.__dict__.update(template.__dict__)
    model.y = y
    model.positive = active
    model.mark_tree = tree
    return model


def score(model,p,rng):
    left,width,_,_ = model.likelihood(p,intervals=True)
    u = left+rng.random(model.n)*width
    z = stats.norm.ppf(np.clip(u,np.finfo(float).tiny,1-np.finfo(float).eps))
    return residual_stats(model.x,model.xyz,z)


def check_inverse():
    import mpmath as mp
    mp.mp.dps = 60
    rng = np.random.default_rng(6727799)
    maxerr = 0.
    for _ in range(300):
        theta = float(rng.uniform(.1,8.))
        lo = float(rng.uniform(0.,.98))
        width = float(rng.uniform(.001,1.-lo))
        z = float(rng.uniform(1e-5,1-1e-5))
        sampled = float(inverse_frank_interval(theta,np.array([z]),np.array([lo]),np.array([width]))[0])
        t,a,w,u = map(mp.mpf,(theta,lo,width,sampled))
        def cdf(x,y):
            return -mp.log1p(mp.expm1(-t*x)*mp.expm1(-t*y)/mp.expm1(-t))/t
        value = (cdf(u,a+w)-cdf(u,a))/w
        maxerr = max(maxerr,abs(float(value)-z))
    return maxerr


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--count',type=int,default=199)
    parser.add_argument('--label',default='calibration')
    parser.add_argument('--resume',action='store_true')
    args = parser.parse_args()
    result = json.loads((OUT/'results.json').read_text())
    p = np.array(result['spatial']['params'])
    data,_ = brazil()
    observed = Model(data['key'],data['pop'],data['aids'],data['coordinates'])
    obs = score(observed,p,np.random.default_rng(6727702))
    inversion_error = check_inverse()
    if inversion_error > 1e-10:
        raise ArithmeticError(('inversion verification failed',inversion_error))
    csvpath = OUT/f'{args.label}_draws.csv'
    rows = []
    if args.resume and csvpath.exists():
        with csvpath.open(newline='') as f:
            for row in csv.DictReader(f):
                for field in ('k3','signed_I16','squared_I16'):
                    row[field] = float(row[field])
                rows.append(row)
    with csvpath.open('a' if rows else 'w',newline='') as f:
        fields = ['draw','seed','n_positive','sum_y','k3','signed_I16','squared_I16',
                  'beta_fit','fit_loglik','fit_success','fit_evaluations','seconds']
        writer = csv.DictWriter(f,fieldnames=fields)
        if not rows:
            writer.writeheader()
        for i in range(len(rows),args.count):
            start = time.perf_counter()
            seed = 6727800+i
            rng = np.random.default_rng(seed)
            generated = simulate(observed,p,rng)
            try:
                fit, runs = generated.fit([p])
            except RuntimeError as error:
                print(f'draw {i} first-start failure: {error}', file=sys.stderr, flush=True)
                alternate = p.copy()
                alternate[2] -= .3
                alternate[3] += .1
                alternate[4:] *= .7
                fit, runs = generated.fit([alternate, p + np.array([.05,0.,.2,-.1,.4,.4])])
            pfit = np.array(fit['params'])
            diag = score(generated,pfit,rng)
            row = {'draw':i,'seed':seed,'n_positive':int(generated.positive.sum()),
                   'sum_y':int(generated.y.sum()), 'k3':float(diag['k3']),
                   'signed_I16':float(diag['signed_I16']),'squared_I16':float(diag['squared_I16']),
                   'beta_fit':float(pfit[1]),'fit_loglik':fit['loglik'],
                   'fit_success':fit['success'],'fit_evaluations':fit['evaluations'],
                   'seconds':time.perf_counter()-start}
            writer.writerow(row)
            f.flush()
            rows.append(row)
            print(json.dumps(row),flush=True)
    calibration = {}
    for name in ('k3','signed_I16','squared_I16'):
        threshold = float(obs[name])
        if name == 'k3':
            exceeding = sum(r[name] >= threshold for r in rows)
        else:
            # Two-sided around the exchangeable-score reference of -1/(n-1).
            center = -1/(observed.n-1)
            exceeding = sum(abs(r[name]-center)>=abs(threshold-center) for r in rows)
        calibration[name] = {'observed':threshold,'exceedances':exceeding,
                             'draws':args.count,'add_one_p':(exceeding+1)/(args.count+1)}
    summary = {'seed_observed':6727702,'simulation_seed_first':6727800,
               'inverse_check_max_abs_error_300_cases':inversion_error,
               'refit_count':args.count,'calibration':calibration}
    (OUT/f'{args.label}_summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False)+'\n')
    print(json.dumps(summary,indent=2,allow_nan=False))

if __name__ == '__main__':
    main()
