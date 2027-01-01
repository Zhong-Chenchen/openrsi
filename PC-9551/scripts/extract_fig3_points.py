#!/usr/bin/env python3
"""Extract vector curve points and shaded one-standard-deviation bands from Fig.3.
Input is Poppler's SVG conversion of source_2312/fig3.pdf.  No field data are
available: this script only digitises the published figure.
"""
import csv, math, re, sys
from collections import defaultdict
from pathlib import Path

SVG = Path(sys.argv[1] if len(sys.argv)>1 else 'fig_extract/fig3_poppler.svg')
OUT = Path(sys.argv[2] if len(sys.argv)>2 else 'results/fig3_points.csv')
ERR = Path(sys.argv[3] if len(sys.argv)>3 else 'results/fig3_error_bands.csv')
text = SVG.read_text()
paths = re.findall(r'<path\b[^>]*>', text)
num_re = re.compile(r'[-+]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][-+]?[0-9]+)?')
def parse_points(tag):
    m = re.search(r'\bd="([^"]+)"', tag)
    if not m: return []
    ns=[float(x) for x in num_re.findall(m.group(1))]
    pts=list(zip(ns[0::2],ns[1::2]))
    tm=re.search(r'transform="matrix\(([^)]+)\)"',tag)
    if tm:
        a,b,c,d,e,f=[float(x) for x in num_re.findall(tm.group(1))]
        pts=[(a*x+c*y+e,b*x+d*y+f) for x,y in pts]
    return pts

def style(tag):
    m=re.search(r'style="([^"]+)"',tag)
    return m.group(1) if m else ''
def color(st):
    m=re.search(r'stroke:rgb\(([^)]+)\)',st) or re.search(r'fill:rgb\(([^)]+)\)',st)
    return m.group(1).replace(' ','') if m else ''
# Matplotlib colours in legend (the reverse drawing order is used in SVG).
col_to_wi={'100%,0%,0%':80,'0%,0%,100%':85,'0%,50.195312%,0%':90,
           '100%,64.704895%,0%':95,'0%,100%,100%':100,'75%,0%,75%':120,
           '0%,0%,0%':150}
# Top axes tick locations after the SVG matrix conversion.
a=0.998292
x0a=72.530098*a; x0b=324.143330*a; dx= (150.636118-72.530098)*a
# Top row screen coordinates, shared y limits (from vector axes box).
y_top=36.292969; y_bot=133.203125

def map_xy(panel,x,y):
    if panel=='velocity':
        return 10**((x-x0a)/dx), -1.0 - 16.0*(y-y_top)/(y_bot-y_top)
    return 10**((x-x0b)/dx), 8.0 - 12.0*(y-y_top)/(y_bot-y_top)

means=[]
for tag in paths:
    st=style(tag)
    if 'stroke-width:1' not in st or 'stroke-opacity:1' not in st or 'stroke:rgb' not in st: continue
    pts=parse_points(tag)
    if len(pts)<80: continue
    xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
    c=color(st)
    # raw top-row paths become screen y in [36,133] after transform; bottom row is elsewhere.
    panel=None
    # Top-row paths are centered in the upper screen half. Red/blue paths
    # extend a little below the clipping box, so use their median y rather
    # than a hard maximum cut. Bottom-row paths have median y > 170.
    if min(xs)>45 and max(xs)<235 and sorted(ys)[len(ys)//2] < 170: panel='velocity'
    elif min(xs)>295 and max(xs)<485 and sorted(ys)[len(ys)//2] < 170: panel='stretch'
    if panel is None or c not in col_to_wi: continue
    wi=col_to_wi[c]
    for j,(x,y) in enumerate(pts):
        k,s=map_xy(panel,x,y)
        means.append({'panel':panel,'Wi':wi,'index':j,'x_screen':x,'y_screen':y,'kx':k,'spectrum':s,'source':'mean','color':c})
# Shaded paths have fill-opacity=.2 and no stroke. Keep valid points and group per colour.
bands=[]
for tag in paths:
    st=style(tag)
    if 'fill-opacity:0.2' not in st or 'fill:rgb' not in st: continue
    pts=parse_points(tag); c=color(st)
    if c not in col_to_wi or len(pts)<20: continue
    xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
    panel=None
    valid_y=[y for y in ys if 30<y<180]
    med_y=sorted(valid_y)[len(valid_y)//2] if valid_y else 999
    if min(xs)>45 and max(xs)<235 and med_y < 170: panel='velocity'
    elif min(xs)>295 and max(xs)<485 and med_y < 170: panel='stretch'
    if panel is None: continue
    # remove clipping sentinels; aggregate lower/upper boundaries at each x.
    grouped=defaultdict(list)
    for x,y in pts:
        if 30<=y<=140: grouped[round(x,6)].append(y)
    for x,yy in sorted(grouped.items()):
        if len(yy)<1: continue
        k,_=map_xy(panel,x,0)
        lo=min(yy); hi=max(yy)
        # screen y lo/hi -> larger/smaller log spectrum; store both in data units.
        _,s_hi=map_xy(panel,x,lo); _,s_lo=map_xy(panel,x,hi)
        bands.append({'panel':panel,'Wi':col_to_wi[c],'x_screen':x,'kx':k,
                      'spectrum_low':s_lo,'spectrum_high':s_hi,'n_boundary':len(yy),
                      'source':'shaded_SD','color':c})
OUT.parent.mkdir(parents=True,exist_ok=True)
with OUT.open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(means[0])); w.writeheader(); w.writerows(means)
with ERR.open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(bands[0])); w.writeheader(); w.writerows(bands)
print(f'means={len(means)} bands={len(bands)} -> {OUT} {ERR}')
for panel in ['velocity','stretch']:
  for wi in sorted(col_to_wi.values()):
    q=[r for r in means if r['panel']==panel and r['Wi']==wi]
    if q: print(panel,wi,len(q),q[0]['kx'],q[-1]['kx'],q[0]['spectrum'],q[-1]['spectrum'])
