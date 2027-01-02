"""Check two concrete applications of the analytic sufficient conditions."""
from math import atan2, cos, hypot, pi, sqrt, tanh
import platform
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from rectangle_baseline import root


def area(vertices):
    return sum(a[0]*b[1]-a[1]*b[0] for a, b in zip(vertices, np.roll(vertices, -1, axis=0))) / 2


def edge_normals(vertices):
    edges = np.roll(vertices, -1, axis=0) - vertices
    return np.array([[e[1], -e[0]] / np.linalg.norm(e) for e in edges])


def max_gap(normals):
    angles = sorted(atan2(n[1], n[0]) % (2*pi) for n in normals)
    gaps = [((angles[(i+1) % len(angles)] - angles[i]) % (2*pi), angles[i]) for i in range(len(angles))]
    gap, start = max(gaps)
    return gap, start + gap / 2


def trapezoid_integrals(beta, order=80):
    q = root(1, beta)
    points, weights = np.polynomial.legendre.leggauss(order)
    ys = points / 2
    norm = energy = boundary = 0.0
    for y, wy in zip(ys, weights / 2):
        width = 1 - 0.8*y
        xs = points * width / 2
        values = np.cosh(q*xs) * np.cosh(q*y)
        dx = q*np.sinh(q*xs)*np.cosh(q*y)
        dy = q*np.cosh(q*xs)*np.sinh(q*y)
        norm += wy * width / 2 * np.dot(weights, values**2)
        energy += wy * width / 2 * np.dot(weights, dx**2 + dy**2)
        boundary += wy * 2*hypot(1, 0.4) * (np.cosh(q*width/2)*np.cosh(q*y))**2
    for y in (-0.5, 0.5):
        width = 1 - 0.8*y
        boundary += width / 2 * np.dot(weights, (np.cosh(q*points*width/2)*np.cosh(q*y))**2)
    return q, energy, boundary, norm


def perturbation_example():
    beta = 1.0
    q, a, b, n = trapezoid_integrals(beta)
    source = np.array([[-0.7, -0.5], [0.7, -0.5], [0.3, 0.5], [-0.3, 0.5]])
    target = source.copy()
    target[2] += [0.0001, 0.00007]
    target /= sqrt(area(target))
    errors = []
    for ids in ((0, 1, 2), (0, 2, 3)):
        x, y, z = source[list(ids)]
        X, Y, Z = target[list(ids)]
        derivative = np.column_stack((Y-X, Z-X)) @ np.linalg.inv(np.column_stack((y-x, z-x)))
        errors.append(np.linalg.norm(derivative-np.eye(2), ord=2))
    epsilon = max(errors)
    sufficient = (1+epsilon)**2/(1-epsilon)**2*a-beta*(1-epsilon)*b+2*q*q*(1+epsilon)**2*n
    edges = np.roll(target, -1, axis=0)-target
    crosses = [abs(np.linalg.det(np.stack((edges[i], edges[i+2])))) for i in range(2)]
    assert abs(area(target)-1) < 1e-14 and min(crosses) > 1e-8 and sufficient < 0
    print(f"Perturbed trapezoid: epsilon={epsilon:.12g}, sufficient left side={sufficient:.12g}, opposite-edge determinants={crosses}")


def gap_example():
    vertices = np.array([[0., 0.], [2., 0.], [0.4, 0.3], [0., 1.]])
    vertices /= sqrt(area(vertices))
    normals = edge_normals(vertices)
    gap, middle = max_gap(normals)
    beta = 10.0
    q = root(1, beta)
    v = beta * np.array([cos(middle), np.sin(middle)]) / cos(gap/2)
    residual = max(normals @ v - beta)
    gap_bound = -beta**2 / cos(gap/2)**2
    square = -2*q*q
    assert gap > pi/2 and residual < 1e-12 and gap_bound < square
    print(f"Concave quadrilateral: gap={gap:.12g}, max boundary residual={residual:.3g}, bound={gap_bound:.12g}, square={square:.12g}")


if __name__ == '__main__':
    print('Python', platform.python_version(), 'NumPy', np.__version__)
    perturbation_example()
    gap_example()
    print('PASS analytic sufficient-condition examples')
