#!/usr/bin/env python3
"""Rebuild PC-4766 CSV inputs from the original public archives.

The raw archives are inputs only and are never copied to the output package.
The script accepts either local paths or explicit URLs, verifies fixed SHA256
values, extracts only whitelisted files, validates ECSV/master-log structure,
and writes baseline_streams.csv, current_catalog.csv and audit.json.
"""
from __future__ import annotations
import argparse, csv, datetime, gzip, hashlib, io, json, math, re, tarfile, urllib.request, zipfile
from collections import defaultdict
from pathlib import Path

GAL_SHA256 = "1a6ffc0afb0451f9d38fbc16ce16de4cbe516bca6094992946b0af2800b4243b"
RILEY_SHA256 = "c04a82e667a7753d4f875efea50d99eded452ad64b4b64971bbec263e683bcc4"
GAL_URL = "https://codeload.github.com/cmateu/galstreams/zip/6a304c05bea7f774390a11082ea127719e99b70a"
RILEY_URL = "https://arxiv.org/e-print/2001.11564"
MAT = ((-0.0548755604162154,-0.8734370902348850,-0.4838350155487132),
       (0.4941094278755837,-0.4448296299600112,0.7469822444972189),
       (-0.8676661490190047,-0.1980763734312015,0.4559837761750669))
R_SUN=8.122; Z_SUN=0.0208; C=0.8

def sha(data): return hashlib.sha256(data).hexdigest()
def read_input(path,url,expected):
    if path:
        data=Path(path).read_bytes(); source=f"local:{Path(path)}"
    elif url:
        with urllib.request.urlopen(url) as r: data=r.read()
        source=f"url:{url}"
    else: raise SystemExit("one of local path or URL is required")
    got=sha(data)
    if got != expected: raise SystemExit(f"SHA256 mismatch for {source}: expected {expected}, got {got}")
    return data,source

def clean_tex(s):
    s=s.replace(r'\multirow{2}{*}{','').replace('}','').replace('$','').replace(r'\pm',' ')
    s=re.sub(r'\["]?{o}', 'o', s)
    return s.strip()
def nums(s): return [float(x) for x in re.findall(r'[-+]?[0-9]+(?:[.][0-9]+)?',clean_tex(s))]
def normalize_name(s):
    s=re.sub(r'\\*"\{o\}', 'o', s)
    s=re.sub(r'\\*"\{o', 'o', s)
    s=clean_tex(s)
    return {'Fj\"{orm':'Fjorm','Gj\"{oll':'Gjoll','Sv\"{ol':'Svol'}.get(s,s)

def parse_riley_source(data,outdir):
    wanted={'tables/streamprops-full1.tex','tables/streamprops-full2.tex','main.tex'}
    with gzip.GzipFile(fileobj=io.BytesIO(data)) as gz, tarfile.open(fileobj=gz,mode='r:') as tf:
        names={m.name:m for m in tf.getmembers()}
        missing=wanted-set(names)
        if missing: raise SystemExit(f"source archive missing required files: {sorted(missing)}")
        texts={n:tf.extractfile(names[n]).read().decode('utf-8','replace') for n in wanted}
    rows=[]
    for fn in ('tables/streamprops-full1.tex','tables/streamprops-full2.tex'):
        lines=texts[fn].splitlines()
        for i,line in enumerate(lines):
            if r'\multirow{2}{*}' not in line or '&' not in line or i+1>=len(lines) or '&' not in lines[i+1]: continue
            a=[x.strip() for x in line.split('&')]; b=[x.strip() for x in lines[i+1].split('&')]
            ds=nums(a[4]); ds2=nums(b[4])
            if len(a)<10 or len(b)<5: raise SystemExit(f"short TeX row {fn}:{i+1}")
            rows.append({'name':normalize_name(a[0]),'class':clean_tex(a[1]),'ra1':nums(a[2])[0],'dec1':nums(a[3])[0],
              'd1':ds[0],'d1_sigma':ds[1] if len(ds)>1 else 0.0,'dtheta':nums(a[5])[0],
              'ra2':nums(b[2])[0],'dec2':nums(b[3])[0],'d2':ds2[0],'d2_sigma':ds2[1] if len(ds2)>1 else 0.0,
              'published_l':nums(a[8])[0],'published_b':nums(a[9])[0],'source_table':Path(fn).name})
    if len(rows)!=63: raise SystemExit(f"expected 63 anchor rows, found {len(rows)}")
    rows.append({'name':'Sagittarius','class':'special','ra1':'','dec1':'','d1':'','d1_sigma':'','dtheta':'','ra2':'','dec2':'','d2':'','d2_sigma':'','published_l':273.8,'published_b':-14.5,'source_table':'main.tex Sec.3.1 (Law 2010 adopted)'})
    out=outdir/'baseline_streams.csv'; out.parent.mkdir(parents=True,exist_ok=True)
    with out.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
    return rows,{'n_anchor_pairs':63,'n_with_sagittarius':64,'source_main_sha256':sha(texts['main.tex'].encode()),'source_table_files':['streamprops-full1.tex','streamprops-full2.tex']}

