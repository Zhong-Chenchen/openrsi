#!/usr/bin/env python3
"""Validate the local issue-form structure and reproducibility entry points."""
from pathlib import Path
import re

root = Path(__file__).resolve().parents[1]
draft = root / 'issue.md'
labels = ['Problem', 'Which open part does this address?', 'Earlier submissions this builds on',
          'Result', 'Claim', 'Checker verdict', 'Materials', 'AI trajectory', 'Sources used',
          'Tools used', 'AI models and settings', 'Harness', 'Approximate AI working time',
          'Tokens or cost', 'Contributors', 'Notes', 'Confirmation', 'Credit consent']
for path in ('README.md', 'submission/README.md', 'data/README.md', 'derivation.md',
             'check_output.txt', 'log.md', 'results/proof_audit.md', 'results/coupled_summary.csv'):
    assert (root/path).is_file(), path
if draft.is_file():
    issue = draft.read_text()
    assert issue.startswith('# [PC-7403] Solution: ')
    assert re.findall(r'^### (.+)$', issue, re.MULTILINE) == labels
    assert issue.count('- [ ]') == 4 and '- [x]' not in issue.lower()
    assert 'Chen Zhong | Wuhan University | | | solver' in issue
    assert 'no checking program for this problem' in issue
    result = issue.split('### Result\n', 1)[1].split('\n### Claim', 1)[0].strip()
    sentences = re.split(r'(?<=[.!?])\s+(?=[A-Z])', result)
    assert 1 <= len(sentences) <= 3, len(sentences)
    print(f'PASS 18 exact issue headings, {len(sentences)} Result sentences, four unticked boxes, contributor and local entry points')
else:
    print('PASS local entry points in a materials-only checkout. Issue text is maintained separately.')
