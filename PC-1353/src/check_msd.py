"""Check plot extraction against independent PDF encodings. No simulation inputs."""
import argparse
import csv
import re
import subprocess

import numpy as np
from PIL import Image

from read_msd import D, TAU, ROOT, PHASES, image_file, verified_file


def published_prl(directory, rows):
    # The KOPS journal offprint uses a separate 300 dpi downsampled graphic.
    image = image_file(directory, 'final-prl.pdf', 4, 'published')
    with Image.open(image) as im:
        assert im.size == (1016, 843)
        rgb = np.asarray(im, dtype=np.int16)
    out = []
    for row in rows:
        t = float(row['t_over_tau'])
        k = PHASES.index(row['phase'])
        x = round(314.0 + 335.75*np.log2(t/8))
        # Detect by hue, estimate centres from a single column using colour intensity.
        r, g, b = rgb[351:764, x].T
        values = []
        for weight in (r-b, b-r):
            loc = np.flatnonzero(weight > 30)
            groups = np.split(loc, np.flatnonzero(np.diff(loc)>1)+1)
            if len(groups) != 3:
                raise ValueError((t, x, groups))
            y = 351 + np.average(groups[k], weights=weight[groups[k]])
            values.append(2**((765.5-y)/125.34))
        out.append(compare(row, values, 'PRL_4d'))
    return out


def vector_paths(directory, stream_id):
    path = verified_file(directory, 'epj-full.pdf')
    data = subprocess.check_output(['qpdf', f'--show-object={stream_id}',
                                    '--filtered-stream-data', str(path)]).decode('latin1')
    # Keep the long coloured strokes, ignoring legend keys.
    pattern = r'(\.92941 \.13333 \.14118|\.20392 \.30588 \.63529) SCN\n(?:[^\n]*\n){0,2}?q 1 0 0 1 ([\d.]+) ([\d.]+) cm 0 0 m\n(.*?)\nS\n'
    for colour, x, y, path in re.findall(pattern, data, re.S):
        if path.count('\n') < 10:
            continue
        xy = [np.zeros(2)]
        for line in path.splitlines():
            *args, command = line.split()
            points = np.array(args, float).reshape(-1, 2)
            if command == 'l':
                xy.append(points[0])
            elif command == 'c':
                # Sample the cubic tightly relative to the stroke width.
                t = np.linspace(0, 1, 129)[1:, None]
                xy.extend((1-t)**3 * xy[-1] + 3*t*(1-t)**2 * points[0] +
                          3*t*t*(1-t) * points[1] + t**3 * points[2])
            else:
                raise ValueError(command)
        yield ('near' if colour.startswith('.929') else 'far'), np.array(xy) + [float(x),float(y)]


def epj_msd(directory, rows):
    paths = vector_paths(directory, 70)
    out = []
    for phase, x10, x1000, y1 in [('fluid',156.036,237.819,689.234),
                                   ('solid',301.294,383.078,689.308)]:
        pair = dict([next(paths), next(paths)])
        for row in rows:
            if row['phase'] != phase:
                continue
            seconds = float(row['t_over_tau'])*TAU
            x = x10 + (x1000-x10) * (np.log10(seconds)-1)/2
            values = []
            for region in ('near', 'far'):
                xs, ys = pair[region].T
                assert xs[0] < x < xs[-1] and np.all(np.diff(xs)>=0)
                values.append(10**((np.interp(x,xs,ys)-y1)/36.072)/(D/2)**2)
            out.append(compare(row,values,'EPJ_12'))
    return out


def epj_defects(directory, dest):
    (key_a, a), (key_b, b) = vector_paths(directory, 73)
    assert (key_a,key_b) == ('near','far') and np.allclose(a[:,0],b[:,0],atol=.002)
    gamma = (a[:,0]-166.026)*120/191.311
    fractions = (np.column_stack([a[:,1],b[:,1]])-615.329)*0.6/(747.329-615.329)
    assert np.all(np.diff(gamma)<0) and (fractions > 0).all()
    np.savetxt(dest/'epj_defects.csv',np.column_stack([gamma,fractions]),fmt='%.8f',delimiter=',',
               header='gamma_plot,near_fraction_non6,far_fraction_non6',comments='')
    print('EPJ 13 vertices',len(a))
    for target in (52, 1/.0117, 108):
        i = np.argmin(abs(gamma-target))
        print('nearest tabulated gamma',round(gamma[i],3),'fractions',fractions[i])


def compare(row, values, name):
    near, far = values
    reference = [float(row[k]) for k in ('near','far','ratio')]
    changes = np.abs(np.array([near,far,near/far])/reference-1)
    return dict(check=name, phase=row['phase'], t_over_tau=row['t_over_tau'],
                near=f'{near:.8f}',far=f'{far:.8f}', ratio=f'{near/far:.8f}',
                max_change=f'{max(changes):.8f}', ratio_change=f'{changes[-1]:.8f}',
                inside=int(float(row['ratio_low'])<=near/far<=float(row['ratio_high'])))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sources', type=type(ROOT), default=ROOT/'.private/sources')
    parser.add_argument('--out', type=type(ROOT), default=ROOT/'results')
    args = parser.parse_args()
    with (args.out/'msd.csv').open() as handle:
        rows = list(csv.DictReader(handle))
    prl = published_prl(args.sources, [r for r in rows if r['source']=='arXiv_F4d_exp'])
    epj = epj_msd(args.sources, [r for r in rows if r['source']=='thesis_F4.9_exp'])
    for table in (prl,epj):
        print(table[0]['check'], len(table), 'max rel. change', max(float(r['max_change']) for r in table),
              'max rel. ratio change',max(float(r['ratio_change']) for r in table),
              'inside original reading range',sum(r['inside'] for r in table))
    with (args.out/'msd_encoding_check.csv').open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=prl[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(prl+epj)
    epj_defects(args.sources, args.out)


if __name__ == '__main__':
    main()
