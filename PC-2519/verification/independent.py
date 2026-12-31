"""Independent direct-convolution and primitive-advection/time-step checks."""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy import fft

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from ttsh import TTSH


def overlap(a,b):
    return np.real(np.sum(np.conj(a)*b,axis=0))


def independent_rhs(h, m):
    """Conventional componentwise derivatives, independently from rotational form."""
    ux,uy=m.back(h)
    dxx,dxy,dyx,dyy=m.back(np.stack([1j*m.kx*h[0],1j*m.ky*h[0],
                                     1j*m.kx*h[1],1j*m.ky*h[1]]))
    ax=-(m.lam*(ux*dxx+uy*dxy)+m.beta*(ux*ux+uy*uy)*ux)
    ay=-(m.lam*(ux*dyx+uy*dyy)+m.beta*(ux*ux+uy*uy)*uy)
    raw=m.forward(np.stack([ax,ay]))
    kdot=(m.kx*raw[0]+m.ky*raw[1])*m.inv_k2
    return m.linear*h+np.stack([raw[0]-m.kx*kdot,raw[1]-m.ky*kdot])*m.mask


def direct_convolution(m):
    # A sparse, real, divergence-free polynomial with nonzero mean.
    psi={(1,0):0.15,(-1,0):0.15,(0,2):-0.1j,(0,-2):0.1j,
         (1,1):0.05,(-1,-1):0.05,(2,-1):-0.035j,(-2,1):0.035j}
    coeff={k:np.array([1j*k[1]*v,-1j*k[0]*v],complex) for k,v in psi.items()}
    coeff[(0,0)]=np.array([0.3,-0.1],complex)
    full=np.zeros((2,m.n,m.n),complex)
    for (i,j),u in coeff.items():
        full[:,i%m.n,j%m.n]=u
    physical=np.real(fft.ifft2(full,axes=(-2,-1),norm='forward'))
    h=m.forward(physical)
    ah,ch,_=m.nonlinear(h,separate=True)
    adv={};cub={}
    for p,up in coeff.items():
        for q,uq in coeff.items():
            k=(p[0]+q[0],p[1]+q[1])
            adv[k]=adv.get(k,0)-m.lam*1j*np.dot(up,q)*uq
            for r,ur in coeff.items():
                k3=(k[0]+r[0],k[1]+r[1])
                cub[k3]=cub.get(k3,0)-m.beta*np.dot(up,uq)*ur
    errors=[]
    for actual,expected in ((ah,adv),(ch,cub)):
        maxerr=0.
        for i in range(m.n):
            for j in range(m.n//2+1):
                ki=i if i<m.n//2 else i-m.n
                k=np.array([ki,j])
                e=np.array(expected.get(tuple(k),np.zeros(2)),complex)
                if np.dot(k,k)>0:
                    e-=k*np.dot(k,e)/np.dot(k,k)
                if not m.mask[i,j]:
                    e[:]=0
                maxerr=max(maxerr,float(np.max(np.abs(actual[:,i,j]-e))))
        errors.append(maxerr)
    e,ta,tc,lin,_,g=m.measure(h)
    div=np.max(np.abs(m.kx*h[0]+m.ky*h[1]))
    totals={'advective_conservation':abs(float(sum(ta))),
            'cubic_spatial_fourth_moment':abs(float(sum(tc)-g[1])),
            'parseval':abs(float(sum(e)-g[0])), 'divergence':float(div)}
    return h,errors,totals


def main():
    # L=2pi makes the independent polynomial's integer modes equal the physical wavevectors.
    args=dict(n=32,length=2*np.pi,alpha=-2,beta=.5,lam=3.5,g0=.045,g2=.045**3,workers=1)
    m=TTSH(dt=.04,**args)
    h,err,totals=direct_convolution(m)
    rhs_diff=float(np.max(np.abs(independent_rhs(h,m)-(m.linear*h+m.nonlinear(h)))))
    shape=h.shape
    sol=solve_ivp(lambda t,y:independent_rhs(y.reshape(shape),m).ravel(),(0,.8),h.ravel(),
                  method='DOP853',rtol=2e-12,atol=2e-13)
    if not sol.success:
        raise RuntimeError(sol.message)
    exact=sol.y[:,-1].reshape(shape)
    errors=[]
    for dt in (.04,.02,.01,.005):
        op=TTSH(dt=dt,**args)
        state=h.copy()
        for _ in range(round(.8/dt)):
            state=op.step(state)
        errors.append(float(np.linalg.norm(state-exact)/np.linalg.norm(exact)))
    report={'fourier_convolution_max_errors':dict(adv=err[0],cubic=err[1]),
            'primitive_vs_rotational_rhs_max_error':rhs_diff, 'instantaneous_identities':totals,
            'independent_DOP853_relative_errors_dt_0.04_0.02_0.01_0.005':errors,
            'observed_step_halving_ratios':[errors[j]/errors[j+1] for j in range(3)],
            'reference_nfev':sol.nfev}
    print(json.dumps(report,indent=2))
    assert max(err)<1e-12 and max(totals.values())<1e-12 and rhs_diff<1e-12
    assert errors[-1]<3e-6 and min(errors[j]/errors[j+1] for j in range(3))>10
    print('PASS independent convolution, projected budgets, advection, and fourth-order time convergence')


if __name__=='__main__':
    main()
