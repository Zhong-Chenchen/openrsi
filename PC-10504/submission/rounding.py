"""Sharp joint print-precision stress tests of CODATA Table XI closures."""
from pathlib import Path
import json
import math
import sympy as sp

HERE = Path(__file__).resolve().parents[1]
TABLE = json.loads((HERE / "literature/tablexi_matrix.json").read_text())
LABELS = TABLE["labels"]
Q = sp.Rational
Y = sp.Matrix([Q(x) for x in TABLE["y_kHz"]])
S = sp.Matrix([Q(x) for x in TABLE["sigma_kHz"]])
X = sp.Matrix([[Q(x) for x in row] for row in TABLE["design_matrix"]])
R = sp.eye(29)
for pair, value in TABLE["correlations"].items():
    a, b = (LABELS.index(name) for name in pair.split(","))
    R[a, b] = R[b, a] = Q(value)
# kHz decimal places as typeset, including trailing zeroes (Table XI).
PLACES = [0, 0, 0, 0, 3, 3, 3, 1, 2, 1, 1, 1, 1, 1, 1,
          1, 1, 1, 1, 0, 0, 1, 1, 0, 0, 0, 1, 0, 1]
HALF = sp.Matrix([Q(1, 2*10**p) for p in PLACES])
FLAGGED = [11, 12, 13, 14, 21, 22]


def tail_interval(q, df):
    """Rational bounds on the exact even-df chi-square survival function."""
    x = q/2
    assert 0 < x < 10 and df in (4, 6)
    numerator = sum(x**j / math.factorial(j) for j in range(df//2))
    total = term = Q(1)
    for j in range(1, 65):
        term *= x/j
        total += term
    rest = term*x/65 / (1-x/66)
    return numerator/(total+rest), numerator/total


def evaluate(L, location, scale, unlisted, listed):
    """Construct the candidate corner and verify its exact supporting plane."""
    M = L*sp.diag(*S)
    w0 = L.T*(M*R*M.T).inv()*(L*Y)
    sign = w0.applyfunc(sp.sign)
    active = [i for i in range(29) if sign[i]]
    shift = location*HALF.multiply_elementwise(sign)
    yc = Y-shift
    sc = S+scale*HALF
    Rc = R.copy()
    for i in active:
        for j in active:
            if i < j:
                dr = listed if R[i, j] else unlisted
                Rc[i, j] = Rc[j, i] = R[i, j] + dr*sign[i]*sign[j]
    # Check the full correlation, including all rows invisible to L.
    _, pivots = Rc.LDLdecomposition(hermitian=False)
    assert all(x > 0 for x in pivots.diagonal())
    V = L*sp.diag(*sc)*Rc*sp.diag(*sc)*L.T
    b = L*yc
    v = V.inv()*b
    w = L.T*v
    assert w.applyfunc(sp.sign) == sign
    # At these signs Rc maximizes the quadratic over all correlation entries.
    # Its derivative in any active marginal sigma is positive on the entire box.
    derivatives = []
    for i in active:
        lower = 0
        for j in active:
            coef = w[i]*w[j]*Rc[i, j]
            lower += coef*S[j] - abs(coef)*scale*HALF[j]
        derivatives.append(2*lower)
    assert min(derivatives) > 0
    q = (b.T*v)[0]
    assert (2*v.dot(b) - v.dot(V*v)) == q
    p_lo, p_hi = tail_interval(q, L.rows)
    return dict(df=L.rows, q=str(q), q_display=float(q), p_display=float(p_lo),
                p_above_05=bool(p_lo > Q(1, 20)), p_below_05=bool(p_hi < Q(1, 20)),
                p_below_01=bool(p_hi < Q(1, 100)),
                radius=[str(x) for x in (location, scale, unlisted, listed)],
                min_ldl_pivot=str(min(pivots.diagonal())), derivative_floor=str(min(derivatives)),
                positive=[LABELS[i] for i in active if sign[i] > 0],
                negative=[LABELS[i] for i in active if sign[i] < 0],
                row_dual=[str(x) for x in w])


def main():
    tests = {"printed": (0, 0, 0, 0), "frequencies": (1, 0, 0, 0),
             "uncertainties": (0, 1, 0, 0), "correlations": (0, 0, Q(1,10000), Q(1,20000)),
             "simultaneous": (1, 1, Q(1,10000), Q(1,20000))}
    result = {}
    for key, design in [("all", X), ("six_free", X.row_join(sp.eye(29)[:, FLAGGED]))]:
        L = sp.Matrix.hstack(*design.T.nullspace()).T
        assert L.rows == (6 if key == "all" else 4)
        experiments = {name: evaluate(L, *args) for name, args in tests.items()}
        if key == "six_free":
            for radius in ["0.80358593", "0.80358594"]:
                experiments["frequency_" + radius] = evaluate(L, Q(radius), 0, 0, 0)
            assert experiments["frequency_0.80358593"]["p_below_05"]
            assert experiments["frequency_0.80358594"]["p_above_05"]
            assert experiments["uncertainties"]["p_above_05"]
            assert experiments["correlations"]["p_below_05"]
        else:
            assert experiments["simultaneous"]["p_below_01"]
        result[key] = experiments
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
