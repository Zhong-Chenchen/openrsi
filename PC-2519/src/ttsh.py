"""2-D Fourier-Galerkin TTSH solver with exact cubic dealiasing.

Fourier coefficients use norm='forward', and the active square is |n_i| < N/4.
All physical parameters, including box length, are dimensional in the equation.
"""
import argparse
import json
import math
import time
from pathlib import Path

import numpy as np
from scipy import fft


def phi(z, order):
    """Entire exponential phi functions; Taylor series at cancellation-prone z."""
    out = np.empty_like(z)
    small = np.abs(z) < 0.25
    v = z[small]
    series = np.zeros_like(v)
    term = np.full_like(v, 1.0 / math.factorial(order))
    for j in range(22):
        series += term
        term *= v / (order + j + 1)
    out[small] = series
    v = z[~small]
    p = np.expm1(v) / v
    if order >= 2:
        p = (p - 1.0) / v
    if order >= 3:
        p = (p - 0.5) / v
    out[~small] = p
    return out


class TTSH:
    def __init__(self, n, length, alpha, beta, lam, g0, g2, dt, workers=1):
        if n % 4 != 0:
            raise ValueError('n must be divisible by 4')
        self.n, self.length, self.alpha, self.beta = n, length, alpha, beta
        self.lam, self.g0, self.g2, self.dt, self.workers = lam, g0, g2, dt, workers
        fx = fft.fftfreq(n)[:, None] * n
        fy = fft.rfftfreq(n)[None, :] * n
        self.kx = np.broadcast_to(fx * (2*np.pi/length), (n, n//2+1))
        self.ky = np.broadcast_to(fy * (2*np.pi/length), (n, n//2+1))
        self.k2 = self.kx**2+self.ky**2
        self.k = np.sqrt(self.k2)
        self.inv_k2 = np.divide(1., self.k2, out=np.zeros_like(self.k2), where=self.k2 > 0)
        # Cubic products reach 3K; no alias can return to retained |n_i|<=K if 4K<N.
        self.mask = (np.abs(fx) < n/4) & (np.abs(fy) < n/4)
        self.weight = np.ones_like(self.k2)*2
        self.weight[:, 0] = 1
        self.weight[:, -1] = 1
        self.shell = np.floor(self.k+0.5).astype(int)
        self.nshell = int(self.shell.max())+1
        self.linear = -alpha+g0*self.k2-g2*self.k2**2
        z = dt*self.linear
        self.ex = np.exp(z)
        self.ex2 = np.exp(z/2)
        self.q = dt*phi(z/2, 1)/2
        self.f1 = dt*(phi(z, 1)-3*phi(z, 2)+4*phi(z, 3))
        self.f2 = dt*(phi(z, 2)-2*phi(z, 3))
        self.f3 = dt*(-phi(z, 2)+4*phi(z, 3))

    def forward(self, value):
        return fft.rfft2(value, axes=(-2,-1), norm='forward', workers=self.workers)

    def back(self, value):
        return fft.irfft2(value, s=(self.n,self.n), axes=(-2,-1), norm='forward', workers=self.workers)

    def project(self, h):
        dot = (self.kx*h[0]+self.ky*h[1])*self.inv_k2
        return np.stack(((h[0]-self.kx*dot)*self.mask,
                         (h[1]-self.ky*dot)*self.mask))

    def initial(self, seed):
        rng = np.random.default_rng(seed)
        h = self.project(self.forward(rng.standard_normal((2,self.n,self.n))))
        h *= (self.k>=7) & (self.k<=17)
        h *= 0.2 / np.sqrt(np.mean(np.sum(self.back(h)**2,axis=0)))
        return h

    def nonlinear(self, h, separate=False):
        vort = 1j*(self.kx*h[1]-self.ky*h[0])
        u, v, w = self.back(np.concatenate((h,vort[None]),axis=0))
        s = u*u+v*v
        # -lambda (u.grad)u = lambda (v*omega, -u*omega) - grad(lambda |u|^2/2).
        adv = np.stack((self.lam*v*w, -self.lam*u*w))
        cub = -self.beta*s*np.stack((u,v))
        if separate:
            ah, ch = self.forward(np.stack((adv,cub)))
            return self.project(ah), self.project(ch), (u,v)
        return self.project(self.forward(adv+cub))

    def step(self, h):
        a0 = self.nonlinear(h)
        a = self.ex2*h+self.q*a0
        a1 = self.nonlinear(a)
        b = self.ex2*h+self.q*a1
        a2 = self.nonlinear(b)
        c = self.ex2*a+self.q*(2*a2-a0)
        a3 = self.nonlinear(c)
        result = self.project(self.ex*h+self.f1*a0+2*self.f2*(a1+a2)+self.f3*a3)
        # The linear growth operator also grows floating-point components outside
        # the physical real, solenoidal subspace. Enforce that subspace each step.
        result[:,0,0] = result[:,0,0].real
        result[:,-1:-self.n//2:-1,0] = np.conj(result[:,1:self.n//2,0])
        return result

    def shells(self, v):
        return np.bincount(self.shell.ravel(),weights=(v*self.weight).ravel(),minlength=self.nshell)

    def measure(self,h):
        adv,cub,uv = self.nonlinear(h,separate=True)
        energy = 0.5*np.sum(np.abs(h)**2,axis=0)
        overlap = lambda a: np.real(np.sum(np.conj(h)*a,axis=0))
        e = self.shells(energy)
        ta = self.shells(overlap(adv))
        tc = self.shells(overlap(cub))
        lin = self.shells(2*self.linear*energy)
        u,v = uv
        return e,ta,tc,lin,adv, np.array([np.mean(u*u+v*v)/2,
                  -self.beta*np.mean((u*u+v*v)**2), np.sum(ta),np.sum(tc),np.sum(lin),
                  abs(h[0,0,0])**2/2+abs(h[1,0,0])**2/2])


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--n',type=int,default=384)
    p.add_argument('--length',type=float,default=20.)
    p.add_argument('--alpha',type=float,required=True)
    p.add_argument('--beta',type=float,default=0.5)
    p.add_argument('--lam',type=float,default=3.5)
    p.add_argument('--g0',type=float,default=0.045)
    p.add_argument('--g2',type=float,default=0.045**3)
    p.add_argument('--dt',type=float,default=0.002)
    p.add_argument('--burn',type=float,default=4.)
    p.add_argument('--duration',type=float,default=10.)
    p.add_argument('--stride',type=int,default=10)
    p.add_argument('--seed',type=int,default=2519)
    p.add_argument('--workers',type=int,default=1)
    p.add_argument('--restart',type=Path,default=None,
                   help='Continue from saved final field; physical parameters and grid must agree')
    p.add_argument('--output',type=Path,required=True)
    args = p.parse_args()
    d = vars(args).copy(); d['output'] = str(d['output'])
    d['restart'] = str(d['restart']) if d['restart'] else None
    print(json.dumps({'event':'start','args':d}),flush=True)
    t0=time.time()
    model=TTSH(args.n,args.length,args.alpha,args.beta,args.lam,args.g0,args.g2,args.dt,args.workers)
    start_time=0.
    if args.restart:
        prev=np.load(args.restart)
        old=json.loads(str(prev['args']))
        for key in ('n','length','alpha','beta','lam','g0','g2'):
            if not np.isclose(old[key],getattr(args,key)):
                raise ValueError('Restart mismatch for '+key)
        h=prev['last_h'].copy()
        start_time=float(prev['time'][-1])
    else:
        h=model.initial(args.seed)
    n_burn=round(args.burn/args.dt)
    n_run=round(args.duration/args.dt)
    if not np.isclose(n_burn*args.dt,args.burn) or not np.isclose(n_run*args.dt,args.duration):
        raise ValueError('duration and burn must be multiples of dt')
    # Probe deterministic subsets at each target shell; spectra still use all modes.
    rng=np.random.default_rng(20270101)
    probes=[]; probe_shell=[]
    for k in (3,5,7,9,11,13):
        ij=np.argwhere((model.shell==k)&model.mask&(model.ky>0))
        ij=ij[rng.choice(len(ij),size=min(64,len(ij)),replace=False)]
        probes.extend(map(tuple,ij)); probe_shell.extend([k]*len(ij))
    ii,jj=np.array(probes).T
    samples=[]; energy=[]; adv=[]; cubic=[]; linear=[]; globals_=[]; pvel=[]; padv=[]
    for i in range(n_burn+n_run+1):
        if i>=n_burn and (i-n_burn)%args.stride==0:
            e,ta,tc,lin,ah,glob=model.measure(h)
            samples.append(start_time+i*args.dt); energy.append(e); adv.append(ta); cubic.append(tc); linear.append(lin)
            globals_.append(glob); pvel.append(h[:,ii,jj]); padv.append(ah[:,ii,jj])
        if i==n_burn+n_run:
            break
        h=model.step(h)
        if not np.isfinite(h).all():
            raise FloatingPointError('Nonfinite field at step %d'%i)
        if (i+1)%500==0:
            print(json.dumps({'event':'progress','step':i+1,'t':(i+1)*args.dt,
                              'wall_s':round(time.time()-t0,2)}),flush=True)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    np.savez_compressed(args.output,args=json.dumps(d),time=samples,energy=energy,adv=adv,cubic=cubic,
                        linear=linear,global_=globals_,probe_shell=probe_shell,
                        probe_i=ii,probe_j=jj,probe_velocity=pvel,probe_adv=padv,last_h=h)
    print(json.dumps({'event':'finish','wall_s':round(time.time()-t0,2), 'samples':len(samples),
                      'energy_mean':float(np.mean(np.array(globals_)[:,0])),
                      'output':str(args.output)}),flush=True)


if __name__=='__main__':
    main()
