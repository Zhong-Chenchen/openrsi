from pathlib import Path

for filename in ['sources/raw/SiO2_03_summary.txt',
                 'sources/raw/Li4Si1O4_01_summary.txt',
                 'sources/raw/Li13Si4_02_summary.txt']:
    print()
    print(filename)
    shown = {'electronic': 0, 'ionic': 0, 'converged': 0}
    for line in Path(filename).read_text().splitlines():
        parts = line.split(', ', 8)
        if len(parts) < 9:
            continue
        message, energy = parts[1], parts[2]
        if 'Electronic convergence reached: False' in message:
            kind = 'electronic'
        elif 'Ionic convergence reached: False' in message:
            kind = 'ionic'
        elif energy != 'None':
            kind = 'converged'
        else:
            continue
        if shown[kind] < 3:
            print(kind, line)
            shown[kind] += 1
        if all(value >= 3 for value in shown.values()):
            break
