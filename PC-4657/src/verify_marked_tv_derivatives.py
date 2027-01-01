#!/usr/bin/env python3
"""Cross-check interval derivative boxes against independent mp differentiation."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
from mpmath import mp,iv
from certify_marked_tv_taylor import Jet,expression

mp.dps=45
iv.dps=50


def f(s,w):
    t=mp.pi*s/2;v=t*w
    x=mp.sin(t)*(mp.cos(v)+mp.cos(t))
    g=(mp.pi/2)*mp.cos(t)*(mp.cos(v)-mp.cos(t))+x
    return 2*s*x*(mp.pi+g-2*x)/(3*(1+g/mp.pi)**3)


def main(out):
    boxes=[(0,1/32,0,1/32),(.25,.28125,.5,.53125),(.75,.78125,.25,.28125),(.96875,1,.96875,1)]
    count=0;worst_margin=float('inf')
    for slo,shi,wlo,whi in boxes:
        result=expression(Jet(iv.mpf([slo,shi]),s=1),Jet(iv.mpf([wlo,whi]),w=1))
        sb=(float(result.ss.a),float(result.ss.b)); wb=(float(result.ww.a),float(result.ww.b))
        for si in (slo,(slo+shi)/2,shi):
            for wi in (wlo,(wlo+whi)/2,whi):
                ss=float(mp.diff(lambda x:f(x,mp.mpf(wi)),mp.mpf(si),2))
                ww=float(mp.diff(lambda y:f(mp.mpf(si),y),mp.mpf(wi),2))
                assert sb[0]-1e-12<=ss<=sb[1]+1e-12
                assert wb[0]-1e-12<=ww<=wb[1]+1e-12
                worst_margin=min(worst_margin,ss-sb[0],sb[1]-ss,ww-wb[0],wb[1]-ww)
                count+=1
    d={'generated_utc':datetime.now(timezone.utc).isoformat(),
       'method':'independent arbitrary-precision numerical differentiation sampled inside four interval derivative boxes',
       'boxes':len(boxes),'points':count,'minimum_margin':worst_margin,'result':'pass',
       'scope':'point checks support the interval implementation; they do not replace its interval remainder proof'}
    text=json.dumps(d,indent=2)+chr(10)
    Path(out).parent.mkdir(parents=True,exist_ok=True)
    Path(out).write_text(text);print(text,end='')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',default='results/marked_tv_derivatives.json');main(p.parse_args().out)
