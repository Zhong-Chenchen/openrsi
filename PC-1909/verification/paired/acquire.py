"""Construct a fixed, ordered inventory, then fetch it using the prior audited downloader."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PREV = Path('verification/trajectory_followup').resolve()
sys.path[:0] = [str(PREV), str(PREV.parent / 'li15_budget')]
from baseline import read_arm, classify
import fetch

RAW = Path('sources/raw/paired')
EVENTS = HERE / 'acquisition.jsonl'
VALID = ('clean', 'ionic_limit')


def inventory():
    old = {r['identifier'] for r in csv.DictReader((PREV / 'selection.csv').open())}
    default, p = read_arm('default'), read_arm('p')
    rows = []
    for identifier in sorted(p):
        a = classify(default[identifier]) if identifier in default else 'absent'
        b = classify(p[identifier])
        suf = 'data/02_' + identifier.split('_')[-1] + '.json'
        base = 'https://storage.googleapis.com/gresearch/crystal-relaxations/Li15Si4_02'
        rows.append(dict(identifier=identifier, default=a, p=b, prior=int(identifier in old),
                         paired=int(a in VALID and b in VALID), policy=int(b in VALID),
                         default_url=base + '/' + suf, p_url=base + '_p/' + suf))
    assert len(rows) == 800 and sum(row['paired'] for row in rows) == 770
    assert sum(row['prior'] for row in rows) == 23 and sum(row['policy'] for row in rows) == 789
    return rows


def raw_path(row, arm):
    folder = fetch.DEST if row['prior'] else RAW
    return folder / (row['identifier'] + '_' + arm + '.json')


def work(rows):
    for row in rows:
        if not row['prior'] and row['paired'] and row['default'] != 'clean':
            yield row, 'default'
            yield row, 'p'
    for row in rows:
        if not row['prior'] and row['policy'] and (row['default'] == 'clean' or not row['paired']):
            yield row, 'p'
    for row in rows:
        if not row['prior'] and row['paired'] and row['default'] == 'clean':
            yield row, 'default'


def retrieve(job):
    row, arm = job
    fetch.fetch_one(row['identifier'], arm, row[arm + '_url'])


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--fetch', action='store_true')
    cli.add_argument('--workers', type=int, default=4)
    args = cli.parse_args()
    rows = inventory()
    path = HERE / 'inventory.csv'
    with path.open('w', newline='') as f:
        writer = csv.DictWriter(f, rows[0].keys(), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    print(sha256(path.read_bytes()).hexdigest(), Counter((r['default'], r['p']) for r in rows))
    jobs = list(work(rows))
    assert len(jobs) == len(set((r['identifier'], a) for r, a in jobs)) == 1513
    if args.fetch:
        RAW.mkdir(parents=True, exist_ok=True)
        fetch.DEST, fetch.EVENTS = RAW, EVENTS
        verified = {}
        if EVENTS.exists():
            for line in EVENTS.read_text().splitlines():
                event = json.loads(line)
                if event['event'] in ('verified', 'verified_existing'):
                    verified[event['id'], event['arm']] = event['sha256']
        todo = []
        for row, arm in jobs:
            file = RAW / (row['identifier'] + '_' + arm + '.json')
            if file.exists() and (row['identifier'], arm) in verified:
                assert fetch.checksum(file, 'sha256').hex() == verified[row['identifier'], arm]
            else:
                todo.append((row, arm))
        fetch.emit(dict(event='start', pending=len(todo), workers=args.workers, total=len(jobs)))
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            list(pool.map(retrieve, todo))
        fetch.emit(dict(event='finished', attempted=len(todo), total=len(jobs)))