def dot(a,b): return sum(x*y for x,y in zip(a,b))
def cross(a,b): return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def unit(a):
 q=math.sqrt(dot(a,a)); return tuple(x/q for x in a)
def icrs(ra,dec):
 a,b=math.radians(ra),math.radians(dec); return (math.cos(b)*math.cos(a),math.cos(b)*math.sin(a),math.sin(b))
def gc(ra,dec,d):
 v=icrs(ra,dec); g=tuple(sum(MAT[i][j]*v[j] for j in range(3)) for i in range(3)); return (-R_SUN+d*g[0],d*g[1],d*g[2]+Z_SUN)
def lb(l,b):
 l,b=math.radians(l),math.radians(b); return (math.cos(b)*math.cos(l),math.cos(b)*math.sin(l),math.sin(b))
def ref_year(s):
 m=re.search(r'(?:19|20)[0-9]{2}',s); return int(m.group()) if m else None
def read_ecsv(text,member):
 if not text.startswith('# %ECSV 1.0'): raise SystemExit(f"not ECSV 1.0: {member}")
 if '# delimiter: ' not in text: raise SystemExit(f"missing ECSV delimiter: {member}")
 lines=[x for x in text.splitlines() if x and not x.startswith('#')]
 if len(lines)!=2: raise SystemExit(f"expected one ECSV data row in {member}, found {len(lines)-1}")
 hdr=[x.strip() for x in lines[0].split(',')]; vals=[x.strip() for x in lines[1].split(',')]
 if len(hdr)!=len(vals): raise SystemExit(f"ECSV field mismatch: {member}")
 d=dict(zip(hdr,vals)); req=['end_o.ra','end_o.dec','end_o.distance','end_f.ra','end_f.dec','end_f.distance','InfoFlags','width_phi2']
 if any(k not in d for k in req): raise SystemExit(f"missing required ECSV fields in {member}")
 for k in req[:6]+['width_phi2']:
  try:
   if not math.isfinite(float(d[k])): raise ValueError
  except Exception: raise SystemExit(f"non-finite ECSV field {k} in {member}")
 return d

