#!/usr/bin/env python3
"""Read-only refresh of Physics Commons duplicate screening."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import json, urllib.parse, urllib.request

BASE='https://openrsi.foundation/openrsi-physics/'
QUERIES=['PC-7794','PC-007794']
URLS={
 'problem_page':BASE+'commons/p/PC-007794/',
 'accepted':BASE+'data/commons_contributions.json',
 'index':BASE+'data/records/index.json',
 'graph':BASE+'data/records/graph.json',
 'results':BASE+'data/commons/results.json',
}
for i,q in enumerate(QUERIES):
    URLS['github_'+str(i)]=('https://api.github.com/search/issues?'+urllib.parse.urlencode(
        {'q':f'repo:OpenRSI-Foundation/physics-commons is:issue "{q}"','per_page':100}))

def matches(node):
    out=[]
    def walk(x,path):
        if isinstance(x,dict):
            direct=[v for v in x.values() if isinstance(v,str) and any(q in v for q in QUERIES)]
            if direct:
                out.append({'path':path,'entry':x})
            else:
                for k,v in x.items(): walk(v,path+'/'+str(k))
        elif isinstance(x,list):
            if any(isinstance(v,str) and any(q in v for q in QUERIES) for v in x):
                out.append({'path':path,'entry':x})
            else:
                for i,v in enumerate(x): walk(v,path+'/'+str(i))
    walk(node,'')
    return out

def get(kv):
    name,url=kv
    out={'url':url,'checked_utc':datetime.now(timezone.utc).isoformat()}
    try:
        req=urllib.request.Request(url,headers={'User-Agent':'PC-7794 read-only research review','Accept':'application/json'})
        with urllib.request.urlopen(req,timeout=25) as r: data=r.read()
        out.update({'bytes':len(data),'sha256':sha256(data).hexdigest(),'ok':True})
        if name.startswith('github_'):
            d=json.loads(data); out.update({'total_count':d['total_count'],'incomplete_results':d['incomplete_results'],
                'items':[{'number':x['number'],'title':x['title'],'html_url':x['html_url'],'state':x['state']} for x in d['items']]})
        elif name!='problem_page':
            d=json.loads(data); out['matches']=matches(d)
        else:
            text=data.decode('utf-8'); out['mentions_problem']='PC-7794' in text
    except Exception as e:
        out.update({'ok':False,'error':f'{type(e).__name__}: {e}'})
    print(name,json.dumps({k:v for k,v in out.items() if k!='matches'}),flush=True)
    if 'matches' in out: print(name,'matches',len(out['matches']),flush=True)
    return name,out

with ThreadPoolExecutor(max_workers=3) as pool:
    result=dict(pool.map(get,URLS.items()))
Path('sources/recheck.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
