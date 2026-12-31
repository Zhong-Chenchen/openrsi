"""Integer calibration thresholds using only the checked cached public inputs."""
import csv
import io
import json
import tarfile
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

import mpmath as mp
import numpy as np
import openpyxl

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / '.cache' / 'literature'
mp.mp.dps = 55


def read_data():
    remaining = {'mobile-src.tar.gz', 'n2010.json', 'n2022.json', 'est.json', 'a2019.json'}
    with (ROOT / 'inputs.tsv').open(encoding='utf-8') as stream:
        for source in csv.DictReader(stream, delimiter='\t'):
            if source['filename'] in remaining:
                assert sha256((CACHE / source['filename']).read_bytes()).hexdigest() == source['sha256']
                remaining.remove(source['filename'])
    assert not remaining
    with tarfile.open(CACHE / 'mobile-src.tar.gz') as archive:
        book = openpyxl.load_workbook(io.BytesIO(archive.extractfile('data-scaling.xlsx').read()),
                                      read_only=True, data_only=True)
        try:
            rows = book['Completo'].iter_rows(max_row=101, max_col=28, values_only=True)
            header = next(rows)
            records = [dict(zip(header, row)) for row in rows]
        finally:
            book.close()

    def ibge(filename, var, year):
        raw = json.loads((CACHE / filename).read_text(encoding='utf-8'), parse_float=Decimal)
        variable, = (entry for entry in raw if int(entry['id']) == var)
        result, = variable['resultados']
        assert all(c['categoria'] == {'0': 'Total'} for c in result['classificacoes'])
        return {int(row['localidade']['id']): Decimal(row['serie'][str(year)])
                for row in result['series'] if row['serie'][str(year)] != '...'}

    pop = {2010: ibge('n2010.json', 93, 2010), 2013: ibge('est.json', 9324, 2013),
           2019: ibge('est.json', 9324, 2019), 2022: ibge('n2022.json', 93, 2022)}
    area = ibge('a2019.json', 12749, 2019)
    assert len(records) == 100
    selected = [r for r in records if pop[2010][r['Code']] == r['Population 2010']]
    assert {r['Code'] for r in records} - {r['Code'] for r in selected} == {2303501}
    selected.sort(key=lambda row: row['Code'])
    assert len(selected) == 99
    cities = []
    for row in selected:
        code = int(row['Code'])
        cents = Decimal(str(row['K'])) * 100
        assert cents == int(cents)
        cities.append({'code': code, 'name': row['City'], 'u': int(row['Users']),
                       'cents': int(cents), 'area': area[code],
                       'n': {year: int(values[code]) for year, values in pop.items()}})
    return cities


def counts(city, convention):
    u, cents = city['u'], city['cents']
    lower, upper = (2*cents-1)*u, (2*cents+1)*u
    if convention == 'open' or (convention == 'half_even' and cents % 2):
        return lower // 200 + 1, (upper - 1) // 200
    assert convention in ('closed', 'half_even')
    return (lower + 199) // 200, upper // 200


def area_weights(cities, year):
    x = [mp.log(city['n'][year]) for city in cities]
    a = [mp.log(mp.mpf(str(city['area']))) for city in cities]
    xbar, abar = mp.fsum(x)/len(x), mp.fsum(a)/len(a)
    beta = mp.fsum((xx-xbar)*(aa-abar) for xx, aa in zip(x, a)) / mp.fsum((xx-xbar)**2 for xx in x)
    residual = [(aa-abar) - beta*(xx-xbar) for xx, aa in zip(x, a)]
    ss = mp.fsum(value**2 for value in residual)
    h = [value/ss for value in residual]
    assert abs(mp.fsum(h)) < mp.mpf('1e-50')
    assert abs(mp.fsum(value*xx for value, xx in zip(h, x))) < mp.mpf('1e-48')
    return h


