"""Generate reproducible random- or commensurate-pin Metropolis trajectories."""
import argparse
import ctypes
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import time

import numpy as np
from scipy.spatial import cKDTree
from scipy.optimize import linear_sum_assignment

ROOT = Path(__file__).resolve().parents[1]
DENSITY = 0.628
SCALE = np.exp(-np.sqrt(3) / (2 * DENSITY))
CUTOFF = 4.0


def timestamp():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def crystal(side):
    spacing = np.sqrt(2 / (np.sqrt(3) * DENSITY))
    x, y = np.meshgrid(np.arange(side), np.arange(side))
    xy = np.column_stack(((x.ravel() + 0.5 * (y.ravel() % 2)) * spacing,
                          y.ravel() * np.sqrt(3) * spacing / 2))
    return xy, np.array([side * spacing, side * np.sqrt(3) * spacing / 2])


def energy(xy, box):
    tree = cKDTree(xy % box, boxsize=box)
    pairs = tree.query_pairs(CUTOFF, output_type="ndarray")
    d = xy[pairs[:, 0]] - xy[pairs[:, 1]]
    d -= box * np.rint(d / box)
    return np.sum(np.exp(-np.sum(d*d, axis=1)) - np.exp(-CUTOFF*CUTOFF))


def load_library():
    libfile = ROOT / "src" / "libmc.so"
    source = ROOT / "src" / "mc.cpp"
    if not libfile.exists() or libfile.stat().st_mtime_ns < source.stat().st_mtime_ns:
        subprocess.run(["g++", "-O3", "-std=c++17", "-fPIC", "-shared", str(source),
                        "-o", str(libfile)], check=True)
    library = ctypes.CDLL(str(libfile))
    array = np.ctypeslib.ndpointer(dtype=np.float64, flags="C_CONTIGUOUS")
    library.advance.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_double, ctypes.c_double,
                                ctypes.c_double, ctypes.c_double, ctypes.c_double,
                                ctypes.c_uint64, ctypes.c_int, ctypes.c_int, array, array, array]
    library.advance.restype = ctypes.c_int
    return library.advance


ADVANCE = load_library()


def advance(state, pins, box, temperature, width, seed, frames, stride):
    before = energy(state, box)
    pin_positions = state[:pins].copy()
    saved = np.empty((frames, len(state), 2), dtype=np.float64)
    stats = np.zeros(4, dtype=np.float64)
    code = ADVANCE(len(state), pins, *box, temperature, width, CUTOFF, seed, frames,
                   stride, state, saved, stats)
    if code:
        raise ValueError(f"native advance failed: {code}")
    residual = energy(state, box) - before - stats[2]
    if abs(residual) > 2e-7 or not np.array_equal(pin_positions, state[:pins]):
        raise ArithmeticError(f"energy residual {residual} or pin moved")
    return saved, dict(attempts=int(stats[0]), accepted=int(stats[1]),
                       acceptance=stats[1] / stats[0], energy_change=stats[2],
                       energy_residual=residual, mean_accepted_jump2=stats[3] / max(stats[1], 1))


def run(args):
    if args.side % 2:
        raise ValueError("side must be even for a periodic triangular lattice")
    args.out.mkdir(parents=True, exist_ok=False)
    start = time.monotonic()
    xy, box = crystal(args.side)
    n = len(xy)
    pins = round(0.035*n) if args.protocol != "pure" else 0
    rng = np.random.default_rng(args.seed)
    records = []

    def stage(name, inverse_gamma, sweeps, frames, frozen):
        width = min(0.32, 0.12 * np.sqrt(inverse_gamma / 0.0145))
        if sweeps % frames:
            raise ValueError("sweeps must be a multiple of frames")
        t = time.monotonic()
        seed = int(rng.integers(1, 2**63))
        initial = xy.copy()
        saved, diagnostics = advance(xy, frozen, box, SCALE*inverse_gamma,
                                     width, seed, frames, sweeps//frames)
        filename = name + ".npz"
        np.savez_compressed(args.out / filename, positions=saved, initial=initial,
                            box=box, pins=frozen)
        diagnostics.update(name=name, gamma_inverse=inverse_gamma, temperature=SCALE*inverse_gamma,
                           sweeps=sweeps, frames=frames, width=width, seed=seed,
                           elapsed_seconds=time.monotonic()-t,
                           sha256=sha256((args.out / filename).read_bytes()).hexdigest())
        records.append(diagnostics)
        print(timestamp(), name, json.dumps(diagnostics), flush=True)

    spec = vars(args).copy()
    spec['out'] = str(args.out)
    spec.update(n=n, pins=pins, box=box.tolist(), density=DENSITY, cutoff=CUTOFF,
                temperature_scale=SCALE, created_utc=timestamp(),
                code_sha256={x: sha256((ROOT/'src'/x).read_bytes()).hexdigest()
                             for x in ('mc.cpp','simulate.py')})
    (args.out / 'spec.json').write_text(json.dumps(spec, indent=2)+'\n')
    if args.protocol == 'random':
        # All particles are mobile while generating the high-temperature fluid.
        stage('fluid', args.fluid_gamma, args.fluid_sweeps, 1, 0)
    if pins:
        permutation = rng.permutation(n)
        xy[:] = xy[permutation]
    if args.protocol == 'random' and args.initial == 'implanted':
        pin_positions = xy[:pins].copy()
        lattice, _ = crystal(args.side)
        difference = pin_positions[:, None, :] - lattice[None, :, :]
        difference -= box * np.rint(difference / box)
        cost = np.einsum('ijk,ijk->ij', difference, difference)
        rows, columns = linear_sum_assignment(cost)
        if not np.array_equal(rows, np.arange(pins)):
            raise ArithmeticError('incomplete pin assignment')
        remaining = np.ones(n,dtype=bool)
        remaining[columns] = False
        xy[:] = np.concatenate((pin_positions,lattice[remaining]))
        np.save(args.out/'implant_sites.npy',columns,allow_pickle=False)
    np.save(args.out / 'quenched.npy', xy[:pins], allow_pickle=False)
    if args.protocol == 'random':
        for j, gamma in enumerate(args.cool):
            stage(f'cool{j}', gamma, args.cool_sweeps, 1, pins)
    stage('low_warmup', args.low, args.equil, args.blocks, pins)
    stage('low', args.low, args.production, args.frames, pins)
    stage('near_warmup', args.near, args.equil, args.blocks, pins)
    stage('near', args.near, args.production, args.frames, pins)
    summary = dict(spec=spec, stages=records, ended_utc=timestamp(),
                   wall_seconds=time.monotonic()-start)
    (args.out / 'complete.json').write_text(json.dumps(summary, indent=2)+'\n')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--seed', type=int, required=True)
    p.add_argument('--side', type=int, required=True)
    p.add_argument('--protocol', choices=['random','commensurate','pure'], required=True)
    p.add_argument('--initial', choices=['fluid','implanted'], default='fluid')
    p.add_argument('--fluid-gamma', type=float, default=0.20)
    p.add_argument('--fluid-sweeps', type=int, default=5000)
    p.add_argument('--cool', type=float, nargs='*', default=[0.05,0.02,0.01])
    p.add_argument('--cool-sweeps', type=int, default=2500)
    p.add_argument('--low', type=float, default=0.0056)
    p.add_argument('--near', type=float, required=True)
    p.add_argument('--equil', type=int, default=8000)
    p.add_argument('--blocks', type=int, default=4)
    p.add_argument('--production', type=int, default=8000)
    p.add_argument('--frames', type=int, default=8)
    run(p.parse_args())
