import math
import numpy as np

def h(p):
    p = min(1.0, max(0.0, float(p)))
    if p <= 0 or p >= 1:
        return 0.0
    return max(0.0, -p*math.log2(p)-(1-p)*math.log2(1-p))

def f(t):
    t = min(1.0, max(0.0, float(t)))
    return h((1+math.sqrt(max(0.0,1-t)))/2)

def alpha_w():
    x=(2-math.sqrt(2))/4
    return math.log(2)/(-math.log(h(x)))

def G(E,a):
    k=math.floor(E+1e-12)
    return k+max(0.0, E-k)**a

def scan(m,n,samples,seed):
    rng=np.random.default_rng(seed); a=alpha_w(); best=(-1,None)
    for t in range(samples):
        wa=rng.dirichlet(np.ones(m+1))
        # first m are A excitations, last is B excitation mass aggregate
        pA=float(wa[:m].sum())
        wb=rng.dirichlet(np.ones(n))*float(wa[m])
        lhs=sum(f(4*x*y)**a for x in wa[:m] for y in wb)
        E=h(pA); gap=lhs-G(E,a)
        if gap>best[0]: best=(gap,(t,pA,E,lhs,G(E,a),wa,wb))
    return best

if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser(); ap.add_argument('--m',type=int,default=2); ap.add_argument('--n',type=int,default=3); ap.add_argument('--samples',type=int,default=100000); ap.add_argument('--seed',type=int,default=91711); a=ap.parse_args()
    print('alpha',alpha_w(),'result',scan(a.m,a.n,a.samples,a.seed))

