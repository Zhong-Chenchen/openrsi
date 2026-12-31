#!/usr/bin/env python3
"""Print a related public issue and its comments for a read-only overlap review."""
import argparse
import json
from urllib.request import Request, urlopen

def read(url):
    with urlopen(Request(url, headers={'User-Agent': 'PC7403-overlap-review/1.0',
                                       'Accept': 'application/json'}), timeout=60) as r:
        return json.load(r)

parser = argparse.ArgumentParser()
parser.add_argument('ids', type=int, nargs='*', default=[15107])
args = parser.parse_args()
for issue_id in args.ids:
    issue = read(f'https://api.github.com/repos/OpenRSI-Foundation/physics-commons/issues/{issue_id}')
    print('ISSUE', issue['number'], issue['state'], issue['title'], issue['html_url'])
    print('CREATED', issue['created_at'], 'UPDATED', issue['updated_at'])
    print('BODY\n', issue.get('body') or '')
    for page in range(1, (issue['comments']+99)//100+1):
        for comment in read(issue['comments_url']+f'?per_page=100&page={page}'):
            print('COMMENT', comment['created_at'], '\n', comment.get('body') or '')
