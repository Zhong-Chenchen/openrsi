#!/usr/bin/env python3
import csv, math, re, xml.etree.ElementTree as ET, argparse
import numpy as np

NS='{http://www.w3.org/2000/svg}'
# data-space calibration copied from Poppler axis ticks in qdf (raw PDF coords)
# x ticks 10^0,10^1,10^2; y ticks as labelled in pdftotext output.
PANELS={
 'velocity': dict(x0=72.530098, x1=150.636123, yref=266.262922, expref=-1.0, yscale=4.0/(266.262922-241.994922), xrange=(49.017,228.743), yrange=(169.0,266.5), nL=range(100,260)),
 'stress': dict(x0=324.14333, x1=402.253268, yref=266.262922, expref=8.0, yscale=4.0/(266.262922-233.906892), xrange=(300.630,480.360), yrange=(169.0,266.5), nL=range(100,260)),
}
# plotting order in source figure is Wi=150,120,100,95,90,85,80 (legend itself is 80..150)
WIS=[150,120,100,95,90,85,80]
COLORS=['0%,0%,0%','75%,0%,75%','0%,100%,100%','100%,64.704895%,0%','0%,50.195312%,0%','0%,0%,100%','100%,0%,0%']

def parse_points(d):
    # only M/L commands are used for plotted lines/fills; ignore C etc.
    out=[]; cmd=None
    toks=re.findall(r'([ML])|(-?\d+(?:\.\d*)?(?:[eE][+-]?\d+)?)', d)
    vals=[]; i=0
    for t in toks:
        if t[0]:
            cmd=t[0]
            if cmd=='M': out.append([])
        else:
            vals.append(float(t[1]))
            if len(vals)>=2:
                if not out: out.append([])
                out[-1].append((vals[-2],vals[-1])); vals=[]
    return out

def to_data(x,y,p):
    klog=(x-p['x0'])/(p['x1']-p['x0'])
    ylog=p['expref'] + p['yscale']*(y-p['yref'])
    return 10**klog,10**ylog,klog,ylog

def parse_style(st):
    m=re.search(r'stroke:rgb\(([^)]*)\)',st); return m.group(1) if m else ''

def fit_slope(rows, kmin, kmax):
    a=[r for r in rows if r['k']>=kmin and r['k']<=kmax and np.isfinite(r['value']) and r['value']>0]
    if len(a)<2: return (float('nan'),float('nan'),len(a))
    x=np.array([math.log10(r['k']) for r in a]); y=np.array([math.log10(r['value']) for r in a])
    A=np.column_stack([x,np.ones_like(x)])
    coef,res,_,_=np.linalg.lstsq(A,y,rcond=None)
    slope=float(coef[0]); se=float(math.sqrt(res[0]/(len(x)-2))/math.sqrt(((x-x.mean())**2).sum())) if len(x)>2 and len(res)>0 else float('nan')
    return slope,se,len(a)

def main(svg,outcsv,outbands,summary):
    root=ET.parse(svg).getroot(); paths=[]
    for idx,e in enumerate(root.iter(NS+'path')):
        st=e.attrib.get('style',''); d=e.attrib.get('d',''); color=parse_style(st)
        if 'stroke:' not in st or 'stroke:none' in st or not d: continue
        subs=parse_points(d); npts=sum(map(len,subs)); xmin=min((q[0] for s in subs for q in s),default=1e9); xmax=max((q[0] for s in subs for q in s),default=-1e9); ymin=min((q[1] for s in subs for q in s),default=1e9); ymax=max((q[1] for s in subs for q in s),default=-1e9)
        # two spectral panels each have 7 mean lines (single-subpath, nL~120) and 7 uncertainty fills (2 subpaths, nL>100)
        panel=None
        for pn,p in PANELS.items():
            if p['xrange'][0]-1 <= xmin <= p['xrange'][1]+1 and p['xrange'][0]-1 <= xmax <= p['xrange'][1]+1 and ymax >= p['yrange'][0]-1 and ymin <= p['yrange'][1]+1: panel=pn; break
        if panel and npts>100:
            paths.append((idx,panel,color,subs))
    lines=[]; bands=[]
    # classify by subpath count: mean traces are 1; fill bands 2 (there may be 2 M due clipping)
    for idx,panel,color,subs in paths:
        p=PANELS[panel]
        # map color to Wi (same palette)
        wi=WIS[COLORS.index(color)] if color in COLORS else None
        dat=[]
        for si,s in enumerate(subs):
            for j,(x,y) in enumerate(s):
                k,v,kl,vl=to_data(x,y,p); dat.append((si,j,x,y,k,v,kl,vl))
        if len(subs)==1:
            for si,j,x,y,k,v,kl,vl in dat:
                lines.append(dict(panel=panel,wi=wi,path_index=idx,point=j,x_pdf=x,y_pdf=y,k=k,value=v,logk=kl,logvalue=vl))
        elif len(subs)>=2:
            # Store every band vertex and a pointwise envelope is computed later.
            for si,j,x,y,k,v,kl,vl in dat:
                bands.append(dict(panel=panel,wi=wi,path_index=idx,subpath=si,point=j,x_pdf=x,y_pdf=y,k=k,value=v,logk=kl,logvalue=vl))
    with open(outcsv,'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(lines[0].keys())); w.writeheader(); w.writerows(lines)
    with open(outbands,'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(bands[0].keys())); w.writeheader(); w.writerows(bands)
    # Fit several explicit windows to expose dependence; this is digitized figure, not DNS.
    out=[]
    for panel in PANELS:
      for wi in WIS:
        rr=[r for r in lines if r['panel']==panel and r['wi']==wi]
        for name,lo,hi in [('low',1.5,5),('scaling_2_8',2,8),('scaling_2_10',2,10),('mid',5,40),('high',10,80),('paper',8,40)]:
          sl,se,n=fit_slope(rr,lo,hi); out.append(dict(panel=panel,wi=wi,window=name,kmin=lo,kmax=hi,slope=sl,se=se,n=n))
    with open(summary,'w',newline='') as f:
      w=csv.DictWriter(f,fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
    print('paths',len(paths),'lines',len(lines),'bands',len(bands)); print('summary',summary)
    for r in out:
      if r['window'] in ('scaling_2_8','paper'): print(r)

if __name__=='__main__':
 ap=argparse.ArgumentParser(); ap.add_argument('svg'); ap.add_argument('--outcsv',default='fig3_lines.csv'); ap.add_argument('--outbands',default='fig3_bands.csv'); ap.add_argument('--summary',default='fig3_slopes.csv'); a=ap.parse_args(); main(a.svg,a.outcsv,a.outbands,a.summary)
