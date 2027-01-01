"""Does the near-hull release supply repeated, higher-order formulas?"""
from collections import Counter
import csv
import math
from pathlib import Path
import re

from baseline import check_file


SUMMARY = Path('.cache/data/gnome.csv')
DIGEST = 'c37bffb9dd6c51d38d259a2d340ecf796194729f656d474828512390db1ff0c9'


def composition(text):
    items = re.findall(r'([A-Z][a-z]?)([0-9]+)', text)
    if ''.join(s + n for s, n in items) != text:
        raise ValueError(f'Unexpected stoichiometry {text}')
    counts = {s: int(n) for s, n in items}
    if len(counts) != len(items) or min(counts.values()) < 1:
        raise ValueError(text)
    g = math.gcd(*counts.values())
    return tuple((s, n // g) for s, n in sorted(counts.items())), sum(counts.values())


def inventory():
    check_file(SUMMARY, DIGEST)
    with SUMMARY.open() as f:
        for row in csv.DictReader(f):
            key, n = composition(row['Composition'])
            if n != int(row['NSites']):
                raise ValueError(row['MaterialId'])
            yield row['MaterialId'], key, n


if __name__ == '__main__':
    counts = Counter()
    sizes = Counter()
    ids = set()
    for identifier, key, count in inventory():
        if identifier in ids:
            raise ValueError('Duplicate ID')
        ids.add(identifier)
        sizes[len(key)] += 1
        counts[key] += 1
    print('rows', len(ids), 'formulas', len(counts), 'by order', dict(sorted(sizes.items())))
    for order in (4, 5):
        multi = [v for k, v in counts.items() if v > 1 and
                 (len(k) == order or (order == 5 and len(k) > 5))]
        print('order', order, 'repeated formulas', len(multi), 'test rows', sum(multi),
              'max multiplicity', max(multi, default=0))
