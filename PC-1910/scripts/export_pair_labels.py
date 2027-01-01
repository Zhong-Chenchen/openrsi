"""Rebuild the small label tables from the hash-checked original datasets."""
import argparse
import csv
import io
from pathlib import Path

from score import checked_panel
from structures import jarvis_records, mp_records
from uniform import formation, unary_energies


OUTPUT = Path('evidence/pairwise')


def encoded(rows, fields):
    buffer = io.StringIO(newline='')
    writer = csv.DictWriter(buffer, fieldnames=fields, lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return buffer.getvalue().encode()


def save_or_check(path, content, write):
    if path.exists():
        if path.read_bytes() != content:
            raise ValueError(f'{path} differs from the source-derived table')
    elif write:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
    else:
        raise FileNotFoundError(path)
    print(f'{path}: source join and bytes PASS')


def main(write):
    jarvis = checked_panel('J5')
    uniform = checked_panel('U5')
    assert list(jarvis.rows) == list(uniform.rows)
    source = jarvis_records()
    unary = unary_energies()
    rows = []
    for k, index in enumerate(jarvis.rows):
        record = source[index]
        jarvis.check_record(k, record['jid'], record['atoms']['elements'])
        rows.append(dict(row=int(index), native=format(record['formation_energy_peratom'], '.17g'),
                         uniform=format(formation(record, unary), '.17g')))
    save_or_check(OUTPUT / 'labels-J5.csv', encoded(rows, ['row', 'native', 'uniform']), write)

    panel = checked_panel('M5')
    lookup = {int(index): k for k, index in enumerate(panel.rows)}
    rows = []
    for index, (structure, label) in enumerate(mp_records()):
        if index in lookup:
            k = lookup[index]
            elements = [site['species'][0]['element'] for site in structure['sites']]
            panel.check_record(k, f'MProw-{index}', elements)
            rows.append(dict(row=index, native=format(label, '.17g')))
    assert len(rows) == len(panel.rows)
    save_or_check(OUTPUT / 'labels-M5.csv', encoded(rows, ['row', 'native']), write)
    print('J5 rows', len(jarvis.rows), 'M5 rows', len(panel.rows))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true', help='create absent tables')
    main(parser.parse_args().write)
