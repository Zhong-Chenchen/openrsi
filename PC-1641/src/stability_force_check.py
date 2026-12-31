"""Independent check of the low-frequency force cancellation."""
import argparse
import json
import math
from pathlib import Path

from stability import base_profile, norm2


def nonlinear(w):
    out = {}
    for p, wp in w.items():
        p2 = norm2(p)
        for q, wq in w.items():
            k = p[0] + q[0], p[1] + q[1]
            coeff = (p[1]*q[0] - p[0]*q[1]) / p2
            out[k] = out.get(k, 0j) + coeff*wp*wq
    return {k: v for k, v in out.items() if abs(v) > 1e-12}


def check(n, moving):
    w = base_profile(n, 1, 1, moving)
    c = (1, math.sqrt(2)) if moving else (0., 0.)
    nu = n**-4
    N = nonlinear(w)
    force = {}
    for k in set(w) | set(N):
        k2 = norm2(k)
        value = -1j*(c[0]*k[0] + c[1]*k[1])*w.get(k, 0j) - N.get(k, 0j)
        value += (nu*k2 + (1-nu)*(k2 == 1))*w.get(k, 0j)
        if abs(value) > 1e-12:
            force[k] = value
    threshold = (n-4)**2
    low = {k: v for k, v in force.items() if norm2(k) < threshold}
    return dict(n=n, moving=moving, force_modes=len(force), nonlinear_modes=len(N),
                max_low_abs=max((abs(v) for k,v in low.items()), default=0.),
                low_modes_above_tolerance=len(low),
                min_force_radius=min((norm2(k)**.5 for k in force), default=0.),
                max_force_radius=max((norm2(k)**.5 for k in force), default=0.),
                low_examples=[dict(k=k, abs=abs(v)) for k,v in sorted(low.items())[:8]])


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--n',nargs='+',type=int,default=[16,32])
    p.add_argument('--output',type=Path,default=Path('results/stability_force_check.json'))
    a=p.parse_args()
    out={'cases':[check(n,m) for n in a.n for m in (False,True)]}
    a.output.write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out,indent=2))


if __name__=='__main__':
    main()
