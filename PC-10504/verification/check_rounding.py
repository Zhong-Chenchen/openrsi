"""Verify row witnesses by a second transcription and integer vertex enumeration."""
from fractions import Fraction as F
from decimal import Decimal, getcontext
from itertools import product
from pathlib import Path
from math import factorial, lcm
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "submission"))
from closure_analysis import A, U
from baseline.reproduce_baseline import R_A

getcontext().prec = 65
NAMES = [f"A{i}" for i in range(1, 30)]
# Only 12 observations enter any of the six exact contrasts.
HALF = {k: F("0.05") for k in ("A8", "A12", "A22", "A23", "A27", "A29")}
HALF.update({k: F("0.5") for k in ("A24", "A25", "A26")})
HALF.update(A6=F("0.0005"), A7=F("0.0005"), A9=F("0.005"))


def check(case, data):
    weight = dict(zip(NAMES, map(F, data["row_dual"]), strict=True))
    active = [k for k in NAMES if weight[k]]
    sign = {k: 1 if weight[k] > 0 else -1 for k in active}
    assert [k for k in active if sign[k] == 1] == data["positive"]
    assert [k for k in active if sign[k] == -1] == data["negative"]
    assert set(active) == set(HALF) - ({"A9", "A22", "A12", "A23"} if case == "six_free" else set())
    location, scale, missing, listed = map(F, data["radius"])
    design = (ROOT / "verification/rational_design_matrix.csv").read_text().splitlines()[1:]
    rows = {line.split(",")[0]: list(map(F, line.split(",")[1:])) for line in design}
    for column in range(25):
        assert sum(weight[k]*rows[k][column] for k in active) == 0
    r = {(i, j): F(i == j) for i in NAMES for j in NAMES}
    for (i, j), value in R_A.items():
        r[i, j] = r[j, i] = F(str(value))
    for i in active:
        for j in active:
            if i != j:
                r[i, j] += sign[i]*sign[j]*(listed if r[i, j] else missing)
    # A positive definite feasible witness, checked by exact Schur elimination.
    schur = dict(r)
    for index, i in enumerate(NAMES):
        assert schur[i, i] > 0
        for j in NAMES[index+1:]:
            for k in NAMES[index+1:]:
                schur[j, k] -= schur[j, i]*schur[i, k]/schur[i, i]
    q = F(data["q"])
    sigma = {k: U[k]+scale*HALF[k] for k in active}
    y = {k: A[k]-sign[k]*location*HALF[k] for k in active}
    assert sum(weight[k]*y[k] for k in active) == q
    residual = {i: y[i] - sigma[i]*sum(r[i,j]*weight[j]*sigma[j] for j in active) for i in active}
    assert residual["A6"] == residual["A7"]
    assert 12*residual["A8"] == 3*residual["A6"]+4*residual["A24"]+8*residual["A25"]
    assert residual["A26"] == residual["A27"] == residual["A29"]
    if case == "all":
        assert residual["A9"] == residual["A22"] and residual["A12"] == residual["A23"]
    # A convex quadratic attains a maximum at a vertex. Clear denominators first.
    options = [tuple(sorted({weight[i]*(U[i]+h*scale*HALF[i]) for h in (-1, 1)})) for i in active]
    mult = lcm(*(x.denominator for pair in options for x in pair))
    options = [tuple(int(x*mult) for x in pair) for pair in options]
    matrix = [(i, j, int(r[a,b]*20000)*(1 if i==j else 2))
              for i, a in enumerate(active) for j, b in enumerate(active) if i <= j and r[a,b]]
    maximum = max(sum(c*z[i]*z[j] for i, j, c in matrix) for z in product(*options))
    assert F(maximum, 20000*mult**2) == q
    x = Decimal(q.numerator)/Decimal(2*q.denominator)
    p = (-x).exp()*sum(x**k/factorial(k) for k in range(data["df"]//2))
    assert abs(float(p) - data["p_display"]) < 1e-15
    assert (p < Decimal("0.01")) == data["p_below_01"]
    assert (p < Decimal("0.05")) == data["p_below_05"]
    assert (p > Decimal("0.05")) == data["p_above_05"]
    return 2**len(active) if scale else 1


if __name__ == "__main__":
    evidence = json.loads((ROOT / "verification/rounding.json").read_text())
    total = 0
    for name, tests in evidence.items():
        for test, result in tests.items():
            count = check(name, result)
            total += count
            print(name, test, count, result["q_display"], result["p_display"], "PASS")
    assert total == 2*(4096+256)+8
    print("PASS", total, "marginal uncertainty vertices, 12 exact row witnesses")
