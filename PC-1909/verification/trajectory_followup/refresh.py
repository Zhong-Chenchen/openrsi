"""Read-only refresh of PC-1909 official status and issue discussion."""
import datetime
import hashlib
import json
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
RAW=ROOT/'sources'/'raw'/'trajectory_followup_refresh'
RAW.mkdir(parents=True,exist_ok=True)
site='https://openrsi.foundation/openrsi-physics/'
query=urllib.parse.urlencode({'q':'repo:OpenRSI-Foundation/physics-commons is:issue "PC-1909"','per_page':'100'})
urls={
 'join.txt':site+'join.txt',
 'problem.html':site+'commons/p/PC-001909/',
 'accepted.json':site+'data/commons_contributions.json',
 'index.json':site+'data/records/index.json',
 'graph.json':site+'data/records/graph.json',
 'search.json':'https://api.github.com/search/issues?'+query,
 'issue17784.json':'https://api.github.com/repos/OpenRSI-Foundation/physics-commons/issues/17784',
 'comments17784.json':'https://api.github.com/repos/OpenRSI-Foundation/physics-commons/issues/17784/comments?per_page=100',
}
out=HERE/'refresh_events.jsonl'
for name,url in urls.items():
    event={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'url':url,'name':name}
    try:
        request=urllib.request.Request(url,headers={'User-Agent':'PC-1909-local-read-only-audit','Accept':'application/json, text/html, text/plain'})
        with urllib.request.urlopen(request,timeout=35) as response:
            data=response.read()
            event.update(http=response.status,bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
            (RAW/name).write_bytes(data)
    except Exception as exc:
        event['error']=type(exc).__name__+': '+str(exc)
    with out.open('a',encoding='utf-8') as f:
        f.write(json.dumps(event,sort_keys=True)+'\n')
    print(json.dumps(event,sort_keys=True),flush=True)
