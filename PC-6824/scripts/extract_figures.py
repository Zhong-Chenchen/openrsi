"""Recover Li et al. S19/S20 from the Matplotlib vector streams, arXiv v1.

Only the pinned, externally retrieved source archive is read. This script does
not render figures, run their TeX, or require a machine learning environment.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import tarfile
import zlib


ARCHIVE_HASH = 'ba0d15c5b46d7da784c63362cc24c0c6cc714937f08306fe2f7198ceed8ac3f2'
PREFIX = 'Suppl_Fig/ood_alignn25_oqmd21_e_form_'
S19 = PREFIX + 'greater_than_nelements_scaling.pdf'
S20 = PREFIX + 'elements_H_err.pdf'
FRACTIONS = [0.0001, 0.0003, 0.001, 0.003, 0.01, 0.03, 0.1, 0.33, 0.5, 0.8, 1.0]


def content(archive, name):
    pdf = archive.extractfile(name).read()
    assert b'/Contents 9 0 R' in pdf
    match = re.search(rb'(?m)^9 0 obj\n<< /Length 12 0 R /Filter /FlateDecode >>\nstream\n', pdf)
    return zlib.decompress(pdf[match.end():]).decode('ascii')


def paths(stream):
    # The clipped strokes are the data, with legends in separate q/Q blocks.
    for clip in stream.split('re W n')[1:]:
        block = clip.split('Q q')[0]
        pairs = re.findall(r'(?m)^([\d.]+) ([\d.]+) [ml]$', block)
        yield [(float(x), float(y)) for x, y in pairs]


def to_mae(point):
    # Tick locations in PDF points, 10^-2 and 10^0.
    return 10 ** (-2 + (point - 38.871875) / 86.3648563358)


def to_size(point):
    # 10^2 starts at 60.271995 and 10^6 lies at 243. High precision tick
    # coordinates come from text transforms with the same 9 pt offset.
    return 10 ** (6 + (point - 243) / 45.6820012838)


def scaling(stream):
    strokes = list(paths(stream))
    assert len(strokes) == 14
    assert all(s in stream for s in ['60.271995 38.871875 m', '243 38.871875 m',
        '50.1375 125.236731 m', '50.1375 211.601588 m', '[ (0.01) ] TJ'])
    # Validate curve identification against the marker transformation stack.
    shift = re.findall(r'1 0 0 1 ([-\d.]+) ([-\d.]+) cm /M1 Do', stream)
    assert len(shift) == len(strokes[9]) == len(strokes[8]) == len(FRACTIONS)
    assert '[ 5.55 2.4 ] 0 d' in stream.split('re W n')[9]
    x = y = 0.0
    series = []
    for i, frac in enumerate(FRACTIONS):
        x += float(shift[i][0])
        y += float(shift[i][1])
        assert abs(x - strokes[9][i][0]) < 0.000001
        assert abs(y - strokes[9][i][1]) < 0.000001
        assert abs(x - strokes[8][i][0]) < 0.000001
        n = to_size(x)
        assert abs(round(n) - n) < 0.001
        record = dict(fraction=frac, n=round(n))
        for key, curve, bars in [('h', 9, 2), ('id', 8, 1)]:
            record[key] = round(to_mae(strokes[curve][i][1]), 8)
            box = strokes[bars][2*i:2*i+2]
            record[key + '_bar'] = None
            if box:
                assert len(box) == 2 and all(abs(v[0] - x) < 0.000001 for v in box)
                ends = [round(to_mae(point[1]), 8) for point in box]
                assert abs(sum(ends) / 2 - record[key]) < 1e-7
                record[key + '_bar'] = ends
        series.append(record)
    assert all(int(series[-1]['n'] * s['fraction']) == s['n'] for s in series)
    return series


def histogram(points):
    # Each vertex reports a height in the plotted, truncated density. Infer
    # the smallest integer count denominator in a transparent search range.
    indexed = []
    for x, y in points:
        k = (x - 43.778125) / 1.906421875
        assert abs(k - round(k)) < 1e-5
        mass = (y - 41.871875) / (26.4917649689 * 5) * 0.05
        indexed.append((round(k), mass))
    tallest = max(y for _, y in indexed)
    candidates = [n for n in range(1, 120001) if abs(n*tallest - round(n*tallest)) < 0.00005
                  and all(abs(n*y - round(n*y)) < 0.00005 for _, y in indexed)]
    denom = min(candidates)
    counts = [None] * 100
    complete = []
    for (l, a), (r, b) in zip(indexed, indexed[1:]):
        if r == l:
            continue
        # For a simplified stroke covering multiple original bins, keep only
        # its endpoints. Also mark precisely the flat single-bin segments.
        assert 0 <= l < r <= 100
        counts[l] = round(a * denom)
        counts[r-1] = round(b * denom)
        if r == l+1:
            assert a == b
            complete.append(l)
    unplaced = denom - sum(x for x in counts if x is not None)
    assert unplaced >= 0
    return dict(min_denominator=denom, compatible_through_120000=candidates,
                unresolved_count=unplaced, heights_as_counts=counts, single_bin=complete,
                max_count_roundoff=round(max(abs(y*denom - round(y*denom)) for _, y in indexed), 9))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path, help='Source archive from arXiv:2406.06489v1')
    args = parser.parse_args()
    if sha256(args.source.read_bytes()).hexdigest() != ARCHIVE_HASH:
        raise ValueError('Expected the exact arXiv v1 archive')
    with tarfile.open(args.source) as archive:
        curve = scaling(content(archive, S19))
        residual = content(archive, S20)
    assert all(x in residual for x in ['[ (1%) ] TJ', '81.906563 41.871875 m',
               '43.778125 68.36364 m', '43.778125 94.855405 m'])
    panels = list(paths(residual))
    assert len(panels) == 4
    hist = {key: histogram(data) for key, data in zip(['1%', '33%', '100%'], panels[:3])}
    print(json.dumps(dict(arxiv_source_sha256=ARCHIVE_HASH, S19=curve, S20=hist), indent=2))


if __name__ == '__main__':
    main()
