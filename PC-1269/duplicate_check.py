#!/usr/bin/env python3
"""Read-only PC-1269 duplicate check against public indexes and GitHub issues."""
import datetime
import hashlib
import json
import re
import urllib.parse
import urllib.request

BASE = 'https://openrsi.foundation/openrsi-physics/'
PATTERN = re.compile(r'PC[- ]0*1269(?!\d)', re.I)
SOURCES = {
    'accepted': BASE + 'data/commons_contributions.json',
    'records_index': BASE + 'data/records/index.json',
    'threads_graph': BASE + 'data/records/graph.json',
    'results': BASE + 'data/commons/results.json',
}


def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'PC-1269-review/1.0',
                                                'Accept': 'application/vnd.github+json'})
    with urllib.request.urlopen(req, timeout=90) as response:
        return response.read()


def search_json(value):
    if isinstance(value, dict):
        return [(str(k), v) for k, v in value.items() if PATTERN.search(json.dumps(v, ensure_ascii=False))
                or PATTERN.search(str(k))]
    if isinstance(value, list):
        return [(str(i), v) for i, v in enumerate(value) if PATTERN.search(json.dumps(v, ensure_ascii=False))]
    return []


def main():
    report = {'checked_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'sources': {}}
    data = {}
    for name, url in SOURCES.items():
        raw = get(url)
        data[name] = json.loads(raw)
        report['sources'][name] = {'url': url, 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}
    accepted = [(key, val) for key,val in data['accepted']['solutions'].items()
                if PATTERN.fullmatch(str(val.get('problem','')).strip())]
    report['accepted_solutions'] = [{'id': key, 'problem': val.get('problem'),
                                     'result': val.get('result'), 'url': val.get('url')}
                                    for key,val in accepted]
    report['records_index_matches'] = search_json(data['records_index']['problems'])
    report['graph_thread_matches'] = search_json(data['threads_graph']['threads'])
    report['graph_edge_matches'] = search_json(data['threads_graph']['edges'])
    for key in ('problems','rows'):
        report[f'results_{key}_matches'] = search_json(data['results'][key])
    report['github'] = {}
    for phrase in ('"PC-1269"', '"PC-001269"', '"Chandler wobble"'):
        query = {'q': f'repo:OpenRSI-Foundation/physics-commons is:issue {phrase}', 'per_page': 100}
        url = 'https://api.github.com/search/issues?' + urllib.parse.urlencode(query)
        response = json.loads(get(url))
        if response.get('incomplete_results') or response['total_count'] > len(response['items']):
            raise RuntimeError(f'incomplete GitHub search: {phrase}')
        report['github'][phrase] = {'total': response['total_count'],
            'issues': [{'number': x['number'], 'state': x['state'], 'title': x['title'],
                        'url': x['html_url'],
                        'literal_pc1269_in_title_or_body': bool(PATTERN.search(x['title']+'\n'+str(x.get('body') or '')))}
                       for x in response['items']]}
    with open('results/duplicate-check.json','w') as out:
        json.dump(report,out,indent=2,ensure_ascii=False)
        out.write('\n')
    print(json.dumps(report,indent=2,ensure_ascii=False))


if __name__ == '__main__':
    main()
