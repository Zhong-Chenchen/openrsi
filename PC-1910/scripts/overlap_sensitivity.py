"""Repeat the MP paired gap contrast after excluding JARVIS test formulas."""
import csv
from pathlib import Path
import random


ROOT = Path(__file__).resolve().parents[1]


def read(path):
    with (ROOT / path).open(newline='', encoding='utf-8') as src:
        return list(csv.DictReader(src))


def quantile(values, probability):
    values = sorted(values)
    x = (len(values)-1)*probability
    i = int(x)
    return values[i]*(1-(x-i)) + values[min(i+1, len(values)-1)]*(x-i)


def main():
    jarvis = {r['formula'] for r in read('evidence/coverage/J5.csv')}
    mp = read('evidence/coverage/M5.csv')
    shared = [r for r in mp if r['formula'] in jarvis]
    print('M5 test overlapping J5 test:', len(shared), 'rows,',
          len({r['formula'] for r in shared}), 'formulas')
    data = read('evidence/pairwise/per-formula.csv')
    for endpoint in ('20000', '55000', 'change'):
        rows = [r for r in data if r['task'] == 'M5' and r['cohort'] == 'LLxHH'
                and r['seed'] == 'ensemble' and r['endpoint'] == endpoint
                and r['metric'] == 'zero_minus_graph_gap_mae' and r['formula'] not in jarvis]
        values = [float(r['value']) for r in rows]
        n = len(values)
        rng = random.Random(19101231)
        samples = [sum(values[rng.randrange(n)] for _ in range(n))/n for _ in range(10000)]
        loo = [(sum(values)-x)/(n-1) for x in values]
        print('M5 excluding J5 test formulas', endpoint, 'formulas', n,
              'pairs', sum(int(r['pairs']) for r in rows),
              'gain', f'{sum(values)/n:.6f}',
              '95% interval', f'[{quantile(samples,.025):.6f},{quantile(samples,.975):.6f}]',
              'leave-one-out', f'[{min(loo):.6f},{max(loo):.6f}]')


if __name__ == '__main__':
    main()
