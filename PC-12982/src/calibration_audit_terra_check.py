"""Independent witness and small-graph checks for calibration_audit_terra.py."""
import csv
import io
import itertools
import json
import tarfile
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

import mpmath as mp
import openpyxl

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / '.cache' / 'literature'
mp.mp.dps = 55
mp.iv.dps = 55


def read_originals():
    with tarfile.open(CACHE / 'mobile-src.tar.gz') as archive:
        book = openpyxl.load_workbook(io.BytesIO(archive.extractfile('data-scaling.xlsx').read()),
                                      read_only=True, data_only=True)
        try:
            rows = book['Completo'].iter_rows(min_row=2, max_row=101, max_col=28, values_only=True)
            phone = {int(r[0]): (int(r[4]), int(r[8]), Decimal(str(r[22]))) for r in rows}
        finally:
            book.close()

    def series(filename, variable, year):
        data = json.loads((CACHE / filename).read_text(encoding='utf-8'))
        entry, = (v for v in data if int(v['id']) == variable)
        result, = entry['resultados']
        return {int(r['localidade']['id']): Decimal(r['serie'][str(year)])
                for r in result['series'] if r['serie'][str(year)] != '...'}
    population = {2010: series('n2010.json', 93, 2010), 2013: series('est.json', 9324, 2013),
                  2019: series('est.json', 9324, 2019), 2022: series('n2022.json', 93, 2022)}
    return phone, population, series('a2019.json', 12749, 2019)


def strongly_connected(n, edges):
    def reaches_everyone(arcs):
        reached, todo = {0}, [0]
        while todo:
            vertex = todo.pop()
            for left, right in arcs:
                if left == vertex and right not in reached:
                    reached.add(right)
                    todo.append(right)
        return len(reached) == n
    return reaches_everyone(edges) and reaches_everyone([(v, u) for u, v in edges])


def exhaustive_small_graphs():
    checked = 0
    for n in range(2, 5):
        arcs = [(u, v) for u in range(n) for v in range(n) if u != v]
        for u in range(1, n):
            possibilities = defaultdict(set)
            for mask in range(1 << len(arcs)):
                edges = [edge for j, edge in enumerate(arcs) if mask & (1 << j)]
                if strongly_connected(n, edges):
                    sample = sum(left < u and right < u for left, right in edges)
                    possibilities[sample].add(len(edges))
            for sample in range(u-1, u*(u-1)+1):
                lower = max(n, sample+n-u+1)
                upper = sample+n*(n-1)-u*(u-1)
                assert possibilities[sample] == set(range(lower, upper+1))
                checked += 1
    star = [(0, 1), (1, 0), (0, 2), (2, 0), (0, 3), (3, 0)]
    assert strongly_connected(4, star)
    assert not any(all((cycle[j], cycle[(j+1) % 4]) in star for j in range(4))
                   for cycle in itertools.permutations(range(4)))
    print('Small strong graphs checked for n<=4, all sample sizes and L>=U-1:', checked)
    print('The four-vertex bidirectional star is strongly connected without a Hamilton cycle.')


def check_graph(n, u, sample, total):
    assert u-1 < sample <= u*(u-1)
    assert sample+n-u+1 <= total <= sample+n*(n-1)-u*(u-1)
    assert n >= 2*u and total >= sample+n
    assert total-sample-n <= (n-u)*(n-u-1)-(n-2*u)


