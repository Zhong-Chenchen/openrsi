"""Area-moment and Palm checks independent of the project code."""
from math import pi,cos,sin,log,exp,sqrt,asin
import json
import numpy as np
from scipy.integrate import quad_vec
from scipy.optimize import brentq

M = 3*sqrt(3)/4
B = 1 + pi/(6*sqrt(3))
K = pi*pi/6 - 2 + 2*log(2) - 2*log(2)**2
MU = pi/8 + 2/pi

def integrand(u, v):
    x=2*cos(u)*cos(v)*sin(u+v)
    g=x+pi*sin(u)*sin(v)*cos(u+v)
    a=1+g/pi
    h=x/pi
    p=exp(-g/pi)
    lower=(1-2*h/a+(1+2*h/a)*exp(-a/h))/a**2
    upper=1-2*h+(1+2*h)*exp(-1/h)
    l=log(x)
    tv=max(0,1-x/(pi/8+2/pi))
    vals=[1,l,l*l,p,p*l,p*l*l,lower,upper,tv,p*tv,p*x,
          x*l*l,exp(-B*h)*l*l,g*l*l,1/a**2,x*x,x]
    return x*np.array(vals)

def slice_integral(u):
    threshold = MU/cos(u)-sin(u)
    breaks = []
    if threshold < 1:
        t = asin(threshold)
        breaks = [(t-u)/2,(pi-t-u)/2]
    return quad_vec(lambda v:integrand(u,v),0,pi/2-u,points=breaks,
                    epsabs=3e-10,epsrel=3e-10)[0]


def main():
    def tangent(u):
        return cos(u)*(1+sin(u))-MU
    kinks=[brentq(tangent,0,pi/6),brentq(tangent,pi/6,pi/2)]
    r=quad_vec(slice_integral,0,pi/2,points=kinks,epsabs=5e-10,epsrel=5e-10)[0]/(3*pi/8)
    assert abs(r[0]-1) < 1.e-13
    assert abs(r[1]) < 1.e-12 and abs(r[2]-K) < 1.e-12
    assert abs(r[-2]-53/48)<1e-12 and abs(r[-1]-pi/8-2/pi)<1e-12
    rate=B*(1+53/48-2*MU)/(pi*K)
    assert r[11] < 1+53/48-2*MU
    correction=exp(-B-pi/MU)*(1+2*MU/(pi+B*M))/(1+B*M/pi)**2
    print(json.dumps(dict(moments=r.tolist(), mean_log_area=r[1], var_log_area=K,
        jensen_exponential_rate=rate, jensen_mode=K*exp(-rate),
        tv_lower_from_jensen=.28609+correction,
        taylor_shell_bound=K*exp(-M*B/pi), tv_lower=r[6],tv_upper=r[7],
        weighted_variance=r[5]-r[4]**2/r[3], monotone_weight_bound=r[12],
        monotone_jensen=K*exp(-B*r[11]/(pi*K)), jensen_g=K*exp(-r[13]/(pi*K)),
        singleton_unconditional=(pi*pi/6-1)*r[14], raw_shape_unconditional=(K+pi*pi/6-1)/(1+B*M/pi)**2),indent=2))

if __name__ == "__main__":
    main()
