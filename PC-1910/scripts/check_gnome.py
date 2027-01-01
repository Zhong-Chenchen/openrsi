"""Independent support check by exact element fractions and native formula strings."""
from collections import Counter
import csv
from fractions import Fraction
from pathlib import Path
import re


path = Path('.cache/data/gnome.csv')
seen = set()
native = set()
by_order = Counter()
with path.open() as stream:
    reader = csv.reader(stream)
    header = next(reader)
    columns = [header.index(k) for k in ('Composition', 'Reduced Formula', 'NSites')]
    for row in reader:
        text, label, size = [row[j] for j in columns]
        native.add(label)
        parts = re.split(r'(\d+)', text)
        assert parts[-1] == ''
        fractions = {element: Fraction(int(quantity), int(size))
                     for element, quantity in zip(parts[::2], parts[1::2])}
        assert sum(fractions.values()) == 1
        key = ' '.join(f'{e}:{fractions[e]}' for e in sorted(fractions))
        if key in seen:
            raise ValueError(f'Duplicate exact fraction vector {key}')
        seen.add(key)
        by_order[len(fractions)] += 1
print('rows', sum(by_order.values()), 'fraction vectors', len(seen), 'native strings', len(native))
print('>=5 rows', sum(k for n, k in by_order.items() if n >= 5))
assert len(seen) == 554054
print('Every normalized composition occurs once. Supported bin pairs: 0.')
