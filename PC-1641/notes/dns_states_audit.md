# Streaming verification of the stochastic snapshots

The following independent check uses NumPy and the Python standard library. It scans the full disk one frame at a time, verifies the saved array and parameters, recomputes the two quadratic observables at the final frame, redraws the squared kick magnitudes directly from the seed, and integrates the instantaneous damping on the stored 0.5-spaced grid with the trapezoidal rule. The solver uses stage quadrature on all 0.01-spaced time steps. Their difference probes snapshot sampling effects. The high-frequency fraction is the time integral of viscous enstrophy dissipation at $|k|\ge0.8M$ divided by the corresponding whole-disk integral using the same trapezoidal rule. Both include the transient from rest. A small ratio alone cannot establish resolution of quartic diagnostics.

Save the Python block as **.private/dns/audit_frames.py**. With the single-thread environment from [the generation protocol](dns_states.md), pass one output file at a time.

~~~sh
prlimit --as=536870912 nice -n 12 python -B .private/dns/audit_frames.py .private/dns/pilot.npz
prlimit --as=536870912 nice -n 12 python -B .private/dns/audit_frames.py .private/dns/base.npz
~~~

~~~python
"""Independent streaming audit of saved full spectra and forcing normalization."""
import hashlib
import json
from pathlib import Path
import sys
from zipfile import ZipFile

import numpy as np


def verify(path):
    info = json.loads(path.with_suffix('.json').read_text())
    p = info['parameters']
    M, h, q = p['M'], p['dt'], p['q']
    n, frames = info['steps'], info['snapshots']
    x, y = np.mgrid[-M:M+1, -M:M+1]
    r = x*x + y*y
    disk = (r > 0) & (r <= M*M)
    forced = disk & (p['kmin']**2 <= r) & (r <= p['kmax']**2)
    weights = np.array([1/r[disk], np.ones(disk.sum())])/2
    gamma = p['alpha'] + p['nu']*r[disk]
    rates = np.zeros(2)
    viscous_tail = np.zeros(2)
    high = r[disk] >= (.8*M)**2
    digest = hashlib.sha256()
    with np.load(path, allow_pickle=False) as f:
        assert all(f[key].item() == val for key,val in p.items())
        assert np.allclose(f['t'], np.linspace(0, info['duration'], frames), rtol=1.e-14, atol=0)
    with ZipFile(path) as archive, archive.open('w.npy') as f:
        assert np.lib.format.read_magic(f) == (2, 0)
        shape, fortran, dtype = np.lib.format.read_array_header_2_0(f)
        assert shape == (frames, 2*M+1, 2*M+1) and dtype == np.complex128 and not fortran
        for i in range(frames):
            raw = f.read(dtype.itemsize*(2*M+1)**2)
            digest.update(raw)
            w = np.frombuffer(raw, dtype=dtype).reshape(shape[1:])
            assert np.isfinite(w).all() and np.array_equal(w, w[::-1, ::-1].conj())
            assert not w[~disk].any() and (i or not w.any())
            z = abs(w[disk])**2
            a = .5 if i in (0, frames-1) else 1.
            rates -= a*(weights @ (2*gamma*z))
            d = r[disk]*z
            viscous_tail += a*np.array([d[high].sum(), d.sum()])
        assert not f.read(1)
    assert disk.sum() == info['full_modes'] and forced.sum() == info['full_forced_modes']
    final = weights @ z
    # Directly enumerate the whole annulus for its expected input.
    exact = .5*q*info['duration']*np.array([(1/r[forced]).mean(), 1.])
    # Separately redraw the independent real and imaginary components in small blocks.
    half = forced & ((y>0) | ((y==0) & (x>0)))
    coeff = np.array([1/r[half], np.ones(half.sum())])
    var = q*(h/2)/forced.sum()/2
    pcg = np.random.Generator(np.random.PCG64(p['seed']))
    sums = np.zeros(half.sum())
    for first in range(0, n, 512):
        g = pcg.standard_normal((min(512, n-first), 2, 2, half.sum()))
        sums += np.sum(g*g, axis=(0, 1, 2))
    square = coeff @ (var*sums)
    sd = np.sqrt(8*n*var**2*(coeff**2).sum(axis=1))
    out = dict(frames=frames, w_sha256=digest.hexdigest(),
               full_spectrum_checks_passed=True,
               viscous_Z_fraction_at_or_above_0_8M=viscous_tail[0]/viscous_tail[1])
    for j,key in enumerate(('E','Z')):
        b = info['integrated_budget'][key]
        assert abs(final[j]-b['final']) < 1.e-12
        assert abs(exact[j]-b['mean_ito_expected']) < 1.e-10
        assert abs(square[j]-b['kick_square']) < 1.e-10
        trapezoid = rates[j]*info['interval']
        out[key] = dict(final=final[j], expected_ito=exact[j],
                        kick_square_replay=square[j], kick_square_difference=square[j]-b['kick_square'],
                        kick_square_sd=sd[j], kick_square_standardized=(square[j]-exact[j])/sd[j],
                        damping_trapezoid=trapezoid, damping_trapezoid_minus_RK=trapezoid-b['damping'])
    return out


print(json.dumps(verify(Path(sys.argv[1])), indent=2, allow_nan=False))
~~~

## Interrupted-run regression

The following regression needs the short pilot and a fresh output basename. It forces an interruption six steps after the most recent complete checkpoint. Comparing the resumed state at 0.5 and 1 checks both the Gaussian generator state and the serialized Fourier field. Run from the project root with the same one-thread settings.

~~~python
from pathlib import Path
import json
import numpy as np
from src.dns_states import Galerkin, Parameters, simulate

step = Galerkin.step
count = 0

def interrupted(self, w):
    global count
    count += 1
    if count == 27:
        raise InterruptedError('planned interruption')
    return step(self, w)

base = Path('.private/dns/restartcheck')
try:
    Galerkin.step = interrupted
    simulate(Parameters(), 1., .01, base)
except InterruptedError:
    assert count == 27
finally:
    Galerkin.step = step
assert json.loads(base.with_suffix('.progress.json').read_text())['step'] == 20
simulate(Parameters(), 1., .01, base, resume=True)
with np.load('.private/dns/pilot.npz') as ref, np.load(base.with_suffix('.npz')) as resumed:
    assert np.array_equal(ref['w'][:3], resumed['w'][::50])
~~~
