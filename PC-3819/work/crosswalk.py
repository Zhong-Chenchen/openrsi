#!/usr/bin/env python3
"""Build an auditable 2112-to-2512 row crosswalk."""
import csv, re, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def read(p):
    with open(p,newline='') as f:
        return list(csv.DictReader(f))
a=read(ROOT/'work/baseline/table_2112_118.csv')
b=read(ROOT/'work/baseline/table_2512_113.csv')
def norm(s):
    s=s.lower().replace('sdss','').replace('irasf','iras')
    return re.sub(r'[^a-z0-9]','',s)
def name_score(x,y):
    nx,ny=norm(x),norm(y)
    if nx==ny: return 0.0,'exact-name'
    if nx.startswith('j') and ny.startswith('j') and nx[1:7]==ny[1:7]: return 0.1,'coordinate-prefix'
    if nx.startswith('sdssj') and ny.startswith('j') and nx[5:11]==ny[1:7]: return 0.1,'sdss-coordinate-prefix'
    if nx.startswith('iras') and ny.startswith('iras') and nx[:8]==ny[:8]: return 0.2,'IRAS-prefix'
    return 99.0,''
matches=[]
used=set()
ambiguous=[]
unmatched=[]
for j,y in enumerate(b):
    cand=[]
    for i,x in enumerate(a):
        ns,reason=name_score(x['source'],y['source'])
        dz=abs(float(x['z'])-float(y['z']))
        df=abs(float(x['logF'])-float(y['logF5100']))
        if ns<90:
            cand.append((ns+10*dz+df,i,reason,dz,df))
        elif y['source'].startswith('RM') and dz<=0.003 and df<=0.18:
            cand.append((100*dz+df,i,'RM-z+flux',dz,df))
        elif (y['source']=='PG1226+023' and x['source']=='3C273') or (y['source']=='PG1001+291' and x['source']=='SDSSJ100402'):
            cand.append((0.25+10*dz+df,i,'documented-alias',dz,df))
    cand.sort()
    if not cand:
        unmatched.append((j,y['source'],'no-candidate'))
        continue
    best=cand[0]
    ties=[c for c in cand if c[0] <= best[0]+0.03]
    if best[1] in used or len(ties)>1:
        ambiguous.append((j,y['source'],[(c[1],a[c[1]]['source'],c[2],c[3],c[4],c[0]) for c in cand[:5]]))
    if best[1] in used:
        unmatched.append((j,y['source'],'already-used',a[best[1]]['source']))
        continue
    used.add(best[1])
    x=a[best[1]]
    matches.append(dict(idx2112=best[1],idx2512=j,source2112=x['source'],source2512=y['source'],
                        line2112=x['line'],line2512=y['line'],z2112=float(x['z']),z2512=float(y['z']),
                        dz=best[3],logF2112=float(x['logF']),logF2512=float(y['logF5100']),dlogF=best[4],
                        tau2112=float(x['tau']),tau2512=float(y['tau']),rfe2112=float(x['RFe']),
                        ref2112=x['ref'],method=best[2],candidate_count=len(cand),
                        candidate_preview=[(c[1],a[c[1]]['source'],c[2],round(c[3],6),round(c[4],6)) for c in cand[:5]]))
out={'n2112':len(a),'n2512':len(b),'matched':len(matches),'unmatched':unmatched,'ambiguous':ambiguous,
     'matches':matches,'used2112':len(used),
     'unused2112':[{'idx':i,'source':x['source'],'z':x['z'],'logF':x['logF']} for i,x in enumerate(a) if i not in used]}
(ROOT/'work/crosswalk.json').write_text(json.dumps(out,indent=2,ensure_ascii=False))
with open(ROOT/'work/crosswalk.csv','w',newline='') as f:
    if matches:
        w=csv.DictWriter(f,fieldnames=list(matches[0]))
        w.writeheader()
        w.writerows(matches)
print(json.dumps({'n2112':len(a),'n2512':len(b),'matched':len(matches),'unmatched':len(unmatched),'ambiguous':len(ambiguous),'unused2112':len(a)-len(used)},indent=2))
for m in matches:
    print(f"{m['source2112']:22s} <-> {m['source2512']:24s} {m['method']:22s} dz={m['dz']:.5f} dF={m['dlogF']:.3f}")
