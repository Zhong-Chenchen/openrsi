"""Compare finite white-noise budget archives without merging sample paths."""
import argparse
import json
from pathlib import Path

OBS = ('C', 'B', 'S')
FILTERS = ('sharp', 'gaussian')
DEFAULT_K = (3, 4, 6, 12, 32, 40)


def load(path):
    data = json.loads(Path(path).read_text())
    rows = {(row['filter'], row['K'], row['observable']): row for row in data['rows']}
    return data, rows


def compare(name_a, file_a, name_b, file_b, cutoffs):
    a, ar = load(file_a)
    b, br = load(file_b)
    rows = []
    for kind in FILTERS:
        for K in cutoffs:
            for obs in OBS:
                key = (kind, K, obs)
                x, y = ar[key], br[key]
                mean_a, mean_b = x['mean'][3], y['mean'][3]
                se_a, se_b = x['se50'][3], y['se50'][3]
                rows.append(dict(filter=kind, K=K, observable=obs,
                                 mean_a=mean_a, mean_b=mean_b,
                                 difference=mean_b-mean_a,
                                 normalized_difference=(mean_b-mean_a)/
                                 (0.5*(a['global_summary']['A']+b['global_summary']['A'])),
                                 se50_a=se_a, se50_b=se_b,
                                 naive_combined_se=(se_a*se_a+se_b*se_b)**0.5,
                                 first_last_a=(x['first250'][3], x['last250'][3]),
                                 first_last_b=(y['first250'][3], y['last250'][3])))
    return dict(name_a=name_a, name_b=name_b,
                parameters_a=a['parameters'], parameters_b=b['parameters'],
                global_a=a['global_summary'], global_b=b['global_summary'], rows=rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--base', default='results/blocks_base.json')
    parser.add_argument('--fine', default='results/blocks_fine60.json')
    parser.add_argument('--half', default='results/blocks_halfdt.json')
    parser.add_argument('--output', default='results/resolution_compare.json')
    args = parser.parse_args()
    pairs = [
        compare('M40_dt001_seed164101', args.base,
                'M60_dt001_seed164101', args.fine, DEFAULT_K),
        compare('M40_dt001_seed164101', args.base,
                'M40_dt0005_seed164102', args.half, DEFAULT_K),
    ]
    out = dict(cutoffs=DEFAULT_K, pairs=pairs,
               note='Naive combined block errors are descriptive only. The M40/M60 pair shares the forcing seed but has different nonlinear state paths. The half-step pair uses an independent seed.')
    Path(args.output).write_text(json.dumps(out, indent=2, allow_nan=False)+'\n')
    for pair in pairs:
        print(pair['name_a'], 'vs', pair['name_b'])
        for row in pair['rows']:
            if row['filter']=='sharp' and row['K'] in (3, 4, 6, 12) and row['observable'] in OBS:
                print(row['K'], row['observable'], f"diff={row['difference']:.6g}",
                      f"naive_se={row['naive_combined_se']:.6g}")


if __name__ == '__main__':
    main()
