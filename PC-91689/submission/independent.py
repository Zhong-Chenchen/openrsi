"""Independent grid quadrature of the rotated wavefunction, no closed Gaussian propagation."""
import math
import numpy as np

p = np.linspace(-12.0, 12.0, 2401)
step = p[1] - p[0]
raw = np.exp(-p*p/2) + 0.7*np.exp(-3*p*p/2)
norm = np.trapezoid(raw**2, p)
variance = np.trapezoid(p*p*raw**2, p) / norm
scale = math.sqrt(2*variance)
psi = math.sqrt(scale/norm) * (np.exp(-(scale*p)**2/2) + 0.7*np.exp(-3*(scale*p)**2/2))
vac = np.pi**(-0.25) * np.exp(-p*p/2)
fidelity = np.trapezoid(vac * psi, p)**2
print(f'Grid points={len(p)} extent=12 step={step:.3f} fidelity_ref={fidelity:.12f}')
for delta in (0.01, 0.10, 0.30, 0.49):
    phi = math.pi/2 - math.atan(2*delta)
    sin_phi, cos_phi = math.sin(phi), math.cos(phi)
    incoming = psi * np.exp(0.5j * p*p * cos_phi / sin_phi)
    densities = []
    for start in range(0, len(p), 100):
        x = p[start:start+100]
        kernel = np.exp(-1j*np.outer(x, p)/sin_phi)
        amplitudes = np.trapezoid(kernel * incoming, p, axis=1) / math.sqrt(2*math.pi*sin_phi)
        densities.extend(abs(amplitudes)**2)
    density = np.asarray(densities)
    entropy = -np.trapezoid(density * np.log(np.maximum(density, 1e-300)), p)
    mass = np.trapezoid(density, p)
    margin = 2*entropy - math.log(math.pi*math.e)
    weight = 2*(1-4*delta**2)/(1+4*delta**2)
    bound = -weight*math.log(fidelity)
    assert abs(mass - 1) < 1e-8 and margin > bound > 0
    print(f'delta={delta:.2f} mass={mass:.12f} m={margin:.12f} bound={bound:.12f}')
print('PASS: independently integrated rotated wavefunctions')
