"""Check the PDF via error-bar geometry, quadrature, and LP witnesses only."""
import csv
import tempfile
import json
from pathlib import Path
import re
import subprocess

import numpy as np


ROOT = Path(__file__).resolve().parents[1]


def errorbars():
    content = subprocess.check_output(['qpdf', '--show-object=9', '--filtered-stream-data',
                                       str(ROOT/'data/raw/edd.pdf')]).decode('latin1')
    segments = content.split(' re W n ')[1:]
    pattern = r'([-0-9.]+) ([-0-9.]+) m\s+([-0-9.]+) ([-0-9.]+) l\s+S'
    for i in range(4):
        horizontal, vertical = [np.array(re.findall(pattern, seg), float)
                                for seg in segments[4*i:4*i+2]]
        assert horizontal.shape == vertical.shape == (41, 4)
        np.testing.assert_array_equal(vertical[:, 0], vertical[:, 2])
        np.testing.assert_array_equal(horizontal[:, 1], horizontal[:, 3])
        # Major ticks labelled -2.5 and 0.5, -1 and 0.5 in the top-left panel.
        x = (vertical[:, 0] - 279*(i%2) - 70.638093) * 3/(335.511511-70.638093) - 2.5
        y = (horizontal[:, 1] + 194.04*(i//2) - 256.837138)*1.5/(410.026612-256.837138) - 1
        yield x, y


def read_csv(name):
    with (ROOT / 'data' / name).open() as f:
        return list(csv.DictReader(f))


def verify_weights(c, x, y, names, record, executable):
    """Exhaust all vertices below the reported root and verify one above it."""
    assert len(x) == 28
    lo, hi = record['first_nonnegative']
    assert 0 <= hi-lo < 1e-8
    # Allow for independent tick and error-bar rounding in the PDF.
    data = np.stack([c-c.mean(), x-x.mean(), y-y.mean()], axis=1)
    request = str(lo-1e-5) + '\n' + '\n'.join(' '.join(map(str, r)) for r in data)
    value = subprocess.check_output([executable], input=request, text=True)
    assert float(value) < 0
    weights = np.sqrt(np.where(np.isin(names, record['witness_high']), hi+1e-5, 1))
    fit = np.linalg.lstsq(weights[:, None]*np.c_[np.ones(len(c)), c, x], weights*y, rcond=None)
    assert fit[2] == 3 and fit[0][2] > 0
    print('268435456 corners, max signed statistic below:', value.strip(), 'upper slope:', fit[0][2])


def check(executable):
    results = json.loads((ROOT/'results/paired_masses.json').read_text())
    rows = read_csv('agn_table.csv')
    sig = {r['name']: float(r['sigma_km_s']) for r in read_csv('sigma_proxy.csv')}
    sigma = np.array([sig.get(r['name'], np.nan) for r in rows])
    obs = np.isfinite(sigma)
    assert [r['name'] for r in rows if r['name'] not in sig] == results['missing']

    def values(field):
        return np.array([float(r[field]) for r in rows])

    z = values('z')
    nodes, weights = np.polynomial.legendre.leggauss(48)
    zz = z[:, None]*(nodes+1)/2
    distance = (1+z)*299792.458/70 * (z/2) * ((.7 + .3*(1+zz)**3)**(-.5) @ weights)
    convert = np.log10(4*np.pi*(distance*3.0856775814913673e24)**2)
    proxy = values('logF_5100') + convert + np.log10(9.26/1.26e38) - 8.53 - 4.53*np.log10(sigma/200)
    observations = list(errorbars())
    residuals = []
    for i, key in enumerate(['Ha_Ha', 'Ha_5100', 'Hb_Ha', 'Hb_5100']):
        line, control = key.split('_')
        x, y = observations[i]
        rank_x, rank_y = [np.argsort(np.argsort(u)) for u in (x, y)]
        assert abs(np.corrcoef(rank_x, rank_y)[0, 1] - results['figure']['rho'][i]) < 1e-12
        c = values('logF_'+control) + convert - 44
        lag = np.log10(values('tau_'+line))
        for label, mask, column in [('rm41', np.ones(len(c), bool), x),
                                    ('rm28', obs, x), ('sigma28', obs, proxy)]:
            fit = np.linalg.lstsq(np.c_[np.ones(sum(mask)), c[mask], column[mask]],
                                  lag[mask], rcond=None)
            assert fit[2] == 3
            assert abs(fit[0][2] - results['panels'][key][label]) < 3e-8
        for label, column in [('rm', x), ('stellar', proxy)]:
            record = results['panels'][key]['selection'][label]
            names = np.array([r['name'] for r in rows])[obs]
            verify_weights(c[obs], column[obs], lag[obs], names, record, executable)
            print(key, label, 'first weight ratio', record['first_nonnegative'])
        # Any completion retains this non-collinear subset, so the FWL
        # denominator is bounded below by the observed residual sum of squares.
        rss = np.sum((proxy[obs] - np.polyval(np.polyfit(c[obs], proxy[obs], 1), c[obs]))**2)
        assert rss > 0.1
        print(key, 'denominator lower bound', rss)
        residuals.append(lag - np.polyval(np.polyfit(c, lag, 1), c))
    print('Independent error-bar coordinates, 4 ranks and 12 controlled slopes passed.')
    residuals = np.array(residuals)
    for name, x in [('Ha', observations[0][0]), ('Hb', observations[2][0]),
                    ('mean', np.mean([u[0] for u in observations], axis=0))]:
        cert = results['completion'][name]
        d = np.asarray(cert['missing_loglambda_shifts'])
        w = np.asarray(cert['dual_weights'])
        threshold = cert['joint_threshold']
        baseline = np.where(obs, proxy, x)
        completed = baseline.copy()
        completed[~obs] += d
        assert max(abs(d)) <= threshold + 1e-9
        assert min(residuals @ completed) > -2e-7
        assert min(w) >= 0 and abs(sum(w)-1) < 1e-9
        dual = -(w @ residuals @ baseline) / abs((w @ residuals)[~obs]).sum()
        assert abs(threshold-dual) < 2e-8
        print(name, 'upper', threshold, 'lower from independent measurements', dual)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder)/'verify'
        subprocess.run(['g++', '-O3', '-std=c++17', str(ROOT/'src/all_vertices.cpp'),
                        '-o', str(path)], check=True)
        check(path)
