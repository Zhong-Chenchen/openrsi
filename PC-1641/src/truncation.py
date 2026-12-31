"""Exact Galerkin diagnostic counterexample with an invisible global defect."""
from fractions import Fraction as Q
import json

from baseline import average, conv, euler, low, signed_pairs
from steady import add, damping, gradients, norm2


def kernel(p, q):
    return (p[1]*q[0] - p[0]*q[1])*(Q(1, norm2(p)) - Q(1, norm2(q)))


def setup(m, gain=8):
    n = 200*m
    d, dp, h = (n, n), (n+1, n), (0, 6*n)
    p, q, v = (-680*m, m), (1080*m, 11*m), (-800*m, -24*m)
    a = Q(2*(2*n*n+2*n+1), 2*n+1)
    delta = -Q(3, 4)*a*n**3*(kernel(d, h) + kernel(dp, h))
    assert delta == Q(n*n*(34*n*n + 16*n - 1), 4)
    b = -16*delta/(3*(gain*n)**4*kernel(p, v))
    assert kernel(p, v) < 0
    modes = [((1, 0), -1), (d, 2*n), (dp, a), (h, n),
             (p, gain*n), (q, gain*n), (v, b)]
    w = signed_pairs((x, y, Q(z, 2)) for (x, y), z in modes)
    md = Q(4*n*n + a*a, 2)
    other = Q((1+2*gain**2)*n*n+b*b, 2)
    shell = -Q(3, 4)-9*md/4-3*other
    return w, shell, delta, b, v


def inspect(m, gain=8):
    n, cutoff = 200*m, 1400*m
    w, shell, delta, b, v = setup(m, gain)
    nl = euler(w)
    d = damping(w, n)
    f = {k: -a for k, a in add(nl, d).items()}
    projected = low(nl, cutoff)
    assert w == low(w, 6*n)
    assert not add(add(nl, f), d)
    assert not add(add(projected, low(f, cutoff)), d)
    assert min(map(norm2, f)) >= (n//2)**2 and max(map(norm2, f)) <= (12*n)**2
    cube = conv(w, conv(w, w))
    assert 4*average(cube, nl) == 4*average(cube, projected) == 0
    # Remove the compensation wave. The nonlinear drift reappears, allowing
    # a separate check of the two fifth-degree contributions and their signs.
    unbalanced = {k: a for k, a in w.items() if k not in (v, (-v[0], -v[1]))}
    cube0 = conv(unbalanced, conv(unbalanced, unbalanced))
    assert 4*average(cube0, low(euler(unbalanced), cutoff)) == -4*delta
    assert shell < 0 < shell + delta
    if gain == 8:
        assert 0 < b < 2
    predicted = {'C': -Q(3, 2), 'B': -1, 'S': shell, 'E': -Q(1, 2), 'Z': -Q(1, 2)}
    gap = {}
    for k in (2, n//2-1):
        for label, g in gradients(w, k).items():
            export, recorded = -average(g, nl), -average(g, projected)
            pump, recorded_pump = average(g, f), average(g, low(f, cutoff))
            loss = average(g, d)
            assert export == predicted[label] == pump + loss
            assert recorded == recorded_pump + loss
            assert recorded - export == (delta if label == 'S' else 0)
            gap[label] = dict(full=export, projected=recorded, signed_damping=loss,
                              full_pump=pump, projected_pump=recorded_pump)
    # Show the failure as the nonlinear-output cutoff is increased. The
    # measured field itself is already exactly resolved at the first row.
    changes = []
    g = gradients(w, 2)['S']
    for threshold in (6*n, 7*n, 71*n//10, 15*n//2, 12*n):
        partial = low(nl, threshold)
        changes.append({'cutoff': threshold, 'shell_export': -average(g, partial),
                        'global_drift': 4*average(cube, partial)})
    assert changes[-1]['global_drift'] == 0
    assert changes[-1]['shell_export'] == shell
    return dict(n=n, gain=gain, b=b, shell_error=delta, gap=gap, scan=changes)


if __name__ == '__main__':
    cases = [inspect(m) for m in (1, 2, 11, 1000)]
    cases.append(inspect(1, gain=1))
    print(json.dumps(cases, indent=2, default=str))
