"""Compare all per-cap quantities shared by the two Li15Si4 implementations."""
from csv import DictReader
from pathlib import Path

HERE = Path(__file__).resolve().parent
# Local repository layout stores the independent replay beside this folder.
OTHER = HERE.parent / 'li15_budget_independent' / 'budget_curves.csv'
LABELS = {'all': 'all', 'units1': 'formula_units_1', 'units2': 'formula_units_2'}
LABELS.update({f'block{b}': f'ID_{b}xxxxx' for b in range(8)})
CONTROLS = {'default': 'default', 'fa': 'Li+CG', 'k': 'k=0.5', 'k2': 'k=1.0'}

with OTHER.open(newline='') as f:
    independent = {(row['group'], row['cap']): row for row in DictReader(f)}
assert len(independent) == 22000
with (HERE / 'curves.csv').open(newline='') as f:
    for row in DictReader(f):
        other = independent.pop((LABELS[row['stratum']], row['cap']))
        assert row['n'] == other['n']
        assert row['p_lower'] == other['potim_observed']
        diff = []
        for name, tag in CONTROLS.items():
            assert row[name + '_lower'] == other[tag + '_observed']
            assert row[name + '_upper'] == other[tag + '_upper']
            margin = int(row['p_lower']) - int(row[name + '_upper'])
            assert margin == int(other[tag + '_margin'])
            diff.append(margin)
        assert min(diff) == int(row['p_lower_minus_max_control_upper'])
        assert (min(diff) > 0) == bool(int(other['all_four_strict']))
assert not independent
print('Matched all 22,000 group-cap rows, all four control envelopes, POTIM counts and margins.')