def ceil_div(a, b):
    return -(-a // b)


class Sensitivity:
    def __init__(self, cities, control_year, graph_year, convention='closed', center=1,
                 favorable_samples=True):
        self.cities = cities
        self.center = center
        self.hmp = area_weights(cities, control_year)
        self.h = np.array([float(value) for value in self.hmp])
        self.near_zero = {}
        self.rows = []
        for city, coefficient in zip(cities, self.h):
            n, u = city['n'][graph_year], city['u']
            lo, hi = counts(city, convention)
            assert 1 < u < n and u-1 < lo <= hi <= u*(u-1)
            sample = ((hi if coefficient > 0 else lo) if favorable_samples
                      else (lo if coefficient > 0 else hi))
            self.rows.append((n, u, lo, hi, sample, coefficient))

    def totals(self, value, mode='R', upper=True, same_sample=False):
        p, q = value.numerator, value.denominator
        totals, samples = [], []
        for n, u, lo, hi, favorable, coefficient in self.rows:
            increasing = coefficient > 0
            maximize_degree = increasing == upper
            sample = favorable if upper or same_sample else (lo if increasing else hi)
            c = self.center
            if mode == 'R':
                total = ((n*sample*c*p) // (u*q) if maximize_degree
                         else ceil_div(n*sample*c*q, u*p))
            elif mode == 'rho':
                assert 0 <= p < q
                total = ((n*sample*c*(q+p)) // (u*q) if maximize_degree
                         else ceil_div(n*sample*c*(q-p), u*q))
            else:
                raise ValueError(mode)
            graph_low = max(n, sample+n-u+1)
            graph_high = sample+n*(n-1)-u*(u-1)
            assert graph_low <= total <= graph_high
            # An interleaved N-cycle avoids all fixed sample arcs. The remaining
            # edges can be chosen only between the unsampled vertices.
            assert n >= 2*u
            assert total >= sample+n
            assert total-sample-n <= (n-u)*(n-u-1)-(n-2*u)
            if mode == 'R':
                assert total*u*q <= n*sample*c*p and total*u*p >= n*sample*c*q
            else:
                assert total*u*q <= n*sample*c*(q+p) and total*u*q >= n*sample*c*(q-p)
            totals.append(total)
            samples.append(sample)
        return totals, samples

    def exact_slope(self, totals):
        return mp.fsum(h*mp.log(mp.mpf(total)/row[0])
                       for h, total, row in zip(self.hmp, totals, self.rows))

    def slope(self, totals):
        value = float(self.h @ np.log([total/row[0] for total, row in zip(totals, self.rows)]))
        if abs(value) < 1e-11:
            key = tuple(totals)
            if key not in self.near_zero:
                self.near_zero[key] = self.exact_slope(totals)
            return self.near_zero[key]
        return value

    def next_jump(self, lower, totals, mode):
        candidates = []
        for row, total in zip(self.rows, totals):
            n, u, lo, hi, sample, coefficient = row
            c = self.center
            if mode == 'R':
                candidate = (Fraction((total+1)*u, n*sample*c) if coefficient > 0
                             else Fraction(n*sample*c, u*(total-1)))
            else:
                candidate = (Fraction((total+1)*u, n*sample*c)-1 if coefficient > 0
                             else 1-Fraction((total-1)*u, n*sample*c))
            if candidate > lower:
                candidates.append(candidate)
        assert candidates
        return min(candidates)

    def threshold(self, mode='R'):
        lower, upper = ((Fraction(1005, 1000), Fraction(11, 10)) if mode == 'R'
                        else (Fraction(5, 1000), Fraction(1, 10)))
        assert self.slope(self.totals(lower, mode)[0]) < 0
        assert self.slope(self.totals(upper, mode)[0]) > 0
        for _ in range(85):
            middle = (lower+upper)/2
            if self.slope(self.totals(middle, mode)[0]) < 0:
                lower = middle
            else:
                upper = middle
        before, _ = self.totals(lower, mode)
        value = self.next_jump(lower, before, mode)
        assert lower < value <= upper
        at, samples = self.totals(value, mode)
        before_slope, at_slope = self.exact_slope(before), self.exact_slope(at)
        assert before_slope < 0 <= at_slope
        negative, negative_samples = self.totals(value, mode, upper=False)
        negative_slope = self.exact_slope(negative)
        assert negative_slope < 0
        return {'value': value, 'before': before, 'at': at, 'samples': samples,
                'negative': negative, 'negative_samples': negative_samples,
                'before_slope': before_slope, 'at_slope': at_slope, 'negative_slope': negative_slope}

    def continuous(self):
        ell1 = mp.fsum(abs(value) for value in self.hmp)
        favorable_int = mp.fsum(h*mp.log(mp.mpf(row[4])/row[1])
                                for h, row in zip(self.hmp, self.rows))
        favorable_real = mp.fsum(
            h*mp.log(mp.mpf(city['cents'])/100 + (mp.mpf('.005') if h > 0 else -mp.mpf('.005')))
            for h, city in zip(self.hmp, self.cities))
        delta_int, delta_real = -favorable_int/ell1, -favorable_real/ell1
        return {'l1': ell1, 'base_int': favorable_int, 'base_real': favorable_real,
                'R_int': mp.exp(delta_int), 'R_real': mp.exp(delta_real),
                'rho_int': mp.tanh(delta_int), 'rho_real': mp.tanh(delta_real)}


def main():
    cities = read_data()
    print('99 exact-code cities; 2019 municipal urbanized area; natural logarithms')
    print('Results condition on exact reported area, directed simple graph, closed W rounding.')
    print('R constrains 1/R <= (T/N)/(center*L/U) <= R, center=1 unless printed.')
    print('rho constrains 1-rho <= (T/N)/(L/U) <= 1+rho.')
    print('The threshold is the first count-level nonnegative slope, not an assertion of an exactly zero count-level slope.')
    fields = ['control_year', 'graph_year', 'code', 'city', 'n_control', 'n_graph', 'u', 'w', 'area2019',
              'fw_weight', 'sample_lower', 'sample_upper', 'sample_favorable', 'T_before',
              'T_at', 'ratio_before', 'ratio_at', 'sample_negative', 'T_negative', 'ratio_negative',
              'T_rho_before', 'T_rho_at', 'T_center1000_before', 'T_center1000_at',
              'T_same_sample_negative', 'ratio_same_sample_negative',
              'sample_guarantee', 'T_guarantee_before', 'T_guarantee_at',
              'T_guarantee_rho_before', 'T_guarantee_rho_at']
    witness, summaries = [], []
    cases = [(2010, 2010), (2013, 2010), (2013, 2013), (2019, 2010),
             (2019, 2019), (2022, 2010), (2022, 2022)]
    for control, graph in cases:
        study = Sensitivity(cities, control, graph)
        continuous = study.continuous()
        result, rho = study.threshold(), study.threshold('rho')
        centered = Sensitivity(cities, control, graph, center=1000).threshold()
        guaranteed_study = Sensitivity(cities, control, graph, favorable_samples=False)
        guaranteed, guaranteed_rho = guaranteed_study.threshold(), guaranteed_study.threshold('rho')
        same_sample_negative, _ = study.totals(result['value'], upper=False, same_sample=True)
        same_sample_slope = study.exact_slope(same_sample_negative)
        assert same_sample_slope < 0
        print(f'control={control} graph={graph} L1={mp.nstr(continuous["l1"], 14)}')
        print('  continuous W R=', mp.nstr(continuous['R_real'], 16),
              'integer L, continuous T R=', mp.nstr(continuous['R_int'], 16),
              'integer L,T R=', format(float(result['value']), '.15f'))
        print('  exact R=', str(result['value']), 'pre-slope=', mp.nstr(result['before_slope'], 12),
              'at-slope=', mp.nstr(result['at_slope'], 12),
              'opposite-slope=', mp.nstr(result['negative_slope'], 12),
              'same-sample-opposite-slope=', mp.nstr(same_sample_slope, 12))
        print('  integer symmetric rho=', format(float(rho['value']), '.15f'),
              'continuous rho=', mp.nstr(continuous['rho_int'], 16), 'exact rho=', str(rho['value']),
              'pre-slope=', mp.nstr(rho['before_slope'], 12), 'at-slope=', mp.nstr(rho['at_slope'], 12))
        print('  common center 1000 count-level R=', format(float(centered['value']), '.15f'),
              'exact R=', str(centered['value']), 'continuous free-center lower bound=',
              mp.nstr(continuous['R_int'], 16), 'at-slope=', mp.nstr(centered['at_slope'], 12))
        print('  all compatible fixed sample counts R=', format(float(guaranteed['value']), '.15f'),
              'exact R=', str(guaranteed['value']), 'before=', mp.nstr(guaranteed['before_slope'], 12),
              'at=', mp.nstr(guaranteed['at_slope'], 12),
              'rho=', format(float(guaranteed_rho['value']), '.15f'),
              'exact rho=', str(guaranteed_rho['value']))
        summaries.append({'control_year': control, 'graph_year': graph,
                          'R_fraction': str(result['value']), 'rho_fraction': str(rho['value']),
                          'R_center1000_fraction': str(centered['value']),
                          'R_guarantee_fraction': str(guaranteed['value']),
                          'rho_guarantee_fraction': str(guaranteed_rho['value']),
                          'R_continuous_sample': mp.nstr(continuous['R_real'], 25),
                          'R_continuous_total': mp.nstr(continuous['R_int'], 25),
                          'rho_continuous_total': mp.nstr(continuous['rho_int'], 25)})
        for index, (city, row) in enumerate(zip(cities, study.rows)):
            n, u, lo, hi, sample, coefficient = row
            before, at, neg = result['before'][index], result['at'][index], result['negative'][index]
            neg_sample = result['negative_samples'][index]
            witness.append({'control_year': control, 'graph_year': graph, 'code': city['code'],
                            'city': city['name'], 'n_control': city['n'][control],
                            'n_graph': n, 'u': u, 'w': f"{city['cents']/100:.2f}",
                            'area2019': city['area'], 'fw_weight': f'{coefficient:.17g}',
                            'sample_lower': lo, 'sample_upper': hi, 'sample_favorable': sample,
                            'T_before': before, 'T_at': at, 'ratio_before': f'{before*u/(n*sample):.17g}',
                            'ratio_at': f'{at*u/(n*sample):.17g}', 'sample_negative': neg_sample,
                            'T_negative': neg, 'ratio_negative': f'{neg*u/(n*neg_sample):.17g}',
                            'T_rho_before': rho['before'][index], 'T_rho_at': rho['at'][index],
                            'T_center1000_before': centered['before'][index],
                            'T_center1000_at': centered['at'][index],
                            'T_same_sample_negative': same_sample_negative[index],
                            'ratio_same_sample_negative': f'{same_sample_negative[index]*u/(n*sample):.17g}',
                            'sample_guarantee': guaranteed['samples'][index],
                            'T_guarantee_before': guaranteed['before'][index],
                            'T_guarantee_at': guaranteed['at'][index],
                            'T_guarantee_rho_before': guaranteed_rho['before'][index],
                            'T_guarantee_rho_at': guaranteed_rho['at'][index]})
            # Verify the fixed-topology construction at both ends of every
            # compatible L interval. T(L)-L is monotone between endpoints.
            factor = guaranteed['value']
            percent = guaranteed_rho['value']
            assert n*factor.denominator > u*factor.numerator
            assert n*(percent.denominator-percent.numerator) > u*percent.denominator
            # The full calibration interval for T has width >= 1 even at L=lo.
            # Therefore the chosen floor/ceil count stays inside it for every L.
            assert (n*lo*(factor.numerator**2-factor.denominator**2)
                    >= u*factor.numerator*factor.denominator)
            assert 2*n*lo*percent.numerator >= u*percent.denominator
            for fixed_sample in (lo, hi):
                factor_total = ((n*fixed_sample*factor.numerator)//(u*factor.denominator)
                                if coefficient > 0 else
                                ceil_div(n*fixed_sample*factor.denominator, u*factor.numerator))
                percent_total = ((n*fixed_sample*(percent.denominator+percent.numerator))
                                 // (u*percent.denominator) if coefficient > 0 else
                                 ceil_div(n*fixed_sample*(percent.denominator-percent.numerator),
                                          u*percent.denominator))
                for total in (factor_total, percent_total):
                    assert n >= 2*u and total >= fixed_sample+n
                    assert total-fixed_sample-n <= (n-u)*(n-u-1)-(n-2*u)
    print('Rounding endpoints changed from closed:',
          {kind: sum(counts(city, kind) != counts(city, 'closed') for city in cities)
           for kind in ('half_even', 'open')})
    for city in cities:
        if counts(city, 'open') != counts(city, 'closed'):
            print('Changed rounding city:', city['code'], city['name'], 'reported W=', city['cents']/100,
                  'closed=', counts(city, 'closed'), 'open=', counts(city, 'open'))
    for convention in ('half_even', 'open'):
        for year in (2010, 2013, 2019, 2022):
            study = Sensitivity(cities, year, year, convention)
            result = study.threshold()
            print(f'rounding={convention} control=graph={year} R={float(result["value"]):.15f}')
    with (ROOT / 'results' / 'calibration_audit_terra_witness.csv').open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator='\n')
        writer.writeheader()
        writer.writerows(witness)
    with (ROOT / 'results' / 'calibration_audit_terra_thresholds.csv').open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=summaries[0].keys(), lineterminator='\n')
        writer.writeheader()
        writer.writerows(summaries)
    print('Witness rows written:', len(witness))


if __name__ == '__main__':
    main()
