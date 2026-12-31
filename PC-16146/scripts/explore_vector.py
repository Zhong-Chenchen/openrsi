#!/usr/bin/env python3
"""Initial diagnostic: compare the markers in Fig. 5(a) to Fig. 5(b)."""
import collections
import re
import sys
import xml.etree.ElementTree as ET

import numpy as np

NS = "{http://www.w3.org/2000/svg}"
LINE = re.compile(r"M\s+([\d.]+)\s+([\d.]+)\s+L\s+([\d.]+)\s+([\d.]+)")
POINTS = re.compile(r"[ML]\s+([\d.]+)\s+([\d.]+)")
COLORS = {0.28: "92.939758%", 0.34: "0%,65.098572%", 0.35: "18.03894%", 0.36: "92.549133%", 0.37: "0%,67.83905%", 0.45: "20.578003%"}

def read_spectrum(path):
    rows=[]; pending=None; mismatch=0.0
    for e in ET.parse(path).iter(NS + 'path'):
        if 'stroke:rgb(100%,0%,0%)' not in e.get('style',''): continue
        m = LINE.fullmatch(e.get('d','').strip())
        if not m: raise ValueError('unexpected red path')
        x0,y0,x1,y1=map(float,m.groups())
        if x0 == x1:
            if pending is not None: raise ValueError('two vertical strokes in a row')
            pending=(x0,(y0+y1)/2)
        else:
            if pending is None or y0 != y1: raise ValueError('orphan or slanted stroke')
            center=((x0+x1)/2,y0)
            mismatch=max(mismatch,abs(pending[0]-center[0]),abs(pending[1]-center[1]))
            rows.append(pending); pending=None
    if pending is not None or mismatch > 0.05:
        raise ValueError(f'plot marker pairing error {mismatch}')
    points=np.array(rows)
    return np.column_stack(((points[:,0]-670)*5000/2780, -.2+(points[:,1]-2400)/8000)),points

def read_curve(path, color):
    coords=[]
    for e in ET.parse(path).iter(NS+'path'):
        if 'stroke:rgb('+color not in e.get('style',''): continue
        d=e.get('d','')
        for x,y in POINTS.findall(d): coords.append((float(x),float(y)))
    a=np.array(coords)
    # Legend lies at x = 1570..1841 and y > 1760.  The data begins at x=790.
    a=a[np.argmax(a[:,0] == 790):]
    k=10**((a[:,0]-790)/665)
    n=10**((a[:,1]-320)/((2400-320)/6))
    return k,n

if __name__=='__main__':
    a, raw=read_spectrum(sys.argv[1]); print('vectors',len(a),'range',a.min(0),a.max(0))
    print('unique x',len(np.unique(raw[:,0])),'x steps',collections.Counter(np.round(np.diff(np.unique(raw[:,0])),3)).most_common(5))
    print('first k',a[:12,0]); print('raw y gap',np.unique(np.diff(np.unique(raw[:,1])))[:10])
    for c in COLORS:
        sel=a[(a[:,1]>-c)&(a[:,1]<0),0]
        x,y=read_curve(sys.argv[2],COLORS[c]); print('C',c,'n',len(sel))
        for k in [100,500,1000,2000,3000,4000,4900]:
            print(k, int(np.sum(sel<=k)),round(float(np.interp(k,x,y)),1), end='; ')
        print()
