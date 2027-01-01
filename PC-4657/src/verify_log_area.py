#!/usr/bin/env python3
"""Independent symbolic beta-derivative and direct angular integral audit."""
import argparse
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import numpy as np
from scipy.integrate import quad_vec
import sympy as s


def symbolic_check():
    pi, l = s.pi, s.log(2)
    I=3*pi/8
    Jp2=pi*(1-2*l)/8
    Jpp2=pi*((s.Rational(1,2)-l)**2+pi*pi/12-s.Rational(3,4))/4
    Jp4=3*pi*(s.Rational(7,12)-l)/16
    Hab=pi*((s.Rational(1,2)-2*l)**2-pi*pi/6+s.Rational(5,4))/64
    p,a,b=s.symbols('p a b')
    J=s.sqrt(pi)*s.gamma((p+1)/2)/(2*s.gamma((p+2)/2))
    H=s.gamma((a+1)/2)*s.gamma((b+1)/2)/(2*s.gamma((a+b+2)/2))
    actual=[s.diff(J,p).subs(p,2),s.diff(J,p,2).subs(p,2),
            s.diff(J,p).subs(p,4),s.diff(H,a,b).subs({a:2,b:2})]
    for got,expected in zip(actual,[Jp2,Jpp2,Jp4,Hab]):
        expanded=s.expand_func(got).subs(s.polygamma(1,s.Rational(3,2)),pi*pi/2-4)
        assert s.simplify(s.expand_log(expanded-expected,force=True))==0
    M1=Jp2/2-pi/16
    M2=Jpp2/2+Jp2/2+pi/16
    M11=-Jp4-2*Hab
    mean=s.simplify(l+3*M1/I)
    second=s.simplify(l*l+6*l*M1/I+(3*M2+6*M11)/I)
    closed=pi*pi/6-2+2*l-2*l*l
    assert mean==0 and s.simplify(second-closed)==0
    return str(second)


def numerical_check():
    pi=math.pi
    # Independent coordinates t=pi-A-B, v=A-B; the acute triangle is
    # 0<t<pi/2 and 0<v<t after reflection.  Shape density is X/I1.
    def inner(t):
        def value(v):
            x=math.sin(t)*(math.cos(v)+math.cos(t))
            g=x+(pi/2)*math.cos(t)*(math.cos(v)-math.cos(t))
            a=1+g/pi
            h=x/pi
            # An adaptive Gauss rule evaluates only interior nodes.
            lo=(1-2*h/a+math.exp(-a/h)*(1+2*h/a))/(a*a)
            hi=1-2*h+math.exp(-1/h)*(1+2*h)
            lx=math.log(x)
            return x*np.array([1.,lx,lx*lx,lo,hi,1/(a*a)])
        return quad_vec(value,0,t,epsabs=2e-10,epsrel=2e-10)[0]
    v,err=quad_vec(inner,0,pi/2,epsabs=2e-10,epsrel=2e-10)
    v=v/(3*pi/8)
    C=pi*pi/6-2+2*math.log(2)-2*math.log(2)**2
    assert abs(v[0]-1)<1e-9 and abs(v[1])<1e-9 and abs(v[2]-C)<1e-9
    assert abs(v[3]-.2975693980072983)<1e-8
    assert abs(v[4]-.43238628100795695)<1e-8
    assert abs(v[5]-.5261607543505886)<1e-8
    return {'normalization':v[0],'mean_log_X':v[1],
            'variance_log_X':v[2], 'tv_lower_integral':v[3],
            'tv_upper_integral':v[4], 'singleton_probability':v[5],
            'unconditional_singleton_variance_bound':v[5]*(pi*pi/6-1),
            'outer_quad_error_estimate_unnormalized':err}


def main(out):
    answer={'generated_utc':datetime.now(timezone.utc).isoformat(),
            'symbolic_variance':symbolic_check(),
            'quadrature':numerical_check(),
            'precision_note':'adaptive floating-point quadrature; numerical estimates, not interval bounds'}
    text=json.dumps(answer,indent=2)+'\n'
    Path(out).parent.mkdir(parents=True,exist_ok=True)
    Path(out).write_text(text)
    print(text,end='')


if __name__ == '__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',default='results/check_log_area_independent.json')
    main(p.parse_args().out)
