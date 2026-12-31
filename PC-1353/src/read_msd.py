"""Digitize the three sets of mobility panels. Only derived values leave the source directory."""
import argparse
import csv
from hashlib import sha256
from pathlib import Path
import subprocess

import numpy as np
from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
D = 4.5  # micrometres
TAU = (D / 2)**2 / 0.0295  # seconds
PHASES = ('fluid', 'hexatic', 'solid')


def verified_file(directory, name):
    with (ROOT / 'sources.tsv').open() as handle:
        record = next(r for r in csv.DictReader(handle, delimiter='\t') if r['local_filename'] == name)
    path = directory / name
    if sha256(path.read_bytes()).hexdigest() != record['sha256']:
        raise ValueError(f'Unexpected {name} version, check the source manifest')
    return path


def image_file(directory, pdf_name, page, prefix):
    pdf = verified_file(directory, pdf_name)
    image = directory / (prefix + '-000.png')
    if not image.exists():
        subprocess.run(['pdfimages', '-f', str(page), '-l', str(page), '-png', str(pdf),
                        str(directory / prefix)], check=True)
    return image


def runs(indices):
    if not len(indices):
        return []
    return np.split(indices, np.flatnonzero(np.diff(indices) > 1) + 1)


def regular_row(source, phase, inv_gamma, t, estimates, ranges, status='separated'):
    near, far = estimates
    (nlo, nhi), (flo, fhi) = ranges
    ratio = near / far if np.isfinite(near) else None
    return dict(source=source, phase=phase, inv_gamma=inv_gamma, t_over_tau=t,
                near=near, far=far, ratio=ratio, ratio_low=nlo/fhi, ratio_high=nhi/flo,
                near_low=nlo, near_high=nhi, far_low=flo, far_high=fhi, reading=status)


def raster_rows(directory, simulation):
    # Zero-based pixel centres. The horizontal major ticks are powers of two.
    if simulation:
        path = image_file(directory, 'supp.pdf', 1, 's1')
        xleft, xright, ytop, ybottom = 1474.5, 4576.5, 1686.5, 3686.5
        xsteps, ysteps = 8, 9  # 8 to 2048, 1 to 512
        xlabels = [16, 64, 256, 1024]
        ylabels = [1, 4, 16, 64, 256]
        temps = [0.01563, 0.01471, 0.01429]
        lags = [8.25, 10, 16, 20, 24, 31.75, 40, 48, 64, 96, 256, 512, 1024, 1600, 2000]
        source = 'APS_S1d_MC'
    else:
        path = image_file(directory, 'prl.pdf', 4, 'f4')
        xleft, xright, ytop, ybottom = 1478., 4644.5, 1628.5, 3592.5
        xsteps, ysteps = 2, np.log2(10)  # 8 to 32, 1 to 10
        xlabels = [16]
        ylabels = [1, 2, 4, 8]
        temps = [0.0154, 0.0143, 0.0117]
        lags = [8.25, 9, 10, 14, 16, 18, 20, 22, 24, 26, 30, 31.75]
        source = 'arXiv_F4d_exp'
    with Image.open(path) as im:
        assert im.width == 4765 and im.height == (3955 if simulation else 3834)
        xorigin, yorigin = int(xleft)-5, int(ytop)-5
        pixels = np.asarray(im.crop((xorigin, yorigin, int(xright)+6, int(ybottom)+6)))
    xunit = (xright-xleft) / xsteps
    yunit = (ybottom-ytop) / ysteps
    # Verify major tick centres using a line inside the border. Avoid reading text.
    for value in xlabels:
        expected = xleft + xunit * np.log2(value / 8)
        x = round(expected) - xorigin
        strip = pixels[round(ybottom)-20-yorigin, x-5:x+6]
        measured = x + xorigin - 5 + np.flatnonzero(strip.max(axis=1) < 5).mean()
        assert abs(measured - expected) < 1.6, (value, measured, expected)
    for value in ylabels:
        expected = ybottom - yunit * np.log2(value)
        y = round(expected) - yorigin
        strip = pixels[y-5:y+6, round(xleft)+20-xorigin]
        measured = y + yorigin - 5 + np.flatnonzero(strip.max(axis=1) < 5).mean()
        assert abs(measured - expected) < 1.6, (value, measured, expected)

    def msd(y):
        return 2**((ybottom-y) / yunit)

    for lag in lags:
        x = round(xleft + xunit * np.log2(lag/8)) - xorigin
        tracks = []
        for col in range(x-2, x+3):
            rgb = pixels[:, col]
            # The isolated red (I) and blue (II) strokes are ordered by phase at these lags.
            groups = [runs(np.flatnonzero((rgb == colour).all(axis=1)) + yorigin)
                      for colour in ((127, 0, 0), (30, 143, 255))]
            if simulation and lag >= 1600:  # fluid has already left the upper frame
                for group in groups:
                    group.insert(0, None)
            elif simulation and len(groups[0]) == 2 and lag <= 40:
                groups[0].append(None)  # the solid near line is covered by blue
            if any(len(group) != 3 for group in groups):
                raise ValueError((source, lag, col, [list(map(len, g)) for g in groups]))
            tracks.append(groups)
        for k, phase in enumerate(PHASES):
            if simulation and lag >= 1600 and k == 0:
                continue
            strips = [[g[region][k] for g in tracks] for region in range(2)]
            joined = any(red is None or min(abs(red[-1]-blue[0]),abs(blue[-1]-red[0])) <= 1
                         for red, blue in zip(*strips))
            # Overprinted traces: keep an envelope for the hidden centre, suppress its point value.
            if joined:
                assert simulation and phase == 'solid' and lag <= 64
                union = np.concatenate([a for group in strips for a in group if a is not None])
                far = np.concatenate(strips[1])
                ranges = [(msd(v.max()+2), msd(v.min()-2)) for v in (union,far)]
                yield regular_row(source,phase,temps[k],lag,[np.nan, msd(np.median(far))],
                                  ranges,'overprint')
                continue
            samples = [np.concatenate(group) for group in strips]
            ranges = [(msd(v.max()+2), msd(v.min()-2)) for v in samples]
            estimates = [msd(np.median(v)) for v in samples]
            yield regular_row(source,phase,temps[k],lag,estimates,ranges)


