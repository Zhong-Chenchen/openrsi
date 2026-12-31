#!/usr/bin/env python3
"""Independent replay from page 10 of the full article, using horizontal markers.

Does not import the source-figure parser or FFT/least-squares implementation.
"""
import argparse
import hashlib
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
from scipy.optimize import brentq

EXPECTED='d13f751639b4f8496fcb6bbd9a9f5b87446f377cd1eba52bccda41f991d30e42'
TRANSFORM='matrix(0.064674,0,0,-0.064674,60.127,215.054)'
LINE=re.compile(r'M\s+([\d.]+)\s+([\d.]+)\s+L\s+([\d.]+)\s+([\d.]+)')
NS='{http://www.w3.org/2000/svg}'

def main(paper):
    raw=Path(paper).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=EXPECTED: raise ValueError('article PDF checksum mismatch')
    with tempfile.TemporaryDirectory(prefix='pc16146-independent-') as folder:
        svg=Path(folder)/'page10.svg'
        subprocess.run(['pdftocairo','-f','10','-l','10','-svg',paper,str(svg)],check=True)
        rows=[]
        for e in ET.parse(svg).iter(NS+'path'):
            if e.get('transform')!=TRANSFORM or 'stroke:rgb(100%,0%,0%)' not in e.get('style',''): continue
            m=LINE.fullmatch(e.get('d','').strip())
            if not m: continue
            x,y,u,v=map(float,m.groups())
            if y==v and 31 < u-x < 32: rows.append(((x+u)/2,y))
        coords=np.array(rows); assert len(coords)==32725
        k=(coords[:,0]-670)*5000/2780
        im=-.2+(coords[:,1]-2400)/8000
        p=np.sort(k[(im>-.35)&(im<0)])
        print('Independent full-paper page-10 extraction: horizontal strokes',len(k),'C=0.35 markers',len(p))
        for high in (2000,3000,4000,5000):
            x=np.arange(1,high+1)/high; ln=np.log(x); n=np.searchsorted(p,x*high,side='right')
            # Solve the normal equation after eliminating the amplitude analytically.
            def equation(alpha):
                t=x**alpha
                return (n*t*ln).sum()/(n*t).sum()-(t*t*ln).sum()/(t*t).sum()
            exponent=brentq(equation,.5,2.5,xtol=1e-13)
            print(' K=%d count=%d fit_alpha=%.6f'%(high,int(n[-1]),exponent))
            reference={2000:1.612239,3000:1.510547,4000:1.356302,5000:1.251527}[high]
            assert abs(exponent-reference)<.001
        q=5000/5560; fold=2*np.pi/q
        targets=np.array([8,10-np.sqrt(3),8.28487515364215])-fold
        p=p[(p>50)&(p<4950)]; z=np.rint(p/q)*q
        w=.5-.5*np.cos(2*np.pi*(z-50)/4900)
        print(' Direct complex sums on quantized points (no FFT):')
        references=[.01274831,.02340225,.02025485]
        for target,ref in zip(targets,references):
            amplitude=abs(np.sum(w*np.exp(1j*target*z)))/w.sum()
            print('  target %.9f amplitude %.8f'%(target,amplitude))
            assert abs(amplitude-ref)<.001
        print('PASS: independent full-paper marker extraction, root-equation fit, and direct DFT.')

if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--paper',required=True)
    args=parser.parse_args(); main(args.paper)
