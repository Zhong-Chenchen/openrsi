"""Single-worker, white-forced vorticity Galerkin trajectories on [0, 2 pi)^2.

Use OPENBLAS_NUM_THREADS=1 and OMP_NUM_THREADS=1 before invoking Python.
The FFT normalization gives the coefficients of exp(i(kx x + ky y)).
"""
import argparse
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import resource
import shutil
from time import perf_counter, process_time
from zipfile import ZipFile

import numpy as np
import scipy
from scipy import fft


@dataclass(frozen=True)
class Parameters:
    M: int = 40
    nu: float = 0.003
    alpha: float = 0.04
    dt: float = 0.01
    q: float = 2.0
    seed: int = 164101
    kmin: float = 4.5
    kmax: float = 5.5


class Galerkin:
    """Independent modes have ky>0, or ky=0 with kx>0. Mean vorticity is zero."""

    def __init__(self, p, grid=None):
        if p.M <= 0 or p.dt <= 0 or min(p.nu, p.alpha, p.q, p.kmin) < 0:
            raise ValueError('Invalid physical parameters')
        n = fft.next_fast_len(3*p.M + 1, real=True) if grid is None else grid
        if n <= 3*p.M:
            raise ValueError('Quadratic Galerkin projection requires grid > 3M')
        self.p, self.n = p, n
        x, y = np.mgrid[-p.M:p.M+1, 0:p.M+1]
        active = (x*x + y*y <= p.M**2) & ((y > 0) | (x > 0))
        self.x, self.y = x[active], y[active]
        self.k2 = self.x**2 + self.y**2
        self.drag = p.alpha + p.nu*self.k2
        self.weights = np.array([1/self.k2, np.ones(len(self.k2))])
        self.power = -2*self.weights*self.drag
        self.forced = np.flatnonzero((self.k2 >= p.kmin**2) & (self.k2 <= p.kmax**2))
        if p.q > 0 and (not self.forced.size or p.M < p.kmax):
            raise ValueError('Use a nonempty forcing shell inside the Galerkin disk')
        self.forced_weights = self.weights[:, self.forced]
        self.half_kick_std = np.sqrt(p.q*p.dt/(8*self.forced.size)) if p.q else 0.0
        self.rng = np.random.Generator(np.random.PCG64(p.seed))
        self.derivatives = 1j*np.array([self.y/self.k2, -self.x/self.k2, self.x, self.y])
        self.pad = np.zeros((4, n, n//2+1), dtype=np.complex128)
        self.axis = np.flatnonzero(self.y == 0)
        self.max_dt_M_speed = 0.0
        self.max_CFL = 0.0

    def full(self, w):
        M = self.p.M
        out = np.zeros((2*M+1, 2*M+1), dtype=np.complex128)
        out[M+self.x, M+self.y] = w
        out[M-self.x, M-self.y] = w.conj()
        return out

    def nonlinear(self, w):
        """Compute P_M(-u . grad w) by a padded real transform."""
        a = self.derivatives*w
        self.pad[:, self.x, self.y] = a
        self.pad[:, -self.x[self.axis], 0] = a[:, self.axis].conj()
        ux, uy, wx, wy = fft.irfft2(self.pad, s=(self.n, self.n), norm='forward', workers=1)
        speed = np.sqrt(np.max(ux*ux + uy*uy))
        courant = np.max(np.abs(ux) + np.abs(uy))*self.n*self.p.dt/(2*np.pi)
        self.max_dt_M_speed = max(self.max_dt_M_speed, self.p.dt*self.p.M*speed)
        self.max_CFL = max(self.max_CFL, courant)
        product = fft.rfft2(-ux*wx - uy*wy, norm='forward', workers=1)
        return product[self.x, self.y]

    def drift(self, w):
        return self.nonlinear(w) - self.drag*w, self.power @ (w.real**2 + w.imag**2)

    def deterministic(self, w):
        h = self.p.dt
        k1, d1 = self.drift(w)
        k2, d2 = self.drift(w + h/2*k1)
        k3, d3 = self.drift(w + h/2*k2)
        k4, d4 = self.drift(w + h*k3)
        return w + h/6*(k1 + 2*k2 + 2*k3 + k4), h/6*(d1 + 2*d2 + 2*d3 + d4)

    def kick(self, w):
        """Mutate w, returning the cross and squared parts of the actual E,Z jumps."""
        if not self.p.q:
            return np.zeros((2, 2))
        re, im = self.rng.standard_normal((2, self.forced.size))*self.half_kick_std
        prev = w[self.forced]
        cross = 2*(prev.real*re + prev.imag*im)
        square = re*re + im*im
        w[self.forced] += re + 1j*im
        return np.array([self.forced_weights @ cross, self.forced_weights @ square])

    def step(self, w):
        impulse = self.kick(w)
        w, loss = self.deterministic(w)
        impulse += self.kick(w)
        if not np.isfinite(w).all():
            raise FloatingPointError('Nonfinite vorticity in accepted state')
        return w, loss, impulse

    def invariants(self, w):
        return self.weights @ (w.real**2 + w.imag**2)


def exact_steps(duration, dt):
    steps = round(duration/dt)
    if steps <= 0 or not np.isclose(steps*dt, duration, rtol=1.e-13, atol=0):
        raise ValueError('Specify a positive multiple of dt')
    return steps


def pack_frames(path, frames, times, p):
    """One contiguous ZIP_STORED member for all frames, independent of RAM size."""
    partial = path.with_suffix('.npz.partial')
    with ZipFile(partial, 'w') as archive:
        for name, data in dict(t=times, **asdict(p)).items():
            with archive.open(name + '.npy', 'w') as stream:
                np.lib.format.write_array(stream, np.asarray(data), allow_pickle=False)
        with archive.open('w.npy', 'w', force_zip64=True) as stream, frames.open('rb') as src:
            shape = (len(times), 2*p.M+1, 2*p.M+1)
            header = dict(shape=shape, fortran_order=False, descr=np.dtype(np.complex128).str)
            np.lib.format.write_array_header_2_0(stream, header)
            shutil.copyfileobj(src, stream, 1024*1024)
    partial.rename(path)


def simulate(p, duration, interval, dest, grid=None, resume=False):
    """Stream full complex frames with an atomic progress record every 20 snapshots."""
    steps, stride = exact_steps(duration, p.dt), exact_steps(interval, p.dt)
    if steps % stride:
        raise ValueError('Duration must be a multiple of the snapshot interval')
    sim = Galerkin(p, grid)
    times = np.arange(steps//stride + 1, dtype=np.int64)*stride*p.dt
    path = dest.with_suffix('.npz')
    summary = dest.with_suffix('.json')
    progress = dest.with_suffix('.progress.json')
    frames = dest.with_suffix('.frames')
    if summary.exists() or (path.exists() and not resume):
        raise FileExistsError(f'Choose an unused output name, {dest} already exists')
    settings = dict(parameters=asdict(p), duration=duration, interval=interval, grid=sim.n,
                    code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                    numpy=np.__version__, scipy=scipy.__version__)
    w = np.zeros(len(sim.x), dtype=np.complex128)
    initial = sim.invariants(w)
    shape = (2*p.M+1, 2*p.M+1)
    frame_bytes = np.prod(shape).item()*np.dtype(np.complex128).itemsize
    cpu0, wall0 = process_time(), perf_counter()
    started = datetime.now(timezone.utc).isoformat()
    forcing = np.zeros((2, 2))
    loss, largest, absolute = np.zeros((3, 2))
    first_step = 0
    if resume:
        state = json.loads(progress.read_text())
        if state['settings'] != settings:
            raise ValueError('Checkpoint parameters, source or numerical libraries differ')
        first_step = state['step']
        started = state['start_utc']
        wall0 -= state['wall_s']
        cpu0 -= state['cpu_s']
        sim.rng.bit_generator.state = state['rng']
        sim.max_CFL = state['max_CFL']
        sim.max_dt_M_speed = state['max_dt_M_speed']
        forcing = np.array(state['forcing'])
        loss, largest, absolute = np.array(state['damping_and_errors'])
    elif frames.exists() or progress.exists():
        raise FileExistsError('Use --resume for a matching run or choose another name')
    with frames.open('r+b' if resume else 'xb') as raw:
        if resume:
            raw.seek((first_step//stride)*frame_bytes)
            last = raw.read(frame_bytes)
            if hashlib.sha256(last).hexdigest() != state['last_sha256']:
                raise ValueError('Damaged checkpoint frame')
            w = np.frombuffer(last, dtype=np.complex128).reshape(shape)[p.M+sim.x, p.M+sim.y]
        else:
            last = sim.full(w).tobytes()
            raw.write(last)
        previous = sim.invariants(w)
        for it in range(first_step, steps+1):
            if it > first_step:
                w, diss, jumps = sim.step(w)
                current = sim.invariants(w)
                defect = abs(current - previous - diss - jumps.sum(axis=0))
                largest = np.maximum(largest, defect)
                absolute += defect
                previous = current
                loss += diss
                forcing += jumps
                if it % stride == 0:
                    last = sim.full(w).tobytes()
                    raw.write(last)
            if it % (20*stride) == 0 or it == steps:
                raw.flush()
                os.fsync(raw.fileno())
                state = dict(settings=settings, start_utc=started, step=it, time=it*p.dt,
                             wall_s=perf_counter()-wall0, cpu_s=process_time()-cpu0,
                             max_CFL=sim.max_CFL, max_dt_M_speed=sim.max_dt_M_speed,
                             rng=sim.rng.bit_generator.state, forcing=forcing.tolist(),
                             damping_and_errors=np.array([loss, largest, absolute]).tolist(),
                             last_sha256=hashlib.sha256(last).hexdigest())
                pending = progress.with_suffix('.tmp')
                pending.write_text(json.dumps(state, allow_nan=False))
                pending.replace(progress)
    if frames.stat().st_size != len(times)*frame_bytes:
        raise ValueError('Unexpected trajectory size')
    if not path.exists():
        pack_frames(path, frames, times, p)
    wall = perf_counter() - wall0
    cpu = process_time() - cpu0
    expected = 4*sim.half_kick_std**2*steps*sim.forced_weights.sum(axis=1)
    budget = dict(initial=initial, final=previous, damping=loss, actual_kick=forcing.sum(axis=0),
                  kick_cross=forcing[0], kick_square=forcing[1], mean_ito_expected=expected,
                  signed_defect=previous-initial-loss-forcing.sum(axis=0),
                  largest_abs_step_defect=largest, sum_abs_step_defects=absolute)
    result = dict(parameters=asdict(p), duration=duration, steps=steps, interval=interval,
                  snapshots=len(times), grid=sim.n, full_modes=2*len(w),
                  full_forced_modes=2*sim.forced.size, finite=True,
                  max_dt_M_speed=sim.max_dt_M_speed, max_CFL=sim.max_CFL,
                  integrated_budget={key: {name: a[i] for name,a in budget.items()}
                                     for i,key in enumerate(('E', 'Z'))},
                  run=dict(start_utc=started, wall_s=wall, cpu_s=cpu, cpu_ms_step=1.e3*cpu/steps,
                           peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                           python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__,
                           nice=os.nice(0), fft_workers=1,
                           code_sha256=settings['code_sha256']))
    summary.write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name, default in asdict(Parameters()).items():
        parser.add_argument('--'+name, type=type(default), default=default)
    parser.add_argument('--duration', type=float, default=10.)
    parser.add_argument('--interval', type=float, default=.5)
    parser.add_argument('--grid', type=int)
    parser.add_argument('--name', default='pilot')
    parser.add_argument('--resume', action='store_true')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    np.seterr(over='raise', invalid='raise', divide='raise')
    if args.check:
        result = checks()
    else:
        if not args.name.replace('_', '').replace('-', '').isalnum():
            parser.error('Use a simple name of letters, numbers, hyphens and underscores')
        dest = Path('.private/dns') / args.name
        dest.parent.mkdir(exist_ok=True, parents=True)
        p = Parameters(**{key: getattr(args, key) for key in asdict(Parameters())})
        result = simulate(p, args.duration, args.interval, dest, args.grid, args.resume)
    print(json.dumps(result, indent=2, allow_nan=False))


def checks():
    seed = 164101
    rng = np.random.Generator(np.random.PCG64(seed))
    p = Parameters(M=7, q=0.0, nu=0.0, alpha=0.0)
    sim = Galerkin(p)
    w = (rng.standard_normal(len(sim.x)) + 1j*rng.standard_normal(len(sim.x))) / np.sqrt(2*len(sim.x))
    full = sim.full(w)
    points = np.argwhere(full != 0) - p.M
    direct = []
    for x, y in zip(sim.x, sim.y):
        total = 0.j
        for a, b in points:
            c, d = x-a, y-b
            if c*c + d*d <= p.M**2:
                total += (b*c - a*d)/(a*a + b*b)*full[a+p.M,b+p.M]*full[c+p.M,d+p.M]
        direct.append(total)
    n = sim.nonlinear(w)
    reference = Galerkin(p, 2*sim.n).nonlinear(w)
    invariance = 2*sim.weights @ (w.conj()*n).real
    errors = dict(direct_convolution=np.max(abs(n-direct)), double_grid=np.max(abs(n-reference)),
                  energy_rate=abs(invariance[0]), enstrophy_rate=abs(invariance[1]))
    if max(errors.values()) > 1.e-13:
        raise AssertionError(errors)

    # A complete shell with one Laplacian eigenvalue has identically zero advection.
    mono = Parameters(M=7, dt=.02, kmin=5., kmax=5., seed=seed)
    test = Galerkin(mono)
    shell = np.flatnonzero(test.k2 == 25)
    if shell.size != 6:
        raise AssertionError('Expected 12 lattice points on radius five')
    z = np.zeros_like(w)
    z[shell] = w[shell]
    full_count = 12
    gauss = np.random.Generator(np.random.PCG64(seed)).standard_normal((2, 2, 6))
    noise = np.sqrt((mono.dt/2)*(mono.q/full_count)/2)*(gauss[:, 0] + 1j*gauss[:, 1])
    a = -mono.dt*(mono.alpha + 25*mono.nu)
    factor = 1 + a + a**2/2 + a**3/6 + a**4/24
    after = z[shell] + noise[0]
    before = factor*after
    target = np.zeros_like(z)
    target[shell] = before + noise[1]
    exact_jump = sum(abs(after)**2 - abs(z[shell])**2 + abs(target[shell])**2 - abs(before)**2)
    actual, _, jumps = test.step(z.copy())
    errors.update(mono_step=np.max(abs(actual-target)),
                  mono_kick=np.max(abs(jumps.sum(axis=0) - np.array([exact_jump/25, exact_jump]))),
                  mono_ito=abs(4*test.half_kick_std**2*shell.size - mono.q*mono.dt/2))
    if max(errors.values()) > 1.e-13:
        raise AssertionError(errors)

    # The same resolved initial field at three time steps in unforced Euler.
    final, drifts = [], []
    for h in (.04, .02, .01):
        trial = Galerkin(Parameters(M=7, q=0., nu=0., alpha=0., dt=h))
        state = w.copy()
        for _ in range(exact_steps(.4, h)):
            state, loss, kicks = trial.step(state)
            if loss.any() or kicks.any():
                raise AssertionError('Nonzero driving or dissipation in Euler test')
        final.append(state)
        drifts.append((trial.invariants(state) - trial.invariants(w)).tolist())
    diff = [np.linalg.norm(b-a) for a,b in zip(final, final[1:])]
    if not 14 < diff[0]/diff[1] < 18 or max(abs(np.array(drifts[-1]))) > 1.e-8:
        raise AssertionError((diff, drifts))
    return dict(seed=seed, M=p.M, grids=[sim.n, 2*sim.n], max_abs_errors=errors,
                mono_parameters=asdict(mono), euler=dict(duration=.4, stepsizes=[.04,.02,.01],
                E_Z_drifts=drifts, half_plane_norm_differences=diff, refinement_ratio=diff[0]/diff[1]))


if __name__ == '__main__':
    main()
