import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np

from example_classical_schmidt import state, alpha_w
from example_open_bell_diagonal import info as open_info, state as open_state, pauli_correlations
from scan import concurrence, eof_from_c, entropy, reduced


def main():
    a = alpha_w()
    expected = 1.3608021083178212
    assert abs(a - expected) < 1e-15, (a, expected)
    psi = state()
    dims = (2,) * 6
    E = entropy(reduced(psi, dims, (0, 1, 2)))
    es = np.array([[eof_from_c(concurrence(reduced(psi, dims, (i, 3 + j)))) for j in range(3)] for i in range(3)])
    lhs = float(np.sum(es ** a))
    k = math.floor(E)
    rhs = k + max(0.0, E - k) ** a
    assert lhs <= rhs + 1e-12, (lhs, rhs)
    assert int(np.count_nonzero(es > 1e-10)) == 5
    assert [int(np.count_nonzero(row > 1e-10)) for row in es] == [2, 0, 3]
    p = np.array([0.4, 0.3, 0.2, 0.1])
    assert abs(p[0] * p[3] - p[1] * p[2]) > 1e-3
    open_psi, open_p = open_state()
    open_dims = (2,) * 5
    open_rho = reduced(open_psi, open_dims, (0, 1))
    Iq, Icl, J1, J2, _, _, _ = open_info(open_rho)
    assert abs(Iq - 0.418998455700726) < 1e-12
    assert abs(Icl - 0.3901596952836) < 1e-12
    assert abs(J1 - Icl) < 1e-12 and abs(J2 - Icl) < 1e-12
    assert J1 + J2 - Iq > 0.3
    assert 2 * Icl - Iq > 0.3
    assert int(np.linalg.matrix_rank(pauli_correlations(open_rho), tol=1e-10)) == 3
    here = Path(__file__).resolve().parent
    for script, output in [('example_classical_schmidt.py', 'example_output.txt'),
                           ('example_open_bell_diagonal.py', 'open_example_output.txt')]:
        actual = subprocess.check_output([sys.executable, '-B', str(here / script)], text=True)
        assert actual == (here / output).read_text(), output
    open_edges = np.array([[eof_from_c(concurrence(reduced(open_psi, open_dims, (i, 2 + j)))) for j in range(3)] for i in range(2)])
    assert open_edges[0, 2] > 0.17
    scan = json.loads((here / 'numeric_scan_output.json').read_text())
    assert scan['records'] == 36249
    assert scan['failures'] == []
    assert scan['counterexamples'] == []
    print('alpha_W', repr(a))
    print('example E lhs rhs gap', repr(E), repr(lhs), repr(rhs), repr(lhs-rhs))
    print('example edge_count row_supports', int(np.count_nonzero(es > 1e-10)), [int(np.count_nonzero(row > 1e-10)) for row in es])
    print('spectrum_cross_difference', repr(float(p[0] * p[3] - p[1] * p[2])))
    print('open_Iquantum_Iclassical_Js', repr(Iq), repr(Icl), repr(J1), repr(J2))
    print('open_condition_gap', repr(J1 + J2 - Iq), 'sufficient_gap', repr(2 * Icl - Iq))
    print('reconstructed_outputs=PASS active_B3_EOF', repr(open_edges[0, 2]))
    print('numeric_records', scan['records'], 'failures', len(scan['failures']), 'counterexamples', len(scan['counterexamples']))
    print('verification=PASS')


if __name__ == '__main__':
    main()

