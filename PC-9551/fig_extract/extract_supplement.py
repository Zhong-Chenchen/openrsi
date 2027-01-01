#!/usr/bin/env python3
import csv,re,xml.etree.ElementTree as ET,math,argparse,sys
import numpy as np
NS='{http://www.w3.org/2000/svg}'
WIS=[150,120,100,95,90,85,80]
COLORS=['0%,0%,0%','75%,0%,75%','0%,100%,100%','100%,64.704895%,0%','0%,50.195312%,0%','0%,0%,100%','100%,0%,0%']
def pts(d):
 out=[]; cur=None; vals=[]
 for a,b in re.findall(r'([ML])|(-?\d+(?:\.\d*)?(?:[eE][+-]?\d+)?)',d):
  if a:
   cur=a
   if cur=='M': out.append([])
  else:
   vals.append(float(b))
   if len(vals)==2:
    if not out:out.append([])
    out[-1].append((vals[0],vals[1])); vals=[]
 return out
def style(st):
 m=re.search(r'stroke:rgb\(([^)]*)\)',st); return m.group(1) if m else ''
def dat(x,y,p):
 klog=(x-p['x0'])/(p['x1']-p['x0']); ylog=p['eref']+p['yscale']*(y-p['yref']); return 10**klog,10**ylog,klog,ylog
def fit(rows,lo=2,hi=8):
 a=[r for r in rows if lo<=r['k']<=hi and r['value']>0]; x=np.array([r['logk'] for r in a]); y=np.array([r['logvalue'] for r in a]); A=np.c_[x,np.ones(len(x))]; c,res,_,_=np.linalg.lstsq(A,y,rcond=None); se=(math.sqrt(res[0]/(len(x)-2))/math.sqrt(((x-x.mean())**2).sum())) if len(x)>2 and len(res) else float('nan'); return float(c[0]),float(se),len(x)
def extract(svg,line_ids,band_ids,panels,outline,outband,summary,mode):
 root=ET.parse(svg).getroot(); es=list(root.iter(NS+'path')); lines=[]; bands=[]
 for idx in line_ids:
  e=es[idx]; color=style(e.attrib.get('style','')); subs=pts(e.attrib.get('d',''));
  xmin=min(q[0] for s in subs for q in s)
  panel='velocity' if xmin<250 else 'stress'; p=panels[panel]
  wi = (WIS[COLORS.index(color)] if mode=='s1' and color in COLORS else
        ('average' if mode=='s2' and idx in (77,116) else
         ('instant_1' if mode=='s2' and idx in (78,117) else
          ('instant_2' if mode=='s2' and idx in (79,118) else color))))
  for si,s in enumerate(subs):
   for j,(x,y) in enumerate(s):
    k,v,kl,vl=dat(x,y,p); lines.append(dict(panel=panel,wi=wi,path_index=idx,subpath=si,point=j,x_pdf=x,y_pdf=y,k=k,value=v,logk=kl,logvalue=vl))
 for idx in band_ids:
  e=es[idx]; color=style(e.attrib.get('style','')); subs=pts(e.attrib.get('d',''));
  # assign panel by x position
  xmin=min(q[0] for s in subs for q in s)
  panel='velocity' if xmin<250 else 'stress'; p=panels[panel]; wi=WIS[COLORS.index(color)] if color in COLORS else color
  for si,s in enumerate(subs):
   for j,(x,y) in enumerate(s):
    k,v,kl,vl=dat(x,y,p); bands.append(dict(panel=panel,wi=wi,path_index=idx,subpath=si,point=j,x_pdf=x,y_pdf=y,k=k,value=v,logk=kl,logvalue=vl))
 with open(outline,'w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=lines[0].keys());w.writeheader();w.writerows(lines)
 with open(outband,'w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=bands[0].keys());w.writeheader();w.writerows(bands)
 out=[]
 for panel in panels:
  for wi in WIS if mode=='s1' else ['average','instant_1','instant_2']:
   rr=[r for r in lines if r['panel']==panel and r['wi']==wi]
   if not rr:continue
   slope,se,n=fit(rr); out.append(dict(panel=panel,series=wi,slope=slope,se=se,n=n))
 with open(summary,'w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=out[0].keys());w.writeheader();w.writerows(out)
 print('lines',len(lines),'bands',len(bands));
 for z in out: print(z)
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('kind',choices=['s1','s2']);a=ap.parse_args()
 if a.kind=='s1':
  panels={'velocity':dict(x0=72.530098,x1=150.636123,yref=156.598094,eref=-1,yscale=1/(156.598094-142.801097)), 'stress':dict(x0=324.14333,x1=402.253268,yref=156.598094,eref=-2,yscale=2/(156.598094-131.758805))}
  extract('fig_extract/s1/FigS1.svg',list(range(134,141))+list(range(190,197)),[87,89,91,93,95,97,99,147,149,151,153,155,157,159],panels,'fig_extract/s1_lines.csv','fig_extract/s1_bands.csv','fig_extract/s1_slopes.csv','s1')
 else:
  panels={'velocity':dict(x0=72.530098,x1=150.636123,yref=156.598094,eref=-2,yscale=3/(156.598094-131.758805)), 'stress':dict(x0=324.14333,x1=402.253268,yref=156.598094,eref=8,yscale=3/(156.598094-125.548982))}
  # S2 colour has ensemble violet and black representative curves; feed custom IDs and labels by rewriting after extraction.
  extract('fig_extract/s2/FigS2.svg',[77,78,79,116,117,118],[46,86],panels,'fig_extract/s2_lines.csv','fig_extract/s2_bands.csv','fig_extract/s2_slopes.csv','s2')
  # relabel series from path IDs and keep all rows
  # S2 labels are assigned from path IDs in the extraction itself.
