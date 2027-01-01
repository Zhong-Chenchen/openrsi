"""Recompute the reported line fits, three cutoff tests and the wall example."""
import csv
import json
from pathlib import Path

import numpy as np
import sympy as sp

ROOT = Path(__file__).resolve().parents[1]


def rows(name):
    with (ROOT / "results" / name).open() as stream:
        return list(csv.DictReader(stream))


def slope(x, y):
    design = np.column_stack([np.ones_like(x), x])
    return float(np.linalg.lstsq(design, y, rcond=None)[0][1])


def line_fits():
    points = rows("fig3_vector_lines.csv")
    fits = []
    for fit in rows("fig3_vector_slopes.csv"):
        if fit["window"] != "scaling_2_8":
            continue
        curve = [row for row in points if row["panel"] == fit["panel"]
                 and row["wi"] == fit["wi"] and 2 <= float(row["k"]) <= 8]
        x = np.log([float(r["k"]) for r in curve])
        y = np.log([float(r["value"]) for r in curve])
        value = slope(x, y)
        assert len(curve) == int(fit["n"]) and abs(value - float(fit["slope"])) < 1e-10
        fits.append([fit["panel"], int(fit["wi"]), value])
    assert len(fits) == 14
    return fits


def cutoffs():
    samples = rows("figS1_points.csv")
    wi = sorted({int(r["Wi"]) for r in samples})
    assert wi == [80, 85, 90, 95, 100, 120, 150]
    fits = {}
    for panel in ["velocity", "stretch"]:
        results = {}
        for drop in [0.5, 1.0, 1.5]:
            cuts = []
            for number in wi:
                curve = sorted((float(r["kx"]), float(r["log_spectrum"])) for r in samples
                               if r["panel"] == panel and int(r["Wi"]) == number)
                x, y = np.asarray(curve).T
                median = np.median(y[(x >= 1) & (x <= 5)])
                cuts.append(float(min(x[(x > 5) & (x <= 79) & (y < median - drop)])))
            results[str(drop)] = {"cutoffs": cuts, "slope": slope(np.log(wi), np.log(cuts))}
        fits[panel] = results
    return fits


def wall_example():
    x, y, z = sp.symbols("x y z", real=True)
    k, a = sp.symbols("k a", positive=True)
    psi = y * (1 - y*y)**2 * sp.cos(k*x)
    velocity = sp.Matrix([psi.diff(y), -psi.diff(x), 0])
    gradient = velocity.jacobian([x, y, z])
    stress = -a * (gradient + gradient.T)
    assert gradient.trace().expand() == 0
    assert stress == stress.T and stress.trace().expand() == 0
    for wall in [-1, 1]:
        assert velocity.subs(y, wall) == sp.zeros(3, 1)
    assert velocity[0].subs(y, 0) == sp.cos(k*x)
    divergence = sp.Matrix([sum(stress[i, j].diff(coord)
                                for j, coord in enumerate([x, y, z])) for i in range(3)])
    laplacian = velocity.diff(x, 2) + velocity.diff(y, 2)
    assert (divergence + a * laplacian).applyfunc(sp.simplify) == sp.zeros(3, 1)
    return "PASS: solenoidal, no slip, nonzero centreline, symmetric trace-free stress, Stokes balance"


if __name__ == "__main__":
    print(json.dumps({"line_fits": line_fits(), "thresholds": cutoffs(), "wall": wall_example()}, indent=2))
