"""Newton correction of a finite periodic wall-and-disk union.

Use the derivative of the symmetric horizontal slices, including the lens
outside the wall when two bonded disks overlap. No upstream code imports.
"""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.linalg import cho_factor, cho_solve
from scipy.special import j1, roots_legendre

from union_modes import HALF, RADIUS, check_contacts, geometry, spectrum, target_modes, witness


def slices(p, t, length, low, high, order):
    """Value and derivatives for length and rotation of each bond.

    Inside and outside the strip, the signed half-length is ell/2-h(y).
    All moving boundaries have zero width, so the boundary term vanishes.
    """
    f = np.zeros_like(p)
    radial = np.zeros_like(p)
    angular = np.zeros_like(p)
    for x, weight in zip(*roots_legendre(order)):
        y = low + (high-low)*(x+1)/2
        scale = 2*weight*(high-low)
        w = length/2 - np.sqrt(RADIUS**2-y*y)
        z = p*w
        sinc = np.sinc(z/np.pi)
        dz = np.divide(np.cos(z) - sinc, z, out=np.zeros_like(p), where=np.abs(z) > 1e-4)
        small = np.abs(z) <= 1e-4
        dz[small] = z[small]*(-1/3 + z[small]**2/30)
        f += scale*np.cos(t*y)*w*sinc
        radial += scale*np.cos(t*y)*np.cos(z)/2
        angular += scale*(np.sin(t*y)*y*p*w*sinc + np.cos(t*y)*t*w*w*dz)
    return f, radial, angular


def linearize(points, edges, modes, order=6):
    n = len(points)
    mid, u, normal, length = geometry(points, edges)
    threshold = 2*np.sqrt(RADIUS**2-HALF**2)
    outside = length < threshold
    ymax = np.sqrt(RADIUS**2-(length[outside]/2)**2)
    # For each vertex store three incident edge indices and endpoint signs.
    vertex = edges.ravel()
    permutation = np.argsort(vertex)
    assert np.all(np.bincount(vertex, minlength=n) == 3)
    incident = (permutation//2).reshape(n, 3)
    signs = ((permutation % 2)*2-1).reshape(n, 3)
    values = np.empty(len(modes), dtype=complex)
    jacobian = np.empty((len(modes), 2*n), dtype=complex)
    for first in range(0, len(modes), 64):
        index = slice(first, first+64)
        k = modes[index]*(2*np.pi/np.sqrt(n))
        norm = np.linalg.norm(k, axis=1)
        radius_ft = 2*np.pi*RADIUS*j1(RADIUS*norm)/norm
        disks = np.exp(-1j*(k @ points.T))*radius_ft[:, None]
        p, t = k @ u.T, k @ normal.T
        terms = slices(p, t, length, 0., HALF, order)
        if len(ymax):
            extra = slices(p[:, outside], t[:, outside], length[outside], HALF, ymax, 12)
            for combined, correction in zip(terms, extra):
                combined[:, outside] += correction
        f, radial, angular = terms
        phase = np.exp(-1j*(k @ mid.T))
        walls = phase*f
        values[index] = disks.sum(axis=1) + walls.sum(axis=1)
        for axis in range(2):
            diff = phase*(radial*u[:, axis] + angular*normal[:, axis]/length)
            trans = -.5j*k[:, axis, None]*walls
            g = -1j*k[:, axis, None]*disks
            for slot in range(3):
                e = incident[:, slot]
                g += trans[:, e] + diff[:, e]*signs[:, slot]
            jacobian[index, axis::2] = g
    return values, np.vstack((jacobian.real, jacobian.imag))


def residual(z):
    return np.concatenate((z.real, z.imag))


def test_jacobian(points, edges, modes):
    chosen = modes[::31]
    v = np.random.default_rng(1335).normal(size=points.shape)
    v /= np.linalg.norm(v)
    eps = 1e-5
    f, J = linearize(points, edges, chosen)
    truth = spectrum(points, edges, chosen, 12)[1]
    a, b = [spectrum(points+sign*eps*v, edges, chosen, 12)[1] for sign in (1, -1)]
    error = np.max(np.abs(residual((a-b)/(2*eps)) - J @ v.ravel()))
    print(json.dumps({"difference_step": eps, "seed": 1335, "modes": len(chosen),
                      "amplitude_error": float(max(abs(f-truth))),
                      "max_directional_error": float(error)}), flush=True)
    assert error < 2e-7 and max(abs(f-truth)) < 1e-10


def stats(points, edges):
    _, direction, _, lengths = geometry(points, edges)
    angles = np.arctan2(direction[:, 1], direction[:, 0])
    opposite = (angles + 2*np.pi) % (2*np.pi) - np.pi
    paired = np.column_stack((angles, opposite))
    order = np.argsort(edges.ravel())
    around = np.sort(paired.ravel()[order].reshape(-1, 3), axis=1)
    gaps = np.diff(np.column_stack((around, around[:, 0]+2*np.pi)), axis=1)
    return {"a": float(np.std(lengths)/np.mean(lengths)),
            "b_deg": float(np.degrees(np.sqrt(np.mean((gaps-2*np.pi/3)**2)))),
            "shortest": float(min(lengths))}


def repair(label, output, steps):
    initial, edges = witness(label)
    points = initial.copy()
    modes = target_modes(len(points))
    L = np.sqrt(len(points))
    print(json.dumps({"label": label, "n": len(points), "modes": len(modes)}), flush=True)
    start = check_contacts(points, edges)
    test_jacobian(points, edges, modes)
    for step in range(steps):
        values, J = linearize(points, edges, modes)
        chi = max(abs(values))**2/len(points)
        row = {"iteration": step, "max_chi": float(chi), **stats(points, edges)}
        print(json.dumps(row), flush=True)
        if chi < 1e-25:
            break
        gram = cho_factor(J @ J.T)
        move = -J.T @ cho_solve(gram, residual(values))
        points = (points + move.reshape(-1, 2)) % L
        current = check_contacts(points, edges)
        if current["disk_pairs"] != start["disk_pairs"]:
            print(json.dumps({"after_step": step+1, "previous_pairs": start["disk_pairs"],
                              "current_pairs": current["disk_pairs"]}), flush=True)
        start = current
    signed, actual = spectrum(points, edges, modes, 12)
    delta = (points-initial+L/2) % L - L/2
    print(json.dumps({"final": stats(points, edges),
                      "position_rms": float(np.sqrt(np.mean(np.sum(delta**2, axis=1)))),
                      "position_max": float(max(np.linalg.norm(delta, axis=1))),
                      "max_chi_additive": float(max(abs(signed))**2/len(points)),
                      "max_chi_union": float(max(abs(actual))**2/len(points)),
                      "contacts": check_contacts(points, edges)}), flush=True)
    assert max(abs(actual))**2/len(points) < 1e-20
    np.savez(output, points=points, edges=edges, modes=modes, amplitude=actual)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--label", default="N2000_s201_unreg_src_cell")
    parser.add_argument("--steps", default=6, type=int)
    parser.add_argument("--output", type=Path, default=Path(__file__).with_name("repaired.npz"))
    args = parser.parse_args()
    repair(args.label, args.output, args.steps)
