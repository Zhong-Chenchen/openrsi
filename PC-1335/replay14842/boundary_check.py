"""Independent Fourier audit by an exposed-boundary integral.

The input samples are small enough that all modes and all boundary pieces
are included. This code integrates no disk-lens or cap-trim area formulas.
"""
import json
from pathlib import Path

import numpy as np
from scipy.special import jvp

from union_modes import HALF, RADIUS, check_contacts, spectrum, target_modes, witness


def boundary(points, edges, modes, harmonics=18):
    n = len(points)
    L = np.sqrt(n)
    i, j = edges.T
    d = points[j] - points[i]
    d -= np.floor(d/L + .5)*L
    ell = np.sqrt((d*d).sum(axis=1))
    direction = np.arctan2(d[:, 1], d[:, 0])
    half_angle = np.maximum(np.arcsin(HALF/RADIUS),
                            np.arccos(np.minimum(ell/(2*RADIUS), 1)))
    # The union perimeter at a vertex is the circle minus three intervals.
    vertex = np.r_[i, j]
    angle = np.r_[direction, direction+np.pi] % (2*np.pi)
    cut = np.tile(half_angle, 2)
    order = np.lexsort((angle, vertex)).reshape(n, 3)
    gaps = (np.roll(angle[order], -1, axis=1)-angle[order]) % (2*np.pi)
    assert np.all(gaps > cut[order]+np.roll(cut[order], -1, axis=1))

    k = (2*np.pi/L)*modes
    q = np.hypot(k[:, 0], k[:, 1])
    psi = np.arctan2(k[:, 1], k[:, 0])
    # Jacobi-Anger expansion on each arc, followed by the radial derivative.
    # The real angular weight combines the m and -m harmonics.
    arcs = np.zeros((len(modes), n), dtype=complex)
    for m in range(harmonics+1):
        if m == 0:
            measure = 2*np.pi - np.sum(2*cut[order], axis=1)
            angular = measure[None, :]
        else:
            missing = np.exp(1j*m*angle) * (2*np.sin(m*cut)/m)
            measure = -missing[order].sum(axis=1)
            angular = 2*np.real(np.exp(-1j*m*psi[:, None])*measure)
        factor = (-RADIUS/q)*((-1j)**m)*jvp(m, q*RADIUS)
        arcs += factor[:, None]*angular
    result = (arcs*np.exp(-1j*(k @ points.T))).sum(axis=1)
    along = d / ell[:, None]
    across = np.column_stack([-along[:, 1], along[:, 0]])
    exposed = np.maximum(0, ell-2*np.sqrt(RADIUS**2-HALF**2))
    kx, ky = k @ along.T, k @ across.T
    sides = 2*ky*np.sin(HALF*ky)/(q[:, None]**2)
    sides *= exposed*np.sinc(kx*exposed/(2*np.pi))
    midpoint = points[i]+d/2
    result += (sides*np.exp(-1j*(k @ midpoint.T))).sum(axis=1)
    return result


def run(label, filename):
    points, edges = witness(label)
    data = np.load(Path(__file__).with_name(filename), allow_pickle=False)
    assert np.array_equal(edges, data["edges"])
    n = len(points)
    modes = target_modes(n)
    assert np.array_equal(modes, data["modes"])
    audit = {"input": label, "modes": len(modes)}
    for state, x in (("before", points), ("after", data["points"])):
        contacts = check_contacts(x, edges)
        arcs = boundary(x, edges, modes)
        signed, actual = spectrum(x, edges, modes, 12)
        error = float(max(abs(arcs-actual)))
        assert error < 2e-11
        if state == "after":
            assert max(abs(actual-data["amplitude"])) < 1e-11
            assert max(abs(arcs))**2/n < 1e-22
        audit[state] = {"pairs": len(contacts["disk_pairs"]),
                        "max_chi_signed": float(max(abs(signed))**2/n),
                        "max_chi_area": float(max(abs(actual))**2/n),
                        "max_chi_boundary": float(max(abs(arcs))**2/n),
                        "max_amplitude_discrepancy": error}
    print(json.dumps(audit), flush=True)


if __name__ == "__main__":
    for seed in range(101, 107):
        run(f"N800_s{seed}_unreg_src_cell", f"repaired_{seed}.npz")
    run("N2000_s201_unreg_src_cell", "repaired.npz")
