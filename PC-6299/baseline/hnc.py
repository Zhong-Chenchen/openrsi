#!/usr/bin/env python3
"""Classical 2D 1/r OCP HNC: finite Fourier--Bessel transform.

Units: a=1, n=1/pi, beta*v=Gamma/r.  Independent of external data.
Run with BLAS threads capped.  No quantum or bridge claims.
"""
import argparse, json, time, warnings
from pathlib import Path
import numpy as np
from scipy import special, optimize, interpolate, integrate

class Hankel:
    def __init__(self, N, R):
        z = special.jn_zeros(0, N+1)
        self.R, self.z, self.zmax = R, z[:-1], z[-1]
        self.r, self.k = R*self.z/self.zmax, self.z/R
        self.weight = 1/special.j1(self.z)**2
        self.mat = special.j0(np.outer(self.z,self.z)/self.zmax)
    def forward(self, f):
        return (4*np.pi*self.R**2/self.zmax**2)*(self.mat @ (f*self.weight))
    def inverse(self, f):
        return (self.mat @ (f*self.weight))/(np.pi*self.R**2)

class HNC:
    def __init__(self, ht, coupling, alpha):
        self.t, self.G, self.alpha = ht, coupling, alpha
        r,k = ht.r, ht.k
        # Long-range beta*v_L = Gamma erf(alpha*r)/r
        # F[erf(alpha*r)/r] = (2*pi/k)*erfc(k/(2*alpha)).
        self.us = coupling*special.erfc(alpha*r)/r
        self.ul_k = 2*np.pi*coupling*special.erfc(k/(2*alpha))/k
        self.n = 1/np.pi
        self.calls = 0
    def calc(self, gamma, reject=False):
        y = np.clip(-self.us+gamma, -745, 100)
        cshort = np.expm1(y)-gamma
        cshort_k = self.t.forward(cshort)
        c_k = cshort_k-self.ul_k
        den = 1-self.n*c_k
        if np.any(den <= 0):
            # Maintain a finite residual if an unconstrained solver hits a pole;
            # converged states are explicitly required to have den>0.
            if reject: raise ValueError('OZ denominator nonpositive')
            den = np.where(den <= 1e-8, 1e-8, den)
        h_k = c_k/den
        new_gamma = self.t.inverse(h_k-cshort_k)
        self.calls += 1
        return new_gamma-gamma
    def result(self, gamma):
        residual=self.calc(gamma,True)
        cshort=np.expm1(np.clip(-self.us+gamma,-745,100))-gamma
        ck=self.t.forward(cshort)-self.ul_k
        sk=1/(1-self.n*ck)
        h=self.t.inverse((sk-1)/self.n)
        g=np.exp(np.clip(-self.us+gamma,-745,100))
        r=self.t.r
        # u_ex/(N kT) = Gamma * integral_0^infinity h(r) dr,
        # n=1/pi and neutralizing background already subtracted.
        # Using h=g-1 includes the hard-correlation hole down to zero.
        energy=self.G*np.trapezoid(np.r_[-1,g-1],np.r_[0,r])
        return dict(g=g, h=h, sk=sk, gamma=gamma, cshort=cshort,
                    max_residual=float(np.max(np.abs(residual))),
                    max_oz_consistency=float(np.max(np.abs(h-(g-1)))),
                    min_sk=float(np.min(sk)), energy=float(energy))

def solve(ht, G, alpha=1.0, init=None, maxiter=3500, tol=1e-9):
    model=HNC(ht,G,alpha)
    initial=np.zeros(ht.r.size) if init is None else init
    t0=time.time()
    # Anderson-accelerated Picard; alpha is the initial mixing coefficient.
    with warnings.catch_warnings():
        warnings.filterwarnings('ignore', category=RuntimeWarning)
        sol=optimize.root(model.calc, initial, method='anderson',
                          options={'maxiter':maxiter,'fatol':tol,
                                   'jac_options':{'alpha':0.05,'M':12,'w0':0.01},
                                   'line_search':None})
    result=model.result(sol.x)
    result.update(G=G, alpha=alpha,N=len(ht.r),R=ht.R,calls=model.calls,
                  success=bool(sol.success), solver_message=str(sol.message),
                  seconds=time.time()-t0)
    return result

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--N', type=int,default=1024)
    p.add_argument('--R', type=float,default=40.)
    p.add_argument('--alpha', type=float,default=1.)
    p.add_argument('--states',type=float,nargs='+',default=[1,10,36,90])
    p.add_argument('--tol',type=float,default=1e-9)
    p.add_argument('--maxiter',type=int,default=3500)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args(); a.out.mkdir(exist_ok=True,parents=True)
    ht=Hankel(a.N,a.R); prev=None; oldG=None
    for G in a.states:
        guess=None if prev is None else prev*G/oldG
        ans=solve(ht,G,a.alpha,guess,a.maxiter,a.tol)
        meta={k:v for k,v in ans.items() if np.isscalar(v)}
        print(json.dumps(meta),flush=True)
        np.savez_compressed(a.out/f'G{G:g}.npz',r=ht.r,k=ht.k,
                            **{k:v for k,v in ans.items() if isinstance(v,np.ndarray)},
                            metadata=json.dumps(meta))
        if not ans['success'] or ans['max_residual']>a.tol*2 or ans['min_sk']<=0:
            raise RuntimeError('HNC solver not converged; stopping continuation')
        prev,oldG=ans['gamma'],G
if __name__=='__main__':main()
