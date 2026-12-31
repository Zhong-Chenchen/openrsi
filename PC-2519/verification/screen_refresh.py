"""Extract this problem's status and related published items from supplied snapshots."""
import argparse
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import re


def main():
    p=argparse.ArgumentParser()
    for name in ('accepted','index','graph','results','issues'):
        p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    raw={k:getattr(a,k).read_bytes() for k in ('accepted','index','graph','results','issues')}
    d={k:json.loads(v) for k,v in raw.items()}
    key={'PC-2519','PC-002519'}
    exact=[{'issue':s.get('issue'),'problem':s.get('problem'),'url':s.get('url')}
           for s in d['accepted']['solutions'].values() if s.get('problem') in key]
    records=[x for x in d['index']['problems'] if x.get('id') in key]
    threads=[x['id'] for x in d['graph']['threads'] if str(x.get('p')) in ('2519','PC-2519','PC-002519')]
    rows=[x for x in d['results']['problems'] if x[0] in key]
    pattern=re.compile(r'(?<![\w-])PC-(?:00)?2519(?!\d)',re.I)
    hits=[]
    for x in d['issues']['items']:
        contents=(x.get('title') or '')+'\n'+(x.get('body') or '')
        hits.append({'number':x['number'],'title':x['title'],'state':x['state'],
                     'literal_problem_match':bool(pattern.search(contents))})
    related=[{'issue':s.get('issue'),'problem':s.get('problem'),'url':s.get('url')}
             for s in d['accepted']['solutions'].values() if s.get('issue') in (13963,14849)]
    out={'checked_utc':datetime.now(timezone.utc).isoformat(),
         'snapshot_mtime_utc':{k:datetime.fromtimestamp(getattr(a,k).stat().st_mtime,timezone.utc).isoformat()
                               for k in raw},
         'sha256':{k:hashlib.sha256(v).hexdigest() for k,v in raw.items()},
         'accepted_same_problem':exact,'record_entries':records,'graph_thread_ids':threads,
         'result_problem_rows':rows,'github_total_search_hits':d['issues']['total_count'],
         'github_incomplete':d['issues'].get('incomplete_results'), 'github_hits':hits,
         'related_other_problems':related,
         'scope':'GitHub search uses all issue states and two exact PC identifiers; false-positive hits are checked against title/body.'}
    a.output.write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps(out,indent=2,ensure_ascii=False))


if __name__=='__main__': main()
