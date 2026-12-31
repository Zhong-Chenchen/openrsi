#!/usr/bin/env python3
"""Check material consistency; validate the separately stored issue only on request."""
import argparse
import ast
import json
import re
from pathlib import Path

HEADINGS = ['Problem', 'Which open part does this address?', 'Earlier submissions this builds on',
            'Result', 'Claim', 'Checker verdict', 'Materials', 'AI trajectory', 'Sources used',
            'Tools used', 'AI models and settings', 'Harness', 'Approximate AI working time',
            'Tokens or cost', 'Contributors', 'Notes', 'Confirmation', 'Credit consent']


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--check-issue', action='store_true',
                        help='also validate the separately maintained issue.md draft')
    args = parser.parse_args()
    issue_status = 'not requested'
    if args.check_issue:
        issue = Path('issue.md').read_text()
        assert issue.startswith('# [PC-15986] Solution: ')
        assert re.findall(r'^### (.+)$', issue, re.M) == HEADINGS
        assert issue.count('- [ ]') == 4
        assert 'no checking program for this problem' in issue
        assert 'Chen Zhong | Wuhan University | | | solver' in issue
        issue_status = 'passed: 18 sections and four unchecked confirmations'
    for p in Path('scripts').glob('*.py'):
        ast.parse(p.read_text())
    roads = json.loads(Path('results/roads_summary.json').read_text())
    taxi = json.loads(Path('results/nyc_proxy.json').read_text())
    gdp = json.loads(Path('results/gdp_bounds.json').read_text())
    finite = json.loads(Path('results/finite_tree.json').read_text())
    assert roads['graph']['source_features'] == 8333
    assert roads['groups']['development']['routes'] == 4668
    assert roads['groups']['holdout']['routes'] == 1825
    assert taxi['audit']['baseline_rows'] == 2726359
    assert gdp['observations'] == 381 and gdp['groups']['holdout']['metros'] == 91
    assert abs(gdp['bound'][0]-7/6) < 1e-15 and abs(gdp['bound'][1]-1.25) < 1e-15
    assert abs(finite['cases']['H1_b2']['finite_curve_ols_slope_on_observed_population_design']
               -1.1480287692073605) < 1e-12
    assert 'cross_domain_geolife_only' not in gdp
    forbidden = re.compile(re.escape('/'+'home'+'/') + r'[^\s"\']+')
    scanned = 0
    for p in Path('.').rglob('*'):
        if not p.is_file() or any(x in p.parts for x in ('.git', '.private', '__pycache__')):
            continue
        if p.name == 'check_output.txt':
            continue
        try:
            text = p.read_text()
        except (UnicodeDecodeError, OSError):
            continue
        assert not forbidden.search(text), 'absolute home path in '+str(p)
        scanned += 1
    print(json.dumps({'optional_issue_check': issue_status,
                      'road_routes': 6493, 'taxi_baseline_records': 2726359,
                      'gdp_metros': 381, 'holdout_metros': 91,
                      'text_files_scanned_for_absolute_home_paths': scanned,
                      'result_consistency': 'passed'}, indent=2))


if __name__ == '__main__':
    main()
