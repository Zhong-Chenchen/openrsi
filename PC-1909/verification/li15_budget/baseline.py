"""Direct comparison to Cheon et al. arXiv:2012.02920v3, Table 1, Li15Si4 rows."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / 'sources/raw'
# Columns in Table 1: jobs completed, converged without error, no ionic convergence,
# other VASP errors, mean number of steps to converge, maximum allowed ionic steps.
TABLE = {
    'default': (4916, 4299, 548, 69, 812.51, 2000),
    'fa': (798, 675, 114, 9, 787.60, 2000),
    'k': (799, 678, 112, 9, 820.59, 2000),
    'k2': (800, 690, 100, 10, 853.69, 2000),
    'p': (800, 781, 8, 11, 525.45, 2000),
}


def path_for(arm, folder=RAW):
    suffix = '' if arm == 'default' else '_' + arm
    return folder / f'Li15Si4_02{suffix}_summary.txt'


def classify(fields):
    message, energy = fields[1:3]
    if message == '':
        assert energy.endswith(' eV') and fields[8].isdigit()
        return 'clean'
    if 'Ionic convergence reached: False' in message:
        assert 'Electronic convergence reached: True' in message
        assert fields[8] == '2000'
        return 'ionic_limit'
    if 'Electronic convergence reached: False' in message:
        return 'electronic_false'
    if message == 'error':
        return 'error'
    assert energy == 'None'
    return 'partial'


def read_arm(arm, folder=RAW):
    rows = {}
    for line in path_for(arm, folder).read_text().splitlines():
        fields = line.split(', ')
        assert len(fields) == 9 and fields[0] not in rows
        assert fields[0].startswith('Li15Si4_02_')
        rows[fields[0]] = fields
    return rows


if __name__ == '__main__':
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else RAW
    for arm, expected in TABLE.items():
        path = path_for(arm, folder)
        rows = read_arm(arm, folder)
        frequencies = Counter(classify(row) for row in rows.values())
        steps = [int(row[8]) for row in rows.values() if classify(row) == 'clean']
        assert min(steps) >= 1 and max(steps) <= 2000
        mean = sum(steps) / len(steps)
        counts = (len(rows), len(steps), frequencies['ionic_limit'],
                  len(rows) - len(steps) - frequencies['ionic_limit'])
        print(path.name, sha256(path.read_bytes()).hexdigest())
        print('counts', counts, 'published', expected[:4], 'mean', format(mean, '.8f'),
              'published', expected[4], 'difference', format(mean - expected[4], '+.8f'))
        print('statuses', dict(sorted(frequencies.items())))
        assert counts == expected[:4]
