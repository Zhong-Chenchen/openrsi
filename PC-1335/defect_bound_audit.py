#!/usr/bin/env python3
"""Exact audit of the positive-b defect bounds in PC-1335.

The script uses only integer/rational arithmetic for the face-size inequalities
and for the trivalent-vertex certificate.  It has no third-party dependencies.

The convention is the cyclic sector-angle RMS.  At a trivalent vertex the
three sector deviations delta satisfy delta_1 + delta_2 + delta_3 = 0.
"""

from __future__ import annotations

import argparse
from fractions import Fraction
from itertools import combinations_with_replacement
import math


ZERO = Fraction(0)


def d_of(n: int) -> int:
    return n - 6


def c_of(n: int) -> Fraction:
    """The face Cauchy cost d^2/N."""
    d = d_of(n)
    return Fraction(d * d, n)


def suggested_rhs(n: int) -> Fraction:
    d = d_of(n)
    return Fraction(6 * abs(d) - d, 35)


def suggested_slack(n: int) -> Fraction:
    return c_of(n) - suggested_rhs(n)


def face_angle_constants() -> dict[str, Fraction | float]:
    """Constants from the face and corner counting identities."""
    # E_face[d^2/N] <= 54 b^2/pi^2.
    return {
        "cauchy_cost_upper": Fraction(54, 1),
        "old_indicator_cost": Fraction(1, 7),
        "suggested_affine_cost": Fraction(6, 35),
        "old_p_constant": Fraction(378, 1),
        "suggested_p_constant": Fraction(315, 1),
        "old_p_constant_over_pi2": 378 / math.pi**2,
        "suggested_p_constant_over_pi2": 315 / math.pi**2,
        "old_b_for_p_bound_one": math.pi / math.sqrt(378),
        "suggested_b_for_p_bound_one": math.pi / math.sqrt(315),
    }


def pair_ratio(d_minus: int, d_plus: int) -> Fraction:
    """Minimum E[d^2/N] per defect for a two-point zero-mean law."""
    if not (d_minus < 0 < d_plus):
        raise ValueError("the support must straddle zero")
    c_minus = Fraction(d_minus * d_minus, d_minus + 6)
    c_plus = Fraction(d_plus * d_plus, d_plus + 6)
    # Defect-conditioned weights forced by E[d]=0.
    w_minus = Fraction(d_plus, d_plus - d_minus)
    w_plus = Fraction(-d_minus, d_plus - d_minus)
    return w_minus * c_minus + w_plus * c_plus


def s_of(n: int) -> Fraction:
    """Normalized face charge s=(N-6)/N."""
    return Fraction(n - 6, n)


def vertex_values(face_sizes: tuple[int, int, int]) -> tuple[Fraction, Fraction, Fraction, Fraction]:
    """Return (q, A, P, certificate slack) for one vertex type.

    A is the lower bound on b^2/pi^2 per vertex after the face-mean
    decomposition.  P is the corresponding face-defect count per vertex.
    """
    s_values = [s_of(n) for n in face_sizes]
    q = sum(s_values, ZERO)
    A = sum((s * s for s in s_values), ZERO) / 27 + q * q / 81
    P = 2 * sum(
        (Fraction(int(n != 6), n) for n in face_sizes),
    )
    kappa = Fraction(43, 13230)
    # A - kappa P + (17/19845) q >= 0.
    slack = A - kappa * P + Fraction(17, 19845) * q
    return q, A, P, slack


def g_of(n: int) -> Fraction:
    """One-coordinate part of the vertex certificate."""
    s = s_of(n)
    return s * s / 27 - Fraction(43, 6615) * Fraction(int(n != 6), n) + Fraction(17, 19845) * s


def check_suggested_inequality() -> tuple[list[int], list[int], Fraction]:
    """Check N=3,...,10000 and return equality cases and negative cases."""
    equalities: list[int] = []
    negatives: list[int] = []
    min_slack: Fraction | None = None
    for n in range(3, 10001):
        slack = suggested_slack(n)
        if slack == 0:
            equalities.append(n)
        if slack < 0:
            negatives.append(n)
        if min_slack is None or slack < min_slack:
            min_slack = slack
    assert min_slack is not None
    return equalities, negatives, min_slack


def check_vertex_certificate(max_n: int) -> tuple[int, list[tuple[int, int, int]], Fraction]:
    """Exhaustively check the integer certificate on 3<=N<=max_n."""
    count = 0
    zeros: list[tuple[int, int, int]] = []
    minimum: Fraction | None = None
    for face_sizes in combinations_with_replacement(range(3, max_n + 1), 3):
        count += 1
        slack = vertex_values(face_sizes)[3]
        if slack < 0:
            raise AssertionError(f"negative vertex certificate at {face_sizes}: {slack}")
        if slack == 0:
            zeros.append(face_sizes)
        if minimum is None or slack < minimum:
            minimum = slack
    assert minimum is not None
    return count, zeros, minimum


