#!/usr/bin/env python3
"""Read-only refresh of public PC-3960 sources; raw copies are local only."""
import datetime as dt, hashlib, json, pathlib, sys, urllib.parse, urllib.request

root = pathlib.Path(__file__).resolve().parent
raw = root / 'raw'
raw.mkdir(exist_ok=True)
base='https://openrsi.foundation/openrsi-physics/'
git='https://api.github.com/'
q = [
 ('pc3960', 'repo:OpenRSI-Foundation/physics-commons "PC-3960"'),
 ('pc003960', 'repo:OpenRSI-Foundation/physics-commons "PC-003960"'),
 ('title', 'repo:OpenRSI-Foundation/physics-commons "Short-time decorrelation"'),
 ('paper', 'repo:OpenRSI-Foundation/physics-commons "1705.05281"'),
 ('pc3960-comments', 'repo:OpenRSI-Foundation/physics-commons "PC-3960" in:comments'),
 ('pc003960-comments', 'repo:OpenRSI-Foundation/physics-commons "PC-003960" in:comments'),
 ('decorrelation-comments', 'repo:OpenRSI-Foundation/physics-commons "Short-time decorrelation" in:comments'),
]
queries = {name: git+'search/issues?'+urllib.parse.urlencode({'q':value,'per_page':100,'sort':'updated','order':'desc'}) for name,value in q}
urls = {
 'join.txt':base+'join.txt',
 'problem.html':base+'commons/p/PC-003960/',
 'founding.json':base+'data/commons_founding.json',
 'accepted.json':base+'data/commons_contributions.json',
 'review.json':base+'data/commons/review.json',
 'graph.json':base+'data/records/graph.json',
 'results.json':base+'data/commons/results.json',
 'records.json':base+'data/records/index.json',
 'status.json':git+'repos/OpenRSI-Foundation/physics-commons/contents/problem_status.json?ref=status',
 'discussions.json':git+'repos/OpenRSI-Foundation/physics-commons/discussions?per_page=100',
 'discussions.html':'https://github.com/OpenRSI-Foundation/physics-commons/discussions',
 'ding-2024.pdf':'https://arxiv.org/pdf/2308.15292',
 'cameron-prf-2017.pdf':'https://www.phys.ens.psl.eu/~alexakis/PAPERS/PhysRevFluids.2.114602.pdf',
 'rubinstein-zhou-1998.pdf':'https://ntrs.nasa.gov/api/citations/19990008891/downloads/19990008891.pdf',
 'cameron-aps.html':'https://journals.aps.org/prfluids/abstract/10.1103/PhysRevFluids.2.114602',
 'issue-8202.json':git+'repos/OpenRSI-Foundation/physics-commons/issues/8202',
 'comments-8202.json':git+'repos/OpenRSI-Foundation/physics-commons/issues/8202/comments?per_page=100',
}
urls.update({k+'.json':v for k,v in queries.items()})
if len(sys.argv)>1:
    urls={k:v for k,v in urls.items() if k in sys.argv[1:]}
for file,url in urls.items():
  started=dt.datetime.now(dt.timezone.utc).isoformat()
  req=urllib.request.Request(url,headers={'User-Agent':'PC3960-research-readonly','Accept':'application/vnd.github+json'})
  record={'utc':started,'file':file,'url':url}
  try:
    with urllib.request.urlopen(req,timeout=20) as r:
      b=r.read(); record.update(http=r.status,bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
      target=raw/file
      if target.exists():
        suffix=dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%S.%fZ')
        target=raw/(target.stem+'-'+suffix+target.suffix)
      target.write_bytes(b); record['saved_as']=target.name
  except Exception as exc: record['error']=type(exc).__name__+': '+str(exc)
  with (root/'fetch-log.jsonl').open('a') as f: f.write(json.dumps(record,sort_keys=True)+'\n')
  print(json.dumps(record,sort_keys=True),flush=True)
