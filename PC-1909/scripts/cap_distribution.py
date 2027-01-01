from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

for path in sorted((ROOT / 'sources/raw').glob('*_summary.txt')):
    caps = Counter()
    for line in path.read_text().splitlines():
        parts = line.split(', ', 8)
        if len(parts) < 9 or 'Ionic convergence reached: False' not in parts[1]:
            continue
        try:
            steps = int(float(parts[8]))
        except ValueError:
            continue
        caps[steps] += 1
    if caps:
        print(path.stem.replace('_summary', ''), ','.join(f'{k}:{caps[k]}' for k in sorted(caps)))
