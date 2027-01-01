"""Exact support changes and sampling bounds under uniform H-free subsets."""
import json
from fractions import Fraction
from math import comb, exp, log1p
from pathlib import Path

import numpy as np

from feature_support import table


def absence(population, support, sample):
    # C(N-K,n)/C(N,n) = product_{j=0}^{K-1} [1-n/(N-j)].
    if sample > population - support:
        return {'probability': 0, 'log10': None}
    j = np.arange(support, dtype=float)
    value = float(np.log1p(-sample/(population-j)).sum())
    return {'probability': exp(value), 'log10': round(float(value / np.log(10)), 6)}


def union_certificates(population, sizes, elements, columns, drop_last):
    # Bound simultaneous failures with integer inequalities. The first epoch
    # of each run already sees at least the number of complete batches below.
    all_runs = [(s['csv_n'], s['sampling_seeds']) for s in sizes if s['fraction'] >= .01]
    large_runs = [(n, r) for n, r in all_runs if n >= 265210]
    seen = lambda n: n - n % 16 if drop_last else n
    runs = sum(r for _, r in all_runs)
    smallest = seen(min(n for n, _ in all_runs))
    available = [k for k in columns.values() if k]
    common = [k for z, k in elements.items() if z not in ('36', '54')]
    # The event K is absent has probability at most (1 - K/N)^n.
    for kinds, exponent in ((available, 681), (common, 35)):
        lhs = runs * len(kinds) * (population - min(kinds))**smallest
        assert lhs * 10**exponent < population**smallest
    rare_bound = Fraction(0)
    for n, r in large_runs:
        for z in ('36', '54'):
            k = elements[z]
            rare_bound += r * Fraction(comb(population - seen(n), k), comb(population, k))
    total = rare_bound + Fraction(1, 10**35)
    assert total < Fraction(694, 1_000_000)
    return dict(drop_last=drop_last, runs_1pct_up=runs, minimum_seen=smallest,
                channel_union_strict_upper='1e-681', common_elements_union_strict_upper='1e-35',
                runs_33pct_up=sum(r for _, r in large_runs),
                rare_elements_sum_33pct_up=float(rare_bound),
                all_elements_union_strict_upper_33pct_up='0.000694')


def main():
    root = Path('local/oqmd')
    ptr, z, has_h = (np.load(root / (name + '.npy'), mmap_mode='r') for name in ('ptr','z','has_h'))
    elements = json.loads(Path('results/population.json').read_text())['source_elements']
    features = table(Path('local/web/jarvis.whl'))
    sizes = json.loads(Path('results/splits.json').read_text())['sizes']
    m = int((~has_h).sum())
    # A crystal carrying several copies or species is counted once per event.
    selector = np.zeros(101, dtype=bool)
    element_counts = {}
    for elem in elements:
        count = np.logical_or.reduceat(z == elem, ptr[:-1])
        element_counts[str(elem)] = int((count & ~has_h).sum())
    channel_counts = {}
    for col in np.flatnonzero(features[0, :-1]):
        selector[1:] = features[:, col] > 0
        count = np.logical_or.reduceat(selector[z], ptr[:-1])
        channel_counts[str(col)] = int((count & ~has_h).sum())
    # Union bounds do not need independent fitted models. Scaling by R is
    # valid whenever each of the R draws has a uniform size-n marginal.
    output = []
    positive_columns = [k for k in channel_counts.values() if k]
    for row in sizes:
        n = row['csv_n']
        r = row['sampling_seeds']
        rare = {str(e): absence(m, element_counts[str(e)], n) for e in [36, 54]}
        # Bound the very common events with (1-K/N)^n instead of summing
        # many tiny hypergeometric probabilities. Report log10 even if it
        # would underflow. Use the least supported group in each union.
        common = min(v for e,v in element_counts.items() if e not in ('36','54'))
        channel = min(positive_columns)
        n_common = len(elements) - 2
        log_common = n * log1p(-common/m) + np.log(n_common * r)
        log_channel = n * log1p(-channel/m) + np.log(len(positive_columns) * r)
        upper = r*sum(v['probability'] for v in rare.values()) + exp(log_common)
        output.append(dict(n=n, runs=r, krypton_xenon_per_run=rare,
                           missing_element_union_upper=min(1.0, float(upper)),
                           log10_common_union_upper=float(log_common / np.log(10)),
                           log10_active_channel_union_upper=float(log_channel / np.log(10))))
    certificates = [union_certificates(m, sizes, element_counts, channel_counts, drop)
                    for drop in (False, True)]
    print(json.dumps(dict(source_n=m, crystals_by_z=element_counts,
                          crystals_by_h_active_column=channel_counts, sampling=output,
                          simultaneous_certificates=certificates), indent=2))


if __name__ == '__main__':
    main()
