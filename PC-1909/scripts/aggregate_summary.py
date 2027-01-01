from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]

def classify(line):
    p = [x.strip() for x in line.split(', ', 8)]
    if len(p) < 9:
        return 'unparsed_line'
    msg, energy = p[1], p[2]
    if 'Ionic convergence reached: False' in msg:
        return 'ionic_right_censored'
    if 'Electronic convergence reached: False' in msg:
        return 'electronic_false'
    if msg.strip() == 'error':
        return 'job_error'
    if energy == 'None':
        return 'malformed_or_partial'
    if msg:
        return 'warning_finite_energy'
    return 'converged'

rows = []
for path in sorted((ROOT / 'sources/raw').glob('*_summary.txt')):
    counts = Counter(classify(line) for line in path.read_text().splitlines() if line.strip())
    row = [path.stem.replace('_summary', ''), sum(counts.values()),
           counts['converged'], counts['ionic_right_censored'],
           counts['electronic_false'], counts['malformed_or_partial'],
           counts['warning_finite_energy'], counts['job_error'],
           counts['unparsed_line']]
    rows.append(row)
print('composition,total_rows,converged,ionic_right_censored,electronic_false,malformed_or_partial,warning_finite_energy,job_error,unparsed_line')
for row in rows:
    print(','.join(map(str, row)))
print()
print('TOTAL', [sum(row[i] for row in rows) for i in range(1, 9)])
for family, names in {
    'Li-Si': [r for r in rows if r[0].startswith('Li') and 'O' not in r[0]],
    'Li-O': [r for r in rows if 'O1' in r[0] and 'Si' not in r[0]],
    'Li-Si-O': [r for r in rows if r[0].startswith('Li') and 'Si' in r[0] and 'O' in r[0]],
    'Si-O': [r for r in rows if r[0].startswith('SiO2')],
}.items():
    print(family, [sum(row[i] for row in names) for i in range(1, 9)])