def print_report(max_n: int) -> None:
    equalities, negatives, min_slack = check_suggested_inequality()
    constants = face_angle_constants()

    print("PC-1335 defect-bound audit")
    print("angle convention: cyclic sector angles in radians")
    print()
    print("1. Suggested integer inequality")
    print("   N        d^2/N       (6|d|-d)/35       slack")
    for n in range(3, 13):
        print(
            f"   {n:2d}  {str(c_of(n)):>10s}  {str(suggested_rhs(n)):>16s}"
            f"  {str(suggested_slack(n)):>10s}"
        )
    print("   checked range: N=3,...,10000")
    print(f"   equality cases: {equalities}")
    print(f"   negative cases: {negatives}")
    print(f"   minimum slack in checked range: {min_slack}")
    print("   symbolic cases: d=-k gives 6*k*(k-1)/(5*(6-k)); d=k gives 6*k*(k-1)/(7*(6+k))")
    print()

    print("2. Face/Cauchy constants")
    print("   E_face[N]=6")
    print("   E_face[d^2/N] <= 54 b^2/pi^2")
    print(f"   old indicator cost: {constants['old_indicator_cost']}")
    print(f"   suggested affine cost after E[d]=0: {constants['suggested_affine_cost']}")
    print(f"   old p_nonhex constant: {constants['old_p_constant']} / pi^2 = {constants['old_p_constant_over_pi2']:.12g}")
    print(f"   suggested p_nonhex constant: {constants['suggested_p_constant']} / pi^2 = {constants['suggested_p_constant_over_pi2']:.12g}")
    print(f"   b where the old bound reaches 1: {constants['old_b_for_p_bound_one']:.12g}")
    print(f"   b where the suggested bound reaches 1: {constants['suggested_b_for_p_bound_one']:.12g}")
    print()

    print("3. Zero-mean two-point check")
    ratios: list[tuple[Fraction, int, int]] = []
    for d_minus in range(-3, 0):
        for d_plus in range(1, 41):
            ratios.append((pair_ratio(d_minus, d_plus), d_minus, d_plus))
    ratios.sort()
    for ratio, d_minus, d_plus in ratios[:6]:
        print(f"   d=({d_minus},{d_plus}) cost/defect = {ratio} = {float(ratio):.12g}")
    print("   the minimum is 6/35 at d=(-1,+1), so E[d]=0 alone cannot improve 6/35")
    print()

    print("4. Trivalent-vertex certificate")
    print("   s_N=(N-6)/N, q=sum_i s_Ni")
    print("   A=sum_i s_Ni^2/27 + q^2/81, P=2 sum_i 1_{N_i!=6}/N_i")
    print("   b^2/pi^2 >= E_vertex[A], p_nonhex=E_vertex[P], E_vertex[q]=0")
    print("   certificate: A - (43/13230) P + (17/19845) q >= 0")
    print("   g(6)=0, and for N!=6")
    print("     g(N)=[752 N^2 - 9051 N + 26460]/(19845 N^2)")
    print("   g(N) is positive for N<=5 and N>=8, g(5)=1/99225, g(7)=-1/19845")
    print("   exact zero certificate types: (5,6,7), (5,7,7), (6,6,6)")
    for face_sizes in [(5, 5, 7), (5, 6, 7), (6, 6, 7), (5, 7, 7), (6, 7, 7), (7, 7, 7)]:
        q, A, P, slack = vertex_values(face_sizes)
        print(f"   {face_sizes}: q={q}, A={A}, P={P}, slack={slack}")
    count, zeros, minimum = check_vertex_certificate(max_n)
    print(f"   exhaustive check: {count} triples with 3<=N_i<={max_n}")
    print(f"   checked zeros: {zeros}")
    print(f"   minimum checked slack: {minimum}")
    print(f"   improved p_nonhex constant: 13230/43 / pi^2 = {(13230/43)/math.pi**2:.12g}")
    print(f"   b where improved bound reaches 1: {math.pi/math.sqrt(13230/43):.12g}")
    print()

    print("5. Interpretation and limits")
    print("   The 13230/43 certificate uses only face means, residual Cauchy, and the local three-sector sum.")
    print("   It is tight for the relaxed distribution of vertex types with weights 3/5 on (5,6,7) and 2/5 on (5,7,7).")
    print("   Actual planar realizability of that extremal mixture is not asserted.")
    print("   The bound does not prove six-fold decorrelation or a PC-1335 construction.")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-n", type=int, default=80)
    args = parser.parse_args()
    if args.max_n < 8:
        raise SystemExit("--max-n must be at least 8")
    print_report(args.max_n)


if __name__ == "__main__":
    main()
