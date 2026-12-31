"""Sharp-filter locality by excluding original input bands before advection."""
import argparse
import csv
from itertools import product
import json
from math import ceil, sqrt
from pathlib import Path
from time import perf_counter, process_time

import numpy as np
from scipy import fft

from block_stats import average, se
from budgets import Budgets, OBS, TERMS, forward, frames, overlap


CUTOFFS = (3, 4, 8, 12, 16)
RATIOS = (2, 4)
FIELDS = ('E', 'Z', 'C', 'B', 'S')
DIRECTIONS = ('Pi', 'Pi_solver')
PARTS = ('total', 'IR_only', 'UV_only', 'both', 'local', 'nonlocal')


class Grid:
    """A real transform grid large enough for products of five surviving inputs."""

    def __init__(self, M, radius):
        self.M = M
        n = fft.next_fast_len(5*radius+1, real=True)
        self.shape = n, n
        x = ((np.arange(n) + n//2) % n - n//2)[:, None]
        y = np.arange(n//2+1)[None, :]
        self.k2 = x*x + y*y
        self.outside = self.k2 > M*M
        self.inv = 1/np.maximum(self.k2, 1)
        self.inv[0, 0] = 0
        self.deriv = 1j*np.array([y*self.inv, -x*self.inv,
                                  np.broadcast_to(x, self.k2.shape), np.broadcast_to(y, self.k2.shape)])
        self.multiplicity = np.full(y.shape, 2.)
        self.multiplicity[0, 0] = 1.
        if n % 2 == 0:
            self.multiplicity[0, -1] = 1.
        self.x, self.y = np.mgrid[-radius:radius+1, 0:radius+1]
        self.r2 = self.x**2 + self.y**2

    def back(self, spectrum):
        return fft.irfft2(spectrum, s=self.shape, norm='forward', workers=1)

    def evaluate(self, frame, lo, hi, cutoffs):
        # Retain lo < |k|^2 <= hi. Both advecting fields come from this mask.
        w = np.zeros(self.k2.shape, dtype=np.complex128)
        keep = (lo < self.r2) & (self.r2 <= hi)
        w[self.x, self.y] = frame[self.M+self.x, self.M+self.y]*keep
        v = self.back(w)
        ux, uy, vx, vy = self.back(self.deriv*w)
        nl = -ux*vx-uy*vy
        nf = forward(nl)
        v2 = v*v
        square = forward(v2)
        # PN at K<=M is identical for the full and solver directions. Only
        # the unfiltered N factors in B and S need the exterior correction.
        exterior = self.back(nf*self.outside) if 4*hi > self.M**2 else None
        pair = -overlap(w, nf)*self.multiplicity
        results = {}
        for K in cutoffs:
            h = self.k2 <= K*K
            z, pn, psq = self.back(np.stack((w*h, nf*h, square*h)))
            enstrophy = np.sum(pair*h)
            energy = np.sum(pair*h*self.inv)
            c = -4*np.mean(z*z*z*pn)
            b_grad = 4*psq*v
            s_grad = 3*z*v2
            b = -np.mean(b_grad*nl)
            s = -np.mean(v2*v*pn + s_grad*nl)
            full = np.array([energy, enstrophy, c, b, s])
            projected = full.copy()
            if exterior is not None:
                projected[3] += np.mean(b_grad*exterior)
                projected[4] += np.mean(s_grad*exterior)
            results[K] = np.stack((full, projected), axis=-1)
        return results


class Locality:
    def __init__(self, M, cutoffs=CUTOFFS, ratios=RATIOS):
        if not cutoffs or min(cutoffs) <= 0 or max(cutoffs) > M or min(ratios) <= 1:
            raise ValueError('Use positive K <= M and ratios > 1')
        self.M, self.cutoffs, self.ratios = M, cutoffs, ratios
        self.requests = {}
        self.keys = {}
        for i, ratio in enumerate(ratios):
            for j, K in enumerate(cutoffs):
                lo = K*K//(ratio*ratio)
                hi = min(M*M, (ratio*K)**2-1)
                masks = ((0, M*M), (lo, M*M), (0, hi), (lo, hi))
                self.keys[i, j] = masks
                for mask in masks:
                    self.requests.setdefault(mask, set()).add(K)
        radii = {ceil(sqrt(hi)) for lo, hi in self.requests}
        self.grids = {r: Grid(M, r) for r in radii}

    def evaluate(self, frame):
        rows = np.empty((len(self.ratios), len(self.cutoffs), len(FIELDS), 2, len(PARTS)))
        transfers = {}
        for (lo, hi), cutoffs in self.requests.items():
            grid = self.grids[ceil(sqrt(hi))]
            transfers[lo, hi] = grid.evaluate(frame, lo, hi, cutoffs)
        for (i, j), masks in self.keys.items():
            total, no_ir, no_uv, local = [transfers[key][self.cutoffs[j]] for key in masks]
            ir_only = no_uv-local
            uv_only = no_ir-local
            both = (total-no_ir)-ir_only
            rows[i, j] = np.stack((total, ir_only, uv_only, both, local, total-local), axis=-1)
        if not np.isfinite(rows).all():
            raise FloatingPointError('Nonfinite locality transfer')
        np.testing.assert_allclose(rows[..., 1:5].sum(axis=-1), rows[..., 0], atol=1e-10, rtol=1e-11)
        return rows


def direct_tuples(modes, M, cutoffs, ratios):
    """Direct ordered triads and quintets. No transforms or band deletion."""
    out = np.zeros((len(ratios), len(cutoffs), len(FIELDS), 2, len(PARTS)))

    def norm(k):
        return k[0]*k[0]+k[1]*k[1]

    def add(indices, output, obs, value, threshold):
        minimum, maximum = min(indices), max(indices)
        for j, K in enumerate(cutoffs):
            if threshold > K*K:
                continue
            for i, ratio in enumerate(ratios):
                ir = minimum*ratio**2 <= K*K
                uv = maximum >= (ratio*K)**2
                column = {(True, False): 1, (False, True): 2,
                          (True, True): 3, (False, False): 4}[ir, uv]
                row = out[i, j, obs, :2 if output <= M*M else 1]
                row[:, 0] += value
                row[:, column] += value
                if ir or uv:
                    row[:, 5] += value

    for p, q in product(modes, repeat=2):
        cross = p[1]*q[0]-p[0]*q[1]
        if not cross:
            continue
        nx, ny = p[0]+q[0], p[1]+q[1]
        n2 = nx*nx + ny*ny
        minus_n = -cross*modes[p]*modes[q]/norm(p)
        if (-nx, -ny) in modes:
            triad = (norm(p), norm(q), n2)
            term = (minus_n*modes[-nx, -ny]).real
            add(triad, n2, 0, term/n2, n2)
            add(triad, n2, 1, term, n2)
        for a, b in product(modes, repeat=2):
            c = -nx-a[0]-b[0], -ny-a[1]-b[1]
            if c not in modes:
                continue
            quintet = (norm(p), norm(q), norm(a), norm(b), norm(c))
            term = (minus_n*modes[a]*modes[b]*modes[c]).real
            add(quintet, n2, 2, 4*term, max(n2, *quintet[2:]))
            add(quintet, n2, 3, 4*term, norm((a[0]+b[0], a[1]+b[1])))
            add(quintet, n2, 4, term, n2)
            add(quintet, n2, 4, 3*term, norm(a))
    return out


def sparse_check():
    M, cutoffs = 8, (2, 3, 4)
    modes = {(1, 0): .25-.125j, (0, 1): -.125+.25j, (1, -1): .25j,
             (0, 2): -.25+.125j, (2, 1): .125+.125j, (3, 0): -.125j,
             (4, 0): .25, (7, 1): .125-.25j, (8, 0): -.125+.125j}
    modes.update({(-i,-j): v.conjugate() for (i,j), v in modes.items()})
    frame = np.zeros((2*M+1, 2*M+1), complex)
    for (x,y), v in modes.items():
        frame[M+x, M+y] = v
    test = Locality(M, cutoffs).evaluate(frame)
    exact = direct_tuples(modes, M, cutoffs, RATIOS)
    np.testing.assert_allclose(test, exact, atol=3.e-12, rtol=1.e-11)
    max_parts = np.max(abs(exact[:, :, 2:, :, 1:5]), axis=(0, 1, 2, 3))
    if min(max_parts) < 1.e-6:
        raise AssertionError('Sparse control must excite every quartic band class')
    projected_effect = abs(exact[..., 1, :]-exact[..., 0, :]).max()
    if projected_effect < 1.e-6:
        raise AssertionError('Sparse control must exercise the output projection')
    diagnostic = Budgets(M, .003, .04, 2., 4.5, 5.5, cutoffs).evaluate(frame)[0]
    reference = diagnostic[:len(cutoffs), :len(FIELDS), 3:5]
    np.testing.assert_allclose(test[0, ..., 0], reference, atol=3.e-12, rtol=1.e-11)
    return dict(M=M, cutoffs=cutoffs, ratios=RATIOS, signed_modes=len(modes),
                tuple_max_abs_error=abs(test-exact).max(),
                budget_max_abs_error=abs(test[0, ..., 0]-reference).max(),
                max_quartic_by_class=dict(zip(PARTS[1:5], max_parts)),
                max_projection_effect=projected_effect)


def compare_reference(path, params, times, table):
    with np.load(path) as ref:
        if list(ref['obs']) != OBS or list(ref['terms']) != TERMS:
            raise ValueError('Unexpected diagnostic layout')
        if any(ref[k].item() != value for k, value in params.items()):
            raise ValueError('Trajectory and diagnostic metadata disagree')
        columns = [list(ref['cutoffs']).index(k) for k in CUTOFFS]
        indices = np.searchsorted(ref['t'], times)
        np.testing.assert_array_equal(ref['t'][indices], times)
        diag = ref['table'][indices][:, columns, :len(FIELDS), 3:5]
    total = table[:, 0, ..., 0]
    np.testing.assert_allclose(total, diag, atol=2.e-10, rtol=2.e-10)
    np.testing.assert_array_equal(total, table[:, 1, ..., 0])
    return float(abs(total-diag).max())


def run(path, output, start, count, stride, reference):
    if stride < 1 or (count is not None and count < 1):
        raise ValueError('Require positive stride and sample count')
    if output.exists():
        raise FileExistsError(output)
    wall, cpu = perf_counter(), process_time()
    with np.load(path) as source:
        params = {key: source[key].item() for key in ('M','nu','alpha','q','kmin','kmax','seed','dt')}
        ts = source['t']
    first = np.flatnonzero(np.isclose(ts, start, rtol=0., atol=1.e-10)).item()
    selected = np.arange(first, len(ts), stride)[:count]
    if count is not None and len(selected) != count:
        raise ValueError('Too few frames')
    times = ts[selected]
    engine = Locality(params['M'])
    table = np.empty((len(times), len(RATIOS), len(CUTOFFS), len(FIELDS), 2, len(PARTS)))
    for i, frame in enumerate(frames(path, int(selected[-1])+1)):
        if i >= first and (i-first) % stride == 0:
            table[(i-first)//stride] = engine.evaluate(frame)
    info = dict(frames=len(times), start=float(times[0]), end=float(times[-1]),
                masks_per_frame=len(engine.requests),
                grid_sizes={k: v.shape[0] for k,v in sorted(engine.grids.items())})
    if reference is not None:
        info['budget_max_abs_error'] = compare_reference(reference, params, times, table)
    with output.open('xb') as stream:
        np.savez(stream, t=times, ratios=RATIOS, cutoffs=CUTOFFS, obs=FIELDS,
                 terms=DIRECTIONS, parts=PARTS, table=table, **params)
    info.update(cpu_s=process_time()-cpu, wall_s=perf_counter()-wall)
    return info


def summarize(path, stem):
    with np.load(path) as archive:
        for key, labels in [('ratios', RATIOS), ('cutoffs', CUTOFFS), ('obs', FIELDS),
                            ('terms', DIRECTIONS), ('parts', PARTS)]:
            if tuple(archive[key]) != labels:
                raise ValueError('Unexpected locality archive layout')
        t, values = archive['t'], archive['table']
        params = {key: archive[key].item() for key in ('M','nu','alpha','q','kmin','kmax','seed','dt')}
    if len(t)<3 or len(t)%2 != 1 or t[1]<=t[0] or not np.allclose(np.diff(t),t[1]-t[0]):
        raise ValueError('Require a positive even number of equal sampling intervals')
    dt = t[1]-t[0]
    mid = (values[:-1]+values[1:])/2
    blocks = {}
    for width in (25, 50, 100):
        n = round(width/dt)
        if n < 1 or abs(n*dt-width)>1.e-10 or len(mid)%n or len(mid)//n < 2:
            raise ValueError('Use at least two full blocks of each width 25, 50 and 100')
        blocks[width] = mid.reshape(-1, n, *mid.shape[1:]).mean(axis=1)
    mean = average(values)
    fields = dict(mean=mean, mean_abs=average(abs(values)), rms=np.sqrt(average(values**2)),
                  first_half=average(values[:len(t)//2+1]), last_half=average(values[len(t)//2:]),
                  double_spacing_minus_mean=average(values[::2])-mean)
    for width, rows in blocks.items():
        np.testing.assert_allclose(rows.mean(axis=0), mean, atol=1.e-10, rtol=1.e-10)
        fields['se'+str(width)] = se(rows)
    rows = []
    with stem.with_suffix('.csv').open('x', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(['start', 'end', 'lambda', 'K', 'observable', 'term', *PARTS])
        for i,j,k,m in np.ndindex(mean.shape[:-1]):
            labels = RATIOS[i], CUTOFFS[j], FIELDS[k], DIRECTIONS[m]
            row = dict(zip(('lambda', 'K', 'observable', 'term'), labels))
            row.update({key: f[i,j,k,m].tolist() for key,f in fields.items()})
            rows.append(row)
            for num, block in enumerate(blocks[25]):
                left = t[0]+25*num
                writer.writerow([left, left+25, *labels, *block[i,j,k,m]])
    summary = dict(parameters=params, start=t[0], end=t[-1], snapshot_dt=dt,
                   frames=len(t), parts=PARTS, rows=rows)
    with stem.with_suffix('.json').open('x') as stream:
        print(json.dumps(summary, indent=2, allow_nan=False), file=stream)
    return dict(rows=len(rows), blocks={width:len(a) for width,a in blocks.items()})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path', type=Path, nargs='?')
    parser.add_argument('output', type=Path, nargs='?')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--reference', type=Path)
    parser.add_argument('--start', type=float, default=100.)
    parser.add_argument('--count', type=int)
    parser.add_argument('--stride', type=int, default=1)
    parser.add_argument('--stats', type=Path, help='Write blocks and summary to a new stem')
    args = parser.parse_args()
    if args.check:
        result = sparse_check()
    elif args.path is not None and args.output is not None:
        result = run(args.path, args.output, args.start, args.count, args.stride, args.reference)
        if args.stats:
            result.update(summarize(args.output, args.stats))
    elif args.path is not None and args.stats:
        result = summarize(args.path, args.stats)
    else:
        parser.error('Choose --check, a trajectory and output, or a locality archive with --stats')
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
