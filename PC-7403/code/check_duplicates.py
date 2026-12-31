#!/usr/bin/env python3
"""Read-only snapshot or live check of accepted results, records, threads and issues."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
from urllib.parse import urlencode
from urllib.request import Request, urlopen

BASE = 'https://openrsi.foundation/openrsi-physics/'
SNAPSHOT = Path('../research/submission-refresh/round5')
parser = argparse.ArgumentParser()
parser.add_argument('--online', action='store_true')
parser.add_argument('--broad', action='store_true', help='also query generic Vicsek; may hit GitHub search limits')
args = parser.parse_args()


def fetch(url):
    request = Request(url, headers={'User-Agent': 'PC7403-read-only-literature-audit/1.0',
                                   'Accept': 'application/json'})
    with urlopen(request, timeout=90) as response:
        return json.load(response)


def get(name, url):
    if args.online:
        return fetch(url)
    with (SNAPSHOT/name).open() as f:
        return json.load(f)


def match(text):
    return str(text).upper() in ('PC-7403', 'PC-007403')


print('UTC', datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'))
print('mode', 'online' if args.online else 'provided snapshot')
accepted = get('accepted.json', BASE+'data/commons_contributions.json')
index = get('index.json', BASE+'data/records/index.json')
graph = get('graph.json', BASE+'data/records/graph.json')
results = get('results.json', BASE+'data/commons/results.json')
solutions = [s for s in accepted['solutions'].values() if match(s.get('problem', ''))]
record = [p for p in index['problems'] if match(p.get('id', ''))]
indices = [i for i, p in enumerate(results['problems']) if match(p[0])]
rows = [r for r in results['rows'] if r[1] in indices]
threads = [t for t in graph['threads'] if t.get('p') in indices]
print('accepted_solutions', len(solutions), json.dumps(solutions, ensure_ascii=False))
print('record_index', len(record), json.dumps(record, ensure_ascii=False))
print('results_problem_indices', indices)
print('results_rows', len(rows), json.dumps(rows, ensure_ascii=False))
print('graph_threads', len(threads), json.dumps(threads, ensure_ascii=False))
if solutions or record or rows or threads:
    raise RuntimeError('Relevant accepted material exists; read it before claiming novelty')
if args.online:
    reviewed = {}
    phrases = ('PC-7403', 'PC-007403', '7403', 'rotating Vicsek', 'microflock')
    if args.broad:
        phrases += ('Vicsek',)
    for phrase in phrases:
        q = urlencode({'q': f'repo:OpenRSI-Foundation/physics-commons is:issue "{phrase}"',
                       'per_page': 100})
        issues = fetch('https://api.github.com/search/issues?'+q)
        hits = [(i['number'], i['state'], i['title'], i['html_url']) for i in issues['items']]
        print('github_all_states', phrase, 'total', issues['total_count'],
              'incomplete', issues.get('incomplete_results'), 'items', json.dumps(hits, ensure_ascii=False))
        if issues.get('incomplete_results') or issues['total_count'] > len(hits):
            raise RuntimeError('GitHub issue search incomplete')
        for item in issues['items']:
            if phrase == 'Vicsek' and item['number'] not in (15107, 8929, 11302):
                # Broad non-target hits were screened by title and body; exact
                # target searches also cover comments across all issue states.
                other_text = (item.get('title') or '')+'\n'+(item.get('body') or '')
                if re.search(r'PC-0*7403\b|\bmicroflock\w*\b|rotating\s+Vicsek', other_text, re.IGNORECASE):
                    raise RuntimeError(f'Broad issue {item["number"]} needs substantive review')
                print('broad_title_body_screened', item['number'])
                continue
            # The GitHub search matches issue numbers and comments too; read the
            # entire issue and every comment before classifying a broad hit.
            if item['number'] not in reviewed:
                issue = fetch(item['url'])
                fragments = [issue.get('title') or '', issue.get('body') or '']
                comment_count = issue.get('comments', 0)
                for page in range(1, (comment_count+99)//100+1):
                    fragments.extend(c.get('body') or '' for c in fetch(issue['comments_url']+f'?per_page=100&page={page}'))
                reviewed[item['number']] = issue, fragments
            issue, fragments = reviewed[item['number']]
            comment_count = issue.get('comments', 0)
            text = '\n'.join(fragments)
            terms = [term for term, pattern in [
                ('PC-7403', r'PC-0*7403\b'), ('Vicsek', r'\bVicsek\b'),
                ('microflock', r'\bmicroflock\w*\b'), ('macrodroplet', r'\bmacro.?droplet\w*\b')]
                if re.search(pattern, text, re.IGNORECASE)]
            contexts = [re.sub(r'\s+', ' ', text[max(0, m.start()-45):m.end()+45])
                        for m in list(re.finditer('7403', text, re.IGNORECASE))[:3]]
            print('reviewed_issue', issue['number'], 'comments', comment_count,
                  'problem_terms', terms, '7403_contexts', json.dumps(contexts, ensure_ascii=False))
            if issue['number'] == 15107 and phrase in ('rotating Vicsek', 'microflock', 'Vicsek') and 'PC-7403' not in terms:
                print('classification related_PC7405_read_issue_comments_and_pinned_solution; claims not independently accepted')
                continue
            if issue['number'] in (8929, 11302) and phrase == 'Vicsek' and 'PC-7403' not in terms:
                print('classification related_accepted_PC90714_or_PC2092_read_issue_comments_and_pinned_material')
                continue
            if terms or phrase != '7403':
                raise RuntimeError('Relevant issue search hit requires individual substantive review')
else:
    issues = get('issues-7403.json', '')
    print('snapshot_all_states_query_time', issues.get('checked_utc'))
    print('snapshot_all_states_total', issues['total_count'],
          'incomplete', issues.get('incomplete_results'), 'literal_matches', issues.get('literal_matches'))
    if issues['total_count'] or issues.get('incomplete_results'):
        raise RuntimeError('Relevant or incomplete snapshot issue search')
print('PASS no matching PC-7403 accepted results, records, threads or issue-number hits; related broad hits reviewed')
