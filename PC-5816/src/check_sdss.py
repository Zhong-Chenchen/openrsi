"""Rebuild the SDSS-RM velocity-dispersion matches from Shen et al. Table 1."""
import argparse
import csv
import hashlib
from pathlib import Path
import struct
import urllib.request


ROOT = Path(__file__).resolve().parents[1]
URL = 'https://ariel.astro.illinois.edu/sdssrm/paper_data/Shen_2015_msigma/table1_apj.fits'
SHA = '1b28d14d68ad39a2328be9749b96eba253c5ab7b213051e236b4767ff9af7555'


def read_fits(data):
    # This is a reader for a single hash-pinned BINTABLE. The 27 columns
    # include five long spectral arrays between Z and the scalar measurements.
    assert hashlib.sha256(data).hexdigest() == SHA
    cards = {}
    for start in range(2880, 8640, 80):
        card = data[start:start+80].decode('ascii')
        if card[8:10] == '= ':
            cards[card[:8].strip()] = card[10:30].strip().strip("'").strip()
    assert cards['NAXIS1'] == '186118' and cards['NAXIS2'] == '212'
    assert [cards['TTYPE'+str(i)] for i in (1, 2, 5, 15, 16, 17)] == [
        'RMID', 'SDSS_NAME', 'Z', 'SIGMA', 'SIGMA_ERR', 'SIGMA_ERR_WARNING']
    for index in range(212):
        offset = 3*2880 + index*186118
        rid, name, _, _, z = struct.unpack_from('>i18sddf', data, offset)
        sigma, error, flag = struct.unpack_from('>ddi', data, offset+186018)
        yield 'SDSSJ'+name.decode().strip(), (rid, z, sigma, error, flag)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--fits', type=Path)
    args = parser.parse_args()
    if args.fits:
        data = args.fits.read_bytes()
    else:
        with urllib.request.urlopen(URL, timeout=90) as response:
            data = response.read()
    catalog = dict(read_fits(data))
    assert len(catalog) == 212 and sum(r[2] > 0 for r in catalog.values()) == 88
    with (ROOT/'data/agn_table.csv').open() as stream:
        targets = {r['name']: float(r['z']) for r in csv.DictReader(stream)
                   if r['name'].startswith('SDSSJ')}
    with (ROOT/'data/sigma_proxy.csv').open() as stream:
        matches = {r['name']: r for r in csv.DictReader(stream) if r['name'].startswith('SDSSJ')}
    assert len(targets) == 11 and len(matches) == 7
    for name, z in targets.items():
        rid, zs, value, err, flag = catalog[name]
        assert abs(z-zs) < 0.001 and (name in matches) == (value > 0)
        if value > 0:
            row = matches[name]
            assert abs(value-float(row['sigma_km_s'])) < 1e-8
            assert abs(err-float(row['sigma_err_km_s'])) < 1e-8
            assert row['aperture_note'] == f'RMID {rid} warning {flag}'
        print(name, rid, zs, value, err, flag)
    print('PASS 11 exact names, 7 positive dispersions, 4 unavailable')


if __name__ == '__main__':
    main()
