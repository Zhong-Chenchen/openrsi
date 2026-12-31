"""Deterministic falsification checks for the integer witness certificate."""
import csv
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from count_bound import person_certificate, propose
from reproduce import rejoin


def reject(x, y, lo, hi):
    try:
        person_certificate(x, y, lo, hi, '1.12')
    except ValueError as error:
        print('rejected:', error)
    else:
        raise AssertionError('Invalid certificate accepted')


def main():
    x, y, _, _, fips, *_ = rejoin()
    with (HERE / 'witnesses.csv').open() as f:
        tables = {int(r['msa_fips']): (int(r['below']), int(r['above'])) for r in csv.DictReader(f)}
    assert set(fips) == tables.keys()
    lo, hi = map(list, zip(*(tables[k] for k in fips)))
    report = json.loads((HERE / 'results.json').read_text())
    assert person_certificate(x, y, lo, hi, '1.12') == report['person']
    for side, z in [('below', lo), ('above', hi)]:
        slope = math.fsum((j-k) * math.log(i) for i, j, k in zip(x, y, z))
        intercept = math.fsum(math.lgamma(k + 1) - math.lgamma(j + 1) for j, k in zip(y, z))
        ratio = 1.12 * slope + intercept
        assert ratio < report['person'][side]['log_ratio_upper']
        print(side, 'total', sum(z), 'delta S', slope, 'log ratio', ratio)
    reject(x, y, hi, lo)
    reject(x, y, [0] + lo[1:], hi)
    reject(x, y, [lo[0] + 1] + lo[1:], hi)
    reject(x, y, [lo[0] + 0.5] + lo[1:], hi)
    # Synthetic test of optional nonnegative counts, independent of all GDP evidence.
    sample_x, sample_y = [1, 2, 4], [0, 100, 0]
    a, b = (propose(sample_x, 100, beta, reserve=0) for beta in (-0.1, 0.1))
    result = person_certificate(sample_x, sample_y, a, b, '0', allow_zeros=True)
    # Uniform probabilities maximize the middle-category probability, since t+1/t >= 2.
    assert 100 * math.log(1 / 3) <= result['log_probability_upper'] < 0
    print('synthetic three-cell zero-count check', result['log_probability_upper'])


if __name__ == '__main__':
    main()
