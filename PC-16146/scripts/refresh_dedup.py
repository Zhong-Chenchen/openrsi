#!/usr/bin/env python3
"""Read-only refresh of public Physics Commons indexes and all-state issues."""
import datetime
import hashlib
import json
import re
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

BASE='https://openrsi.foundation/openrsi-physics/'
SOURCES={
 'contributions':BASE+'data/commons_contributions.json',
 'records_index':BASE+'data/records/index.json',
 'records_graph':BASE+'data/records/graph.json',
 'results':BASE+'data/commons/results.json',
 'issue_number':'https://api.github.com/search/issues?'+urlencode({'q':'repo:OpenRSI-Foundation/physics-commons is:issue "16146"','per_page':100}),
 'issue_exact':'https://api.github.com/search/issues?'+urlencode({'q':'repo:OpenRSI-Foundation/physics-commons is:issue "PC-16146" OR "PC-016146"','per_page':100}),
 'issue_topic':'https://api.github.com/search/issues?'+urlencode({'q':'repo:OpenRSI-Foundation/physics-commons is:issue "four-sphere"','per_page':100}),
 'issue_paper':'https://api.github.com/search/issues?'+urlencode({'q':'repo:OpenRSI-Foundation/physics-commons is:issue "1008.0718"','per_page':100}),
 'issue_chains_paper':'https://api.github.com/search/issues?'+urlencode({'q':'repo:OpenRSI-Foundation/physics-commons is:issue "1403.7771"','per_page':100}),
}

def fetch(url):
    req=Request(url,headers={'User-Agent':'PC-16146-read-only-check','Accept':'application/json'})
    with urlopen(req,timeout=45) as response:
        raw=response.read()
        return json.loads(raw),hashlib.sha256(raw).hexdigest(),response.headers.get('Date')

def main():
    report={'checked_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
            'method':'Unauthenticated read-only GET; GitHub issue search has no state restriction.',
            'sources':{}}
    for name,url in SOURCES.items():
        try:
            obj,digest,date=fetch(url)
            entry={'url':url,'sha256':digest,'http_date':date}
            if name.startswith('issue_'):
                entry.update(total_count=obj.get('total_count'),incomplete_results=obj.get('incomplete_results'))
                if obj.get('total_count',0)>100: entry['warning']='More than 100 matches; first page only.'
                items=obj.get('items',[])
                def relevant(x):
                    text=(x.get('title','')+' '+(x.get('body') or '')).lower()
                    if re.search(r'\bpc[- ]0*16146\b',text): return True
                    if name=='issue_topic':
                        return bool(re.search(r'four[- ]sphere',text) and re.search(r'resonan|scatter|billiard|weyl',text))
                    if name=='issue_paper': return '1008.0718' in text
                    if name=='issue_chains_paper': return '1403.7771' in text
                    return False
                entry['relevant_items']=[{'number':x['number'],'title':x['title'],'state':x['state'],'url':x['html_url']} for x in items if relevant(x)]
            elif name=='contributions':
                entry['matches']=[{'issue':k,'problem':v.get('problem'),'url':v.get('url'),'result':v.get('result')}
                                  for k,v in obj.get('solutions',{}).items()
                                  if str(v.get('problem','')).lower() in ('pc-16146','pc-016146')]
            elif name=='records_index':
                entry['matches']=[x for x in obj.get('problems',[]) if str(x.get('id','')).lower() in ('pc-16146','pc-016146')]
            else:
                text=json.dumps(obj,ensure_ascii=False).lower()
                entry['literal_identifier_occurrences']={'PC-16146':text.count('pc-16146'),'PC-016146':text.count('pc-016146')}
            report['sources'][name]=entry
            print(name, 'OK',json.dumps({k:v for k,v in entry.items() if k in ('total_count','incomplete_results','matches','relevant_items','literal_identifier_occurrences','warning')},ensure_ascii=False))
        except (HTTPError,URLError,TimeoutError,ValueError) as exc:
            report['sources'][name]={'url':url,'error':type(exc).__name__+': '+str(exc)}
            print(name,'ERROR',type(exc).__name__,str(exc))
    Path('sources/recheck.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
    print('All responses are recorded in sources/recheck.json; errors are not treated as zero matches.')

if __name__=='__main__': main()