def parse_galstreams(data,outdir):
 z=zipfile.ZipFile(io.BytesIO(data)); names=z.namelist();
 master_members=[n for n in names if n.endswith('/galstreams/lib/master_log.txt')]
 if len(master_members)!=1: raise SystemExit(f"expected one master_log.txt, found {len(master_members)}")
 master_name=master_members[0]; master=z.read(master_name).decode('utf-8','replace')
 rows=[]
 for line in master.splitlines():
  if not line or line.startswith('#'): continue
  t=line.split()
  if len(t)<8: raise SystemExit('short master-log row')
  rows.append({'imp':t[0],'on':int(t[1]),'trackname':t[2],'name':normalize_name(t[3]),'raw_name':t[3],'ref':t[4],'notes':t[6],'from_members':t[7]})
 on=[r for r in rows if r['on']]
 if len(rows)!=217 or len(on)!=141: raise SystemExit(f"master counts mismatch rows={len(rows)} on={len(on)}")
 if len({r['name'] for r in on})!=len(on): raise SystemExit('On=1 names are not unique')
 rec=[]; missing=[]; target=lb(180,-60)
 for r in sorted(on,key=lambda x:x['name']):
  suffix=f"/galstreams/tracks/track.{r['imp']}.{r['raw_name']}.{r['ref']}.summary.ecsv"
  mm=[n for n in names if n.endswith(suffix)]
  if len(mm)!=1: missing.append((r['name'],suffix));continue
  d=read_ecsv(z.read(mm[0]).decode('utf-8','replace'),mm[0])
  v=lb(273.8,-14.5) if r['name']=='Sagittarius' else unit(cross(gc(float(d['end_o.ra']),float(d['end_o.dec']),float(d['end_o.distance'])),gc(float(d['end_f.ra']),float(d['end_f.dec']),float(d['end_f.distance']))))
  if dot(v,target)<0:v=tuple(-q for q in v)
  l=math.degrees(math.atan2(v[1],v[0]))%360;b=math.degrees(math.asin(v[2]));ang=math.degrees(math.acos(max(-1,min(1,abs(dot(v,target))))))
  allrefs=sorted({ref_year(x['ref']) for x in rows if x['name']==r['name'] and ref_year(x['ref']) is not None})
  rr={k:v for k,v in r.items() if k!='raw_name'}
  rec.append({**rr,'ref_year':ref_year(r['ref']),'earliest_ref_year':allrefs[0] if allrefs else None,'all_ref_years':allrefs,
    'source_file':'archive-member:'+mm[0],'infoflags':d['InfoFlags'],'width_phi2':float(d['width_phi2']),'l':l,'b':b,'angle_target':ang,'hit_target':ang<=math.degrees(math.acos(.8)),
    'method':'Law2010' if r['name']=='Sagittarius' else 'Galactocentric endpoint cross product',
    **{k:float(d[k]) for k in ['end_o.ra','end_o.dec','end_o.distance','end_f.ra','end_f.dec','end_f.distance']}})
 if missing: raise SystemExit(f"missing selected ECSV summaries: {missing[:3]}")
 out=outdir/'current_catalog.csv'; out.parent.mkdir(parents=True,exist_ok=True)
 with out.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rec[0]),lineterminator='\n');w.writeheader();w.writerows(rec)
 return rec,{'master_rows':len(rows),'on_rows':len(on),'unique_on_names':len({r['name'] for r in on}),'master_member':'archive-member:'+master_name}

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--galstreams-zip');ap.add_argument('--galstreams-url',default=None);ap.add_argument('--riley-source');ap.add_argument('--riley-source-url',default=None);ap.add_argument('--out',required=True);args=ap.parse_args()
 out=Path(args.out);out.mkdir(parents=True,exist_ok=True)
 g,gs=read_input(args.galstreams_zip,args.galstreams_url,GAL_SHA256); r,rs=read_input(args.riley_source,args.riley_source_url,RILEY_SHA256)
 base,bmeta=parse_riley_source(r,out); cur,gmeta=parse_galstreams(g,out)
 audit={'generated_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'archives':{'galstreams':{'source':gs,'sha256':sha(g)},'riley_source':{'source':rs,'sha256':sha(r)}},'galstreams':gmeta,'baseline':bmeta,'output_rows':{'baseline':len(base),'current':len(cur)},'raw_archives_copied':False}
 (out/'audit.json').write_text(json.dumps(audit,indent=2,ensure_ascii=False))
 print(json.dumps(audit,indent=2,ensure_ascii=False))
if __name__=='__main__':main()
