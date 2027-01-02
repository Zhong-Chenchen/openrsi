# Comparison with #18659 and exact Bell-diagonal optimization

Denis Titov's #18659, §6, already gives the same row-wise conditional-entropy inequality as `solution.md`, including independent rank-one measurements, the marginal sufficient test sum_i r_i <= S(A), its product-basis simplification, and full-dimensional examples. It explicitly states the stronger estimate Y <= sum_i r_i^alpha_W. Therefore our direct power test sum_i r_i^alpha_W <= G(S(A)) follows immediately from an inequality already in #18659. This note claims no new conditional inequality relative to that submission. Both earlier Bell-diagonal examples in `solution.md` and `separation.md` satisfy #18659's sum test. In particular, their gap from #18638 is not a gap from #18659's marginal criterion. The #18659 issue separately gives an all-basis separation from #18638 in its balanced high-entropy interval.

The following exact optimization describes a region in which the direct power test succeeds, #18659's *stated sum test on A* fails for every A-side POVM, and #18638's B <= 1 test fails for every product basis on A. This is a comparison of specific tests. Since #18659 already states Y <= sum_i r_i^alpha_W, the power-test conclusion also follows from its proof. We do not exclude its other conditions or the sum test applied on B.

## Exact formulas for any two-qubit Bell-diagonal marginal

Let

    rho_A = (II + t_1 XX + t_2 YY + t_3 ZZ)/4,
    t = max_j |t_j|,       u = h_2((1-t)/2),       E = S(rho_A),

with nonnegative Bell eigenvalues. Fix any purification on a multiqubit B register. For each A qubit independently, optimize the average conditional entropy over rank-one POVMs on the other A qubit. The exact optimum is u for each qubit, attained by projective measurement along a Pauli direction with coefficient of absolute value t. Indeed, a rank-one effect is proportional to I+n.sigma with |n|=1. Since the unmeasured marginal is maximally mixed, its conditional Bloch vector is diag(t_1,t_2,t_3)n. Its norm is at most t, and its entropy is at least u. Every effect of any POVM obeys this bound, while the two projectors along a maximum direction attain equality. Consequently the exact optimized values are

    min sum_i r_i = 2u,       min sum_i r_i^alpha_W = 2u^alpha_W.       (8)

The independent minimization on each side of A is legitimate because each row is allowed its own measurement. The same inequalities hold for general POVMs after rank-one refinement by concavity of entropy.

There is also an exact optimization of Qian's B over all local product bases. Let T be the real 3-by-3 correlation matrix in those bases and let z_1,z_2 denote their local Z directions in the original coordinates. The local marginals remain maximally mixed. For either of the two cube edges in direction 1 the determinant of the corresponding two-by-two principal compression is

    D = [1 - ||T z_2||^2]/16.

The two edges in direction 2 give [1 - ||T^T z_1||^2]/16. Thus

    B = 2 - ||T z_2||^2 - ||T^T z_1||^2 >= 2(1-t^2).                (9)

Here T on the right denotes the correlation matrix in the original Pauli coordinates. The maximum singular value is t. Choosing z_1,z_2 as a left and right singular vector for t attains equality. Hence min B=2(1-t^2), exactly.

Equations (8) and (9) give the exact region, among physical Bell-diagonal marginals, where all three stated comparisons hold:

    2u^alpha_W <= G(E),       2u > E,       t < 1/sqrt(2).             (10)

Replacing the first inequality by strict < gives an open region within the Bell-diagonal family. The last inequality is equivalent to min B>1. The second is equivalent to failure of the A-side sum test for every rank-one POVM. These statements concern neither #18659's other sufficient conditions nor the existence of a different proof.

## Exact example and a full-dimensional neighborhood

Take (t_1,t_2,t_3)=(3/5,7/10,-7/10). The Bell spectrum in order (Phi+,Phi-,Psi+,Psi-) is (1/20,1/10,3/4,1/10). In particular t=7/10, E=H(1/20,1/10,3/4,1/10), and u=h_2(3/20). Exact rational logarithm bounds prove

    1.19 < E < 1.192,       0.609 < u < 0.611.                         (11)

Hence 2u>E. Using 4/3<alpha_W<11/8 from the bounds stated in #18659, the following rational inequalities certify the strict power test:

    (17/20)^3 > 611/1000,
    2*(611/1000)*(17/20) < 11/10,
    (19/100)^11 > (1/10)^8.

The first two give 2u^alpha_W < 11/10. The third gives (E-1)^alpha_W > (19/100)^(11/8) > 1/10, so G(E)>11/10. By (9), every product basis has B >= 51/50 > 1, with equality attained. The exact rational assertions and a separate 256-basis numerical check of (9) are in `comparison_18659_check.py`.

The state is full rank and has a nonfactorizable Schmidt spectrum, since (3/4)(1/20) differs from (1/10)(1/10). Its correlation matrix has rank three and therefore its two A qubits have nonclassical correlations. Any purification can be embedded on three B qubits. The example has a strict power-test margin, a strict gap 2u-E for all measurements, and a strict lower bound on B. These properties persist under sufficiently small arbitrary perturbations of rho_A, giving a full-dimensional open neighborhood, and hence an open neighborhood on the five-qubit pure-state sphere around any such purification.

For the uniform POVM claim, rank-one qubit effects have unit Bloch directions on a compact sphere. Since the example is full rank, their outcome-normalized conditional states depend continuously on the marginal and the direction, uniformly in that direction. Each conditional entropy therefore remains uniformly close to its value at the example. A weighted average over any finite or continuous rank-one POVM inherits the bound. Uniformity of the B gap follows similarly from continuity over the compact set of product bases. The two fixed Z measurements continue to provide the strict power-test inequality. These observations avoid inferring an all-POVM statement from sampling.

## Reproduction

From the `PC-91711` directory, using Python 3.10.15 and NumPy 2.0.1:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B submission/comparison_18659_check.py > /tmp/pc-91711-comparison-18659-output.txt
cmp submission/comparison_18659_output.txt /tmp/pc-91711-comparison-18659-output.txt
```

The exact entropy calculations use the positive atanh-series remainder bounds in the pre-existing `certificate.py`. The sampled basis calculations check the formula's implementation and are not used to prove (9). Floating-point output depends on the Python, NumPy and BLAS versions.