def thesis_rows(directory):
    pdf = verified_file(directory, 'thesis.pdf')
    for obj, gamma, phase in [(1506, 51.5, 'fluid'), (1512, 109.6, 'solid')]:
        text = subprocess.check_output(['qpdf', '--show-object='+str(obj),
                                        '--filtered-stream-data', str(pdf)], text=True)
        # These are the long paths inside the graph clipping region, before the legend.
        paths = []
        for colour in ('1 0 0 SC', '0 0 1 SC'):
            path = text.split(colour+'\n', 1)[1].split('\nS\n', 1)[0]
            points = np.array([list(map(float, line.split()[:2])) for line in path.splitlines()])
            assert len(points) > 250 and np.all(np.diff(points[:, 0]) >= 0)
            paths.append(points)
        xticks = [1085.97, 2058.01, 3028.99]  # 10,100,1000 seconds
        yticks = [1421.03, 564.03]  # 1 and 10 square micrometres, y points down
        for mark in xticks:
            assert f'{mark} 1918.03 l' in text
        for mark in yticks:
            assert f'441.03 {mark} l' in text
        for seconds in [10, 100, TAU, 500, 1000, 8.25*TAU, 10*TAU, 1950]:
            x = xticks[0] + (xticks[-1]-xticks[0]) * (np.log10(seconds)-1) / 2
            assert 407 < x-1 and x+1 < 3322
            vals, bounds = [], []
            for points in paths:
                y = np.interp([x-1,x,x+1], *points.T)
                scale = yticks[0]-yticks[1]
                vals.append(10**((yticks[0]-y[1])/scale)/(D/2)**2)
                # One horizontal plot unit and half the stroke width plus 1.5 vertically.
                bounds.append([10**((yticks[0]-p)/scale)/(D/2)**2
                               for p in (y.max()+5,y.min()-5)])
            yield regular_row('thesis_F4.9_exp',phase,1/gamma,seconds/TAU,vals,bounds,'vector')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sources', type=Path, default=ROOT/'.private/sources')
    parser.add_argument('--out', type=Path, default=ROOT/'results/msd.csv')
    args = parser.parse_args()
    rows = [*raster_rows(args.sources, False), *raster_rows(args.sources, True),
            *thesis_rows(args.sources)]
    args.out.parent.mkdir(exist_ok=True, parents=True)
    with args.out.open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        for row in rows:
            writer.writerow({key: value if isinstance(value, str) else
                             (f'{value:.10g}' if value is not None and np.isfinite(value) else '')
                             for key,value in row.items()})
            if row['phase']=='solid' or row['t_over_tau'] in (10,16,24):
                print('{source:17s} {phase:7s} {t_over_tau:8.3f} {near:8.4f} {far:8.4f} '
                      'R {ratio_low:7.4f} to {ratio_high:7.4f} {reading}'.format(**row))
    print(len(rows), 'paired readings, tau_B =', TAU, 'seconds')


if __name__ == '__main__':
    main()
