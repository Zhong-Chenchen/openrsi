"""Independent arithmetic, order, and rounded-interval checks for the fit."""
import json
import sys
from pathlib import Path

import mpmath as mp
import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'scripts'))
from audit_americas import brazil
from counts import margins, rectangle
from fit import Model
from rounded_reference import log_interval_normal


def verify_count_mean(m,p):
    order = np.argsort(m.x)
    selected = order[np.linspace(0,len(order)-1,7,dtype=int)]
    rows = []
    for idx in selected:
        mu = float(np.exp(p[0]+p[1]*m.t[idx]))
        r = float(np.exp(p[2]+p[3]*m.t[idx]))
        prob = r/(r+mu)
        cap = int(stats.nbinom.ppf(1.-1e-12,r,prob))
        k = np.arange(1,cap+1)
        pmf = stats.nbinom.pmf(k,r,prob)
        zero = float(stats.nbinom.pmf(0,r,prob))
        tailprob = float(stats.nbinom.sf(cap,r,prob))
        tailmean = mu*float(stats.nbinom.sf(cap-1,r+1,prob))
        mass = zero+float(pmf.sum())+tailprob
        totalmean = float(k@pmf)+tailmean
        rows.append({'population':float(m.x[idx]),'cap':cap,'mu':mu,
                     'tail_probability':tailprob,'mass_error':abs(mass-1.),
                     'mean_relative_error':abs(totalmean/mu-1.)})
    return rows


def verify_rounded(data):
    mp.mp.dps = 80
    saved = json.loads((OUT/'rounded_reference.json').read_text())
    selected = data['aids']>0
    x,y = data['pop'][selected],data['aids'][selected]
    t = np.log(x)-np.log(x).mean()
    ids = np.argsort(y)[np.linspace(0,len(y)-1,30,dtype=int)]
    errors = {}
    for row in saved['results']:
        family = row['family']
        c,b,h,d = row['best']['params']
        logmu = c+b*t[ids]
        if family.startswith('L'):
            sd = np.sqrt(np.logaddexp(0.,h+(d-2)*b*t[ids]))
            loc = logmu-sd**2/2
            lo = (np.log(y[ids]-.5)-loc)/sd
            hi = (np.log(y[ids]+.5)-loc)/sd
        else:
            mu = np.exp(logmu)
            sd = np.exp((h+d*b*t[ids])/2.)
            lo = (y[ids]-.5-mu)/sd
            hi = (y[ids]+.5-mu)/sd
        got = log_interval_normal(lo,hi)
        err = []
        for a,z,v in zip(lo,hi,got):
            a,z = mp.mpf(float(a)),mp.mpf(float(z))
            if a > 0:
                reference = (mp.erfc(a/mp.sqrt(2))-mp.erfc(z/mp.sqrt(2)))/2
            else:
                reference = (mp.erfc(-z/mp.sqrt(2))-mp.erfc(-a/mp.sqrt(2)))/2
            err.append(abs(float(mp.log(reference))-float(v)))
        errors[family] = {'count':len(ids),'max_abs_log_probability_error':max(err)}
    return errors


def main():
    data,_ = brazil()
    m = Model(data['key'],data['pop'],data['aids'],data['coordinates'])
    result = json.loads((OUT/'results.json').read_text())
    p = np.array(result['spatial']['params'])
    original = np.array(m.likelihood(p))
    rng = np.random.default_rng(6727722)
    errors = []
    trees_equal = []
    for _ in range(10):
        v = rng.permutation(m.n)
        other = Model(data['key'][v],data['pop'][v],data['aids'][v],data['coordinates'][v])
        errors.append(float(np.max(np.abs(np.array(other.likelihood(p))-original))))
        trees_equal.append(bool(np.array_equal(m.status_tree.parent,other.status_tree.parent)
                                and np.array_equal(m.mark_tree.parent,other.mark_tree.parent)))
    log0,_,ml,mm = margins(m.t,m.y,p)
    q0 = np.exp(log0)
    sl = np.where(m.positive,q0,0.)
    sm = np.where(m.positive,-np.expm1(log0),q0)
    c,a = m.status_tree.children,m.status_tree.ancestors
    zero = q0[c]*rectangle(p[4],np.zeros(len(c)),q0[c],sl[a],sm[a])
    pos = (1-q0[c])*rectangle(p[4],q0[c],1-q0[c],sl[a],sm[a])
    reverse_errors = []
    for tree,theta,lo,mass in ((m.status_tree,p[4],sl,sm),(m.mark_tree,p[5],ml,mm)):
        c,a = tree.children,tree.ancestors
        forward = rectangle(theta,lo[c],mass[c],lo[a],mass[a])
        reverse = rectangle(theta,lo[a],mass[a],lo[c],mass[c])
        reverse_errors.append(float(np.max(np.abs(forward-reverse))))
    out = {'row_permutations':len(errors),'max_abs_loglik_difference':max(errors),
           'all_tree_parents_identical':all(trees_equal),
           'max_status_conditional_sum_error':float(np.max(np.abs(zero+pos-1))),
           'max_edge_reversal_difference_status_and_mark':reverse_errors,
           'arithmetic_mean_checks':verify_count_mean(m,p),
           'rounded_reference_interval_checks':verify_rounded(data)}
    (OUT/'verification.json').write_text(json.dumps(out,indent=2,allow_nan=False)+'\n')
    print(json.dumps(out,indent=2,allow_nan=False))

if __name__ == '__main__':
    main()
