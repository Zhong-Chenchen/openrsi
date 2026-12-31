#!/usr/bin/env python3
"""Read-only final Physics Commons and GitHub prior-work refresh."""
import concurrent.futures
import datetime as dt
import hashlib
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path('.private/prior_refresh')
BASE = 'https://openrsi.foundation/openrsi-physics/'


def search(query):
    return 'https://api.github.com/search/issues?' + urllib.parse.urlencode({'q': query, 'per_page': 100})


URLS = {
    'accepted': BASE+'data/commons_contributions.json',
    'record_index': BASE+'data/records/index.json',
    'thread_graph': BASE+'data/records/graph.json',
    'result_index': BASE+'data/commons/results.json',
    'issues_pc': search('repo:OpenRSI-Foundation/physics-commons is:issue "PC-15986"'),
    'issues_pc_padded': search('repo:OpenRSI-Foundation/physics-commons is:issue "PC-015986"'),
    'issues_settlement': search('repo:OpenRSI-Foundation/physics-commons is:issue "settlement scaling"'),
    'issues_bettencourt': search('repo:OpenRSI-Foundation/physics-commons is:issue "Bettencourt"'),
    'prior_8638': 'https://api.github.com/repos/OpenRSI-Foundation/physics-commons/issues/8638',
    'prior_16189': 'https://api.github.com/repos/OpenRSI-Foundation/physics-commons/issues/16189'}
PATTERN = re.compile(r'PC-0*15986\b', re.I)


def retrieve(item):
    key, url = item
    when = dt.datetime.now(dt.timezone.utc).isoformat()
    entry = {'url': url, 'started_utc': when}
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'PC15986-prior-work-review',
                                                   'Accept': 'application/vnd.github+json'})
        with urllib.request.urlopen(req, timeout=50) as response:
            content = response.read()
            entry['http_status'] = response.status
        data = json.loads(content)
        ROOT.mkdir(parents=True, exist_ok=True)
        (ROOT/(key+'.json')).write_bytes(content)
        entry['bytes'] = len(content)
        entry['sha256'] = hashlib.sha256(content).hexdigest()
        if key == 'accepted':
            solutions = data['solutions']
            matches = [v for v in solutions.values() if PATTERN.search(str(v.get('problem', '')))]
            entry['solution_count'] = len(solutions)
            entry['target_solutions'] = [{'issue': v.get('issue'), 'url': v.get('url')} for v in matches]
            terms = re.compile(r'settlement scaling|bettencourt|urban scaling', re.I)
            candidates = [v for v in solutions.values() if terms.search(json.dumps(v, ensure_ascii=False))]
            entry['semantic_candidates'] = [{'issue': v.get('issue'), 'problem': v.get('problem'),
                                              'url': v.get('url')}
                                             for v in candidates]
        elif key.startswith('issues_'):
            entry['total_count'] = data['total_count']
            entry['incomplete_results'] = data['incomplete_results']
            entry['items'] = [{'number': a['number'], 'title': a['title'],
                               'state': a['state'], 'url': a['html_url']} for a in data['items']]
        elif key.startswith('prior_'):
            entry['issue'] = {'number': data['number'], 'title': data['title'],
                              'state': data['state'], 'url': data['html_url'],
                              'body_characters': len(data.get('body') or ''),
                              'mentions_target': bool(PATTERN.search(data.get('body') or ''))}
        else:
            text = json.dumps(data, ensure_ascii=False)
            entry['target_literal_occurrences'] = len(PATTERN.findall(text))
        entry['finished_utc'] = dt.datetime.now(dt.timezone.utc).isoformat()
    except Exception as exc:
        entry['error'] = str(exc)
        entry['finished_utc'] = dt.datetime.now(dt.timezone.utc).isoformat()
    return key, entry


def main():
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        out = dict(pool.map(retrieve, URLS.items()))
    print(json.dumps(out, indent=2, ensure_ascii=False))
    if any('error' in value for value in out.values()):
        sys.exit(1)


if __name__ == '__main__':
    main()
