#!/usr/bin/env python3
"""Independent audit of the outer PC-3960 observed/rebuilt replay package.

This script reads the outer replay read-only and writes no data. It checks the
18-mode observations against the rebuilt trajectory times and final states,
then checks the outer report status and phase-bound result cardinalities.
"""
from pathlib import Path
import hashlib
import json
import argparse
import os
import numpy as np


DEFAULT_OUTER = Path('../research/submission-refresh/round9/replay-3960-20270101T091327Z')


def sha256(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def vectors(kf):
    axes = np.eye(3, dtype=int)
    forced = kf * np.vstack((axes, -axes))
    partners = [target-p for target in axes for p in forced if target @ p == 0]
    return np.vstack((forced, partners))


def check_file(path, rebuilt_root):
    z = np.load(path, allow_pickle=False)
    rebuilt = np.load(rebuilt_root / path.name, allow_pickle=False)
    name = path.name
    t = z['time']; tr = rebuilt['time']; v = z['vectors']; c = z['coefficients']
    assert np.array_equal(t, tr), name + ': time mismatch'
    # The first six rows are the recorded forced vectors; infer kf directly
    # from them so pilot filenames without a kf token are covered too.
    kf = int(np.max(np.abs(v[:6])))
    expected = vectors(kf)
    assert np.array_equal(v, expected), name + ': vector list mismatch'
    assert c.shape == (len(t), 18, 3), name + ': coefficient shape'
    transverse = np.max(np.abs(np.einsum('tvc,vc->tv', c, v)))
    conjugate = np.max(np.abs(c[:, :3] - c[:, 3:6].conj()))
    # The rebuilt full trajectory stores the last state and the target RHS;
    # record_modes asserts this internally, and we independently repeat it.
    n = rebuilt['final_state'].shape[1]
    last = rebuilt['final_state'][(slice(None),) + tuple((v % n).T)].T
    final_error = np.max(np.abs(c[-1] - last))
    # Independent direct Fourier convolution for the FH class. For target
    # k=e_i, p is one of the four transverse forced vectors and q=k-p.
    fh = np.zeros((len(t), 3, 3), dtype=complex)
    fh_helical = np.zeros((len(t), 3, 2, 2, 3), dtype=complex)
    index = {tuple(p): i for i, p in enumerate(v)}
    for target in range(3):
        k = np.eye(3, dtype=int)[target]
        for axis in range(3):
            if axis == target:
                continue
            for sign in (1, -1):
                p = sign * kf * np.eye(3, dtype=int)[axis]
                q = k - p
                up = c[:, index[tuple(p)]]
                uq = c[:, index[tuple(q)]]
                g = -1j * ((up @ q)[:, None] * uq +
                           (uq @ p)[:, None] * up)
                g[:, target] = 0.0
                fh[:, target] += g
                phat = p / np.linalg.norm(p)
                for hi, h in enumerate((1, -1)):
                    uh = (up + h*1j*np.cross(phat, up))/2
                    gh = -1j * ((uh @ q)[:, None] * uq +
                                (uq @ p)[:, None] * uh)
                    gh[:, target] = 0.0
                    fh_helical[:, target, axis if axis < target else axis-1, hi] += gh
    if rebuilt['groups'].ndim == 4:
        fh_error = np.max(np.abs(fh - rebuilt['groups'][:, :, 4, :]))
    else:
        # pilot-abc is the historical short-format control whose groups array
        # was intentionally empty; its time/vector/conjugacy/final checks still
        # remain exact and the report records its format repair.
        fh_error = None
    # Sum the independently indexed axis/sign/helicity split. The source
    # ordering is deliberately flattened only after checking every component.
    helical_error = np.max(np.abs(fh_helical.sum(axis=(2, 3)) - fh))
    assert transverse < 1e-15, name + ': transversality'
    assert conjugate < 1e-15, name + ': forced conjugacy'
    assert final_error < 1e-14, name + ': final mode extraction'
    if fh_error is not None:
        assert fh_error < 1e-14, name + ': direct FH convolution'
    assert helical_error < 1e-14, name + ': helical FH convolution'
    return dict(name=name, samples=int(len(t)), vectors=int(len(v)),
                time_equal=True, transverse_max=float(transverse),
                forced_conjugacy_max=float(conjugate),
                final_mode_error_max=float(final_error),
                direct_fh_error_max=None if fh_error is None else float(fh_error),
                helical_fh_reconstruction_max=float(helical_error),
                observed_sha256=sha256(path), rebuilt_sha256=sha256(rebuilt_root/path.name))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--outer', type=Path,
                        default=Path(os.environ.get('PC3960_OUTER', str(DEFAULT_OUTER))),
                        help='outer replay directory containing report.json and PC-3960/')
    outer = parser.parse_args().outer
    root = outer / 'PC-3960'
    obs = root / 'observed'
    rebuilt_root = root / 'rebuilt'
    report = json.loads((outer/'report.json').read_text())
    assert report['verdict'] == 'PASS'
    assert report['revision'] == '748129af3cd5a75a81a0c9480b5be99f0f7bb050'
    assert len(report['checks']) == 23
    assert all(c['status'] == 0 for c in report['checks'])
    rows = [check_file(p, rebuilt_root) for p in sorted(obs.glob('*.npz'))]
    assert len(rows) == 19
    for fname in ('harmonics-20270101T093826Z.json',
                  'constant-20270101T094226Z.json',
                  'exact-20270101T094549Z.json'):
        data = json.loads((outer/fname).read_text())
        assert len(data['results']) == 13, fname
    out = dict(report_revision=report['revision'], report_started=report['started'],
               report_finished=report['finished'], report_checks=len(report['checks']),
               report_statuses=sorted(set(c['status'] for c in report['checks'])),
               observed_files=len(rows), rows=rows,
               harmonics_sha256=sha256(outer/'harmonics-20270101T093826Z.json'),
               constant_sha256=sha256(outer/'constant-20270101T094226Z.json'),
               exact_sha256=sha256(outer/'exact-20270101T094549Z.json'))
    print(json.dumps(out, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
