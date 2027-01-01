from pathlib import Path

for path in sorted((Path(__file__).resolve().parents[1] / 'sources/raw').glob('*_summary.txt')):
    rows = []
    for line in path.read_text().splitlines():
        parts = line.split(', ', 8)
        if len(parts) < 9:
            continue
        message, energy = parts[1], parts[2]
        if message and energy != 'None' and 'Ionic convergence reached: False' not in message:
            rows.append(line)
    if rows:
        print(path.name, len(rows))
        for row in rows:
            print(row)
