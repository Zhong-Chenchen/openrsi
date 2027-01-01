"""Summarize the read-only official and GitHub PC-1909 refresh."""
import json
import re
from pathlib import Path

HERE=Path(__file__).resolve().parent
RAW=HERE.parents[1]/'sources'/'raw'/'trajectory_followup_refresh'
accepted=json.loads((RAW/'accepted.json').read_text(encoding='utf-8'))
solutions=accepted.get('solutions',{})
solutions=solutions.values() if isinstance(solutions,dict) else solutions
match=re.compile(r'(?i)\bPC-0*1909\b')
prior=[{'problem':s.get('problem'),'url':s.get('url')} for s in solutions if match.search(str(s.get('problem','')))]
search=json.loads((RAW/'search.json').read_text(encoding='utf-8'))
issues=[]
for item in search.get('items',[]):
    text=item.get('title','')+' '+str(item.get('body') or '')
    if match.search(text):
        issues.append({'number':item['number'],'title':item['title'],'state':item['state'],'url':item['html_url']})
issue=json.loads((RAW/'issue17784.json').read_text(encoding='utf-8'))
comments=json.loads((RAW/'comments17784.json').read_text(encoding='utf-8'))
decision=[{'created_at':c['created_at'],'body':c['body']} for c in comments if 'pc-intake:decision' in c['body']]
out={'accepted_export_exact_matches':prior,
     'record_index_mentions':len(match.findall((RAW/'index.json').read_text(encoding='utf-8'))),
     'record_graph_mentions':len(match.findall((RAW/'graph.json').read_text(encoding='utf-8'))),
     'search_total_count':search['total_count'],'search_incomplete':search['incomplete_results'],
     'search_literal_matches':issues,
     'issue17784':{'state':issue['state'],'labels':[label['name'] for label in issue['labels']],
                   'comments_reported':issue['comments'],'comments_read':len(comments),'decisions':decision}}
print(json.dumps(out,indent=2,ensure_ascii=False))
