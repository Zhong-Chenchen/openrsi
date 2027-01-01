#!/usr/bin/env python3
"""Verify 2512 RM### labels against Grier et al. Table 1 coordinates."""
import csv,re,json,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
ids=[]
with open(ROOT/'work/baseline/table_2512_113.csv',newline='') as f:
    for r in csv.DictReader(f):
        if r['source'].startswith('RM'): ids.append(r['source'][2:])
old=[]
with open(ROOT/'work/baseline/table_2112_118.csv',newline='') as f: old=list(csv.DictReader(f))
new=[]
with open(ROOT/'work/baseline/table_2512_113.csv',newline='') as f: new=list(csv.DictReader(f))
old_by=[]
for r in old:
    ra=r.get('ra',''); dec=r.get('dec','')
    def ra_deg(s):
        q=[float(x) for x in re.findall(r'\d+(?:\.\d+)?',s)]
        return 15*(q[0]+q[1]/60+q[2]/3600) if len(q)>=3 else None
    def dec_deg(s):
        sign=-1 if '-' in s[:2] else 1; q=[float(x) for x in re.findall(r'\d+(?:\.\d+)?',s)]
        return sign*(q[0]+q[1]/60+q[2]/3600) if len(q)>=3 else None
    old_by.append(dict(r,ra_deg=ra_deg(ra),dec_deg=dec_deg(dec)))
pat=re.compile(r'^\s*(\d{3})\s+(J\d{6}\.\d+[-+]\d{6}\.\d+)\s+(\d+\.\d+)\s+([-+]?\d+\.\d+)\s+(\d+\.\d+)')
grier={}
for line in (ROOT/'sources_round13/grier_1711.03114.txt').read_text().splitlines():
    m=pat.match(line)
    if m: grier[m.group(1)]=dict(rmid=m.group(1),identifier=m.group(2),ra=float(m.group(3)),dec=float(m.group(4)),z=float(m.group(5)),raw=line)
def decode(name):
    m=re.match(r'J(\d{2})(\d{2})(\d{2})\.(\d+)([+-])(\d{2})(\d{2})(\d{2})\.(\d+)',name)
    if not m:return None
    ra=15*(int(m[1])+int(m[2])/60+(int(m[3])+float('0.'+m[4]))/3600)
    dec=(int(m[6])+int(m[7])/60+(int(m[8])+float('0.'+m[9]))/3600)*(1 if m[5]=='+' else -1)
    return ra,dec
def sep(a,b):
    ra1,dec1=a; ra2,dec2=b
    x=math.sin(math.radians((dec2-dec1)/2))**2+math.cos(math.radians(dec1))*math.cos(math.radians(dec2))*math.sin(math.radians((ra2-ra1)/2))**2
    return math.degrees(2*math.asin(math.sqrt(x)))*3600
rows=[]; failures=[]
for rid in ids:
    g=grier.get(rid)
    nr=next(r for r in new if r['source']=='RM'+rid)
    if not g:
        failures.append({'rmid':rid,'reason':'missing Grier Table 1 row'}); continue
    dec=decode(g['identifier'])
    candidates=[r for r in old_by if r['ra_deg'] is not None and sep((r['ra_deg'],r['dec_deg']),(g['ra'],g['dec']))<1.0]
    if len(candidates)!=1:
        failures.append({'rmid':rid,'reason':'old coordinate candidate count','count':len(candidates)}); continue
    o=candidates[0]
    rows.append({'rmid':rid,'later_name':nr['source'],'grier_identifier':g['identifier'],'grier_ra':g['ra'],'grier_dec':g['dec'],'grier_z':g['z'],'old_name':o['source'],'old_ra':o['ra_deg'],'old_dec':o['dec_deg'],'old_z':float(o['z']),'later_z':float(nr['z']),'sep_arcsec_old_grier':sep((o['ra_deg'],o['dec_deg']),(g['ra'],g['dec'])),'dz_old_grier':float(o['z'])-g['z'],'dz_later_grier':float(nr['z'])-g['z'],'old_ref':o['ref'],'old_line':o['line'],'later_line':nr['line'],'season_note':'Grier Table 1 SDSS-RM monitoring begun 2014, extended 2015-2017; later 2512 Average Scheme combines campaigns/epochs'})
out={'source':'Grier et al. 2017 arXiv:1711.03114 Table 1','n_requested':len(ids),'n_verified':len(rows),'failures':failures,'rows':rows}
(ROOT/'work/rm_id_audit.json').write_text(json.dumps(out,indent=2))
with open(ROOT/'work/rm_id_audit.csv','w',newline='') as f:
    if rows:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(json.dumps({'requested':len(ids),'verified':len(rows),'failures':failures},indent=2))
for r in rows: print(r['rmid'],r['grier_identifier'],r['old_name'],r['sep_arcsec_old_grier'],r['grier_z'],r['old_z'],r['later_z'])
