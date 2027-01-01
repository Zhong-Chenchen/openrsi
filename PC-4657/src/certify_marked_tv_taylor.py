#!/usr/bin/env python3
"""Certified midpoint quadrature with interval second derivatives."""
import argparse
from datetime import datetime, timezone
import json
import math
from pathlib import Path
from mpmath import iv

iv.dps=50


class Jet:
    """Value and first/second pure partial derivatives in s and w."""
    def __init__(self,x,s=0,w=0,ss=0,ww=0):
        self.x,self.s,self.w,self.ss,self.ww=(iv.mpf(z) for z in (x,s,w,ss,ww))
    @staticmethod
    def wrap(x): return x if isinstance(x,Jet) else Jet(x)
    def __add__(self,other):
        b=self.wrap(other)
        return Jet(self.x+b.x,self.s+b.s,self.w+b.w,self.ss+b.ss,self.ww+b.ww)
    __radd__=__add__
    def __neg__(self):return Jet(-self.x,-self.s,-self.w,-self.ss,-self.ww)
    def __sub__(self,other):return self+(-self.wrap(other))
    def __rsub__(self,other):return self.wrap(other)+(-self)
    def __mul__(self,other):
        b=self.wrap(other)
        return Jet(self.x*b.x,self.s*b.x+self.x*b.s,self.w*b.x+self.x*b.w,
                   self.ss*b.x+2*self.s*b.s+self.x*b.ss,
                   self.ww*b.x+2*self.w*b.w+self.x*b.ww)
    __rmul__=__mul__
    def compose(self,value,first,second):
        return Jet(value,first*self.s,first*self.w,second*self.s**2+first*self.ss,
                   second*self.w**2+first*self.ww)
    def sin(self):return self.compose(iv.sin(self.x),iv.cos(self.x),-iv.sin(self.x))
    def cos(self):return self.compose(iv.cos(self.x),-iv.sin(self.x),-iv.cos(self.x))
    def inverse(self):
        if float(self.x.a)<=0<=float(self.x.b):raise ArithmeticError('division by interval containing zero')
        return self.compose(1/self.x,-1/self.x**2,2/self.x**3)
    def __truediv__(self,other):return self*self.wrap(other).inverse()


def expression(s,w):
    pi=iv.pi
    t=s*(pi/2);v=t*w
    st,ct,cv=t.sin(),t.cos(),v.cos()
    x=st*(cv+ct)
    g=ct*(cv-ct)*(pi/2)+x
    den=Jet(1)+g/pi
    return s*x*(Jet(pi)+g-2*x)*den.inverse()*den.inverse()*den.inverse()*(iv.mpf(2)/3)


def main(n,out):
    if n<2 or n&(n-1):raise ValueError('grid must be a power of two')
    mid_sum=iv.mpf(0);error_sum=iv.mpf(0)
    for i in range(n):
        for j in range(n):
            sm=iv.mpf(2*i+1)/(2*n);wm=iv.mpf(2*j+1)/(2*n)
            mid_sum+=expression(Jet(sm),Jet(wm)).x
            sb=Jet(iv.mpf([i/n,(i+1)/n]),s=1)
            wb=Jet(iv.mpf([j/n,(j+1)/n]),w=1)
            box=expression(sb,wb)
            error_sum+=abs(box.ss).b+abs(box.ww).b
    h=iv.mpf(1)/n
    integral=mid_sum*h**2+iv.mpf([-1,1])*error_sum*h**4/24
    lower=math.nextafter(float(integral.a),-math.inf)
    upper=math.nextafter(float(integral.b),math.inf)
    assert lower>.28609 and lower<0.2863671657111494<upper
    d={'generated_utc':datetime.now(timezone.utc).isoformat(),'grid_per_axis':n,
       'method':'50-digit outward-rounded midpoint quadrature and interval automatic differentiation for pure second derivatives',
       'interval':[lower,upper],'certified_lower_claim':'>0.28609',
       'error_proof':'per box |integral - area*midpoint| <= h^4/24*(sup|f_ss|+sup|f_ww|)',
       'scope':'gap between singleton-event probabilities in complete marked state and start measures; not volume-marginal TV'}
    text=json.dumps(d,indent=2)+chr(10)
    Path(out).parent.mkdir(parents=True,exist_ok=True)
    Path(out).write_text(text);print(text,end='')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--grid',type=int,default=32)
    p.add_argument('--out',default='results/marked_tv_taylor.json')
    a=p.parse_args();main(a.grid,a.out)