def check():
    phone, population, areas = read_originals()
    interleaved_slacks = []
    with (ROOT / 'results' / 'calibration_audit_terra_witness.csv').open(encoding='utf-8', newline='') as stream:
        grouped = defaultdict(list)
        for row in csv.DictReader(stream):
            grouped[(int(row['control_year']), int(row['graph_year']))].append(row)
    with (ROOT / 'results' / 'calibration_audit_terra_thresholds.csv').open(encoding='utf-8', newline='') as stream:
        thresholds = {(int(r['control_year']), int(r['graph_year'])): r for r in csv.DictReader(stream)}
    assert len(grouped) == len(thresholds) == 7
    for years, rows in grouped.items():
        control, graph = years
        assert len(rows) == 99 and len({r['code'] for r in rows}) == 99
        design = mp.matrix([[1, mp.log(int(r['n_control'])), mp.log(mp.mpf(r['area2019']))] for r in rows])
        xtx = design.T * design
        h = design * mp.lu_solve(xtx, mp.matrix([0, 0, 1]))
        outcomes = {name: [] for name in ('before', 'at', 'negative', 'same_sample_negative', 'rho_before', 'rho_at',
                                         'center1000_before', 'center1000_at', 'guarantee_before',
                                         'guarantee_at', 'guarantee_rho_before', 'guarantee_rho_at')}
        jumps = {name: [] for name in ('R', 'rho', 'center1000', 'guarantee', 'guarantee_rho')}
        cutoff = {'R': Fraction(thresholds[years]['R_fraction']),
                  'rho': Fraction(thresholds[years]['rho_fraction']),
                  'center1000': Fraction(thresholds[years]['R_center1000_fraction']),
                  'guarantee': Fraction(thresholds[years]['R_guarantee_fraction']),
                  'guarantee_rho': Fraction(thresholds[years]['rho_guarantee_fraction'])}
        for index, row in enumerate(rows):
            code = int(row['code'])
            n, nc, u = int(row['n_graph']), int(row['n_control']), int(row['u'])
            census, original_u, original_w = phone[code]
            assert census == population[2010][code] and u == original_u and Decimal(row['w']) == original_w
            assert n == population[graph][code] and nc == population[control][code]
            assert Decimal(row['area2019']) == areas[code]
            cents = int(original_w*100)
            low = ((2*cents-1)*u+199)//200
            high = (2*cents+1)*u//200
            assert (int(row['sample_lower']), int(row['sample_upper'])) == (low, high)
            favorable = high if h[index] > 0 else low
            adverse = low if h[index] > 0 else high
            assert favorable == int(row['sample_favorable']) and adverse == int(row['sample_negative'])
            assert adverse == int(row['sample_guarantee'])
            assert abs(float(h[index])-float(row['fw_weight'])) < 1e-15
            for name in outcomes:
                total = int(row['T_'+name])
                sample = adverse if name == 'negative' or name.startswith('guarantee') else favorable
                check_graph(n, u, sample, total)
                interleaved_slacks.append((n-2*u, total-sample-n,
                    (n-u)*(n-u-1)-(n-2*u)-(total-sample-n)))
                outcomes[name].append(mp.log(mp.mpf(total)/n))
                center = 1000 if name.startswith('center1000') else 1
                ratio = Fraction(total*u, n*sample*center)
                if name.startswith('guarantee_rho'):
                    assert 1-cutoff['guarantee_rho'] <= ratio <= 1+cutoff['guarantee_rho']
                elif name.startswith('rho'):
                    assert 1-cutoff['rho'] <= ratio <= 1+cutoff['rho']
                else:
                    kind = ('center1000' if name.startswith('center1000') else
                            'guarantee' if name.startswith('guarantee') else 'R')
                    assert 1/cutoff[kind] <= ratio <= cutoff[kind]
            for kind, field, center in [('R', 'T_before', 1), ('rho', 'T_rho_before', 1),
                                        ('center1000', 'T_center1000_before', 1000),
                                        ('guarantee', 'T_guarantee_before', 1),
                                        ('guarantee_rho', 'T_guarantee_rho_before', 1)]:
                total = int(row[field])
                sample = adverse if kind.startswith('guarantee') else favorable
                if kind.endswith('rho'):
                    jump = (Fraction((total+1)*u, n*sample*center)-1 if h[index] > 0
                            else 1-Fraction((total-1)*u, n*sample*center))
                else:
                    jump = (Fraction((total+1)*u, n*sample*center) if h[index] > 0
                            else Fraction(n*sample*center, u*(total-1)))
                jumps[kind].append(jump)
            # Check endpoint completions for every L in the closed interval.
            # Both rounded linear expressions have slope > 1, so T(L)-L is
            # nondecreasing and these two endpoint capacity checks cover all L.
            factor, percent = cutoff['guarantee'], cutoff['guarantee_rho']
            assert n*factor.denominator > u*factor.numerator
            assert n*(percent.denominator-percent.numerator) > u*percent.denominator
            assert n*low*(factor.numerator**2-factor.denominator**2) >= u*factor.numerator*factor.denominator
            assert 2*n*low*percent.numerator >= u*percent.denominator
            for sample in (low, high):
                if h[index] > 0:
                    factor_total = n*sample*factor.numerator // (u*factor.denominator)
                    percent_total = n*sample*(percent.denominator+percent.numerator) // (u*percent.denominator)
                else:
                    a, b = n*sample*factor.denominator, u*factor.numerator
                    factor_total = (a+b-1)//b
                    a, b = n*sample*(percent.denominator-percent.numerator), u*percent.denominator
                    percent_total = (a+b-1)//b
                for total in (factor_total, percent_total):
                    check_graph(n, u, sample, total)
                fratio = Fraction(factor_total*u, n*sample)
                pratio = Fraction(percent_total*u, n*sample)
                assert 1/factor <= fratio <= factor
                assert 1-percent <= pratio <= 1+percent
        for kind in jumps:
            assert min(jumps[kind]) == cutoff[kind]
        coefficients = {name: mp.lu_solve(xtx, design.T * mp.matrix(values))[2]
                        for name, values in outcomes.items()}
        for prefix in ('', 'rho_', 'center1000_', 'guarantee_', 'guarantee_rho_'):
            assert coefficients[prefix+'before'] < 0 < coefficients[prefix+'at']
        assert coefficients['negative'] < 0 and coefficients['same_sample_negative'] < 0
        # Directed rounding encloses the regression coefficient itself, including
        # the logarithms of population, area and each integer mean degree.
        ix = [mp.iv.log(mp.iv.mpf(r['n_control'])) for r in rows]
        ia = [mp.iv.log(mp.iv.mpf(r['area2019'])) for r in rows]
        ixbar, iabar = mp.iv.fsum(ix)/len(ix), mp.iv.fsum(ia)/len(ia)
        ibeta = mp.iv.fsum((x-ixbar)*(a-iabar) for x, a in zip(ix, ia)) / mp.iv.fsum((x-ixbar)**2 for x in ix)
        residual = [(a-iabar) - ibeta*(x-ixbar) for x, a in zip(ix, ia)]
        ss = mp.iv.fsum(r*r for r in residual)
        assert ss.a > 0
        for coefficient, r in zip(h, residual):
            assert (coefficient > 0 and r.a > 0) or (coefficient < 0 and r.b < 0)
        interval_coefficients = {}
        for name in outcomes:
            logs = [mp.iv.log(mp.iv.mpf(row['T_'+name])/mp.iv.mpf(row['n_graph'])) for row in rows]
            interval_coefficients[name] = mp.iv.fsum(r*y for r, y in zip(residual, logs))/ss
        for prefix in ('', 'rho_', 'center1000_', 'guarantee_', 'guarantee_rho_'):
            assert interval_coefficients[prefix+'before'].b < 0
            assert interval_coefficients[prefix+'at'].a > 0
        assert interval_coefficients['negative'].b < 0 and interval_coefficients['same_sample_negative'].b < 0
        print('control,graph=', years, 'R before,at=', mp.nstr(coefficients['before'], 9),
              mp.nstr(coefficients['at'], 9), 'rho before,at=', mp.nstr(coefficients['rho_before'], 9),
              mp.nstr(coefficients['rho_at'], 9), 'center 1000 at=', mp.nstr(coefficients['center1000_at'], 9),
              'guaranteed R before,at=', mp.nstr(coefficients['guarantee_before'], 9),
              mp.nstr(coefficients['guarantee_at'], 9), 'same-sample negative=',
              mp.nstr(coefficients['same_sample_negative'], 9))
        print('  Directed-rounding intervals certify all area-weight and twelve slope signs.')
    print('Interleaved cycle checks=', len(interleaved_slacks),
          'minimum N-2U, T-L-N, unused outside-only capacity=',
          *(min(row[j] for row in interleaved_slacks) for j in range(3)))
    exhaustive_small_graphs()


if __name__ == '__main__':
    check()
