# A basis-uniform separation from the weighted Gram-minor test

This note compares the measurement criterion in `solution.md` with the theorem in Qingyun Qian's PC-91711 submission #18638, saved on 2027-01-01 at `research/submission-refresh/round1702/refresh-20270101T190115Z/pinned/18638-solution.md`. That theorem uses a product basis on A and a quantity B defined below. It certifies the conjecture when B <= min(1, 2(1-Tr rho_A^2)); its unique-cube-direction case implies that condition. The theorem also gives an upper bound F(B)^alpha_W when B <= 1. We give an open set on a 2-by-3 cut where the measurement criterion holds strictly and B > 1 for every product basis. This compares the stated sufficient tests, not their logical necessity or all conceivable arguments for the conjecture. The later #18659 §6 already contains the conditional-entropy inequality and covers this example through its A-side sum test. Its issue independently establishes another separation from #18638 on a balanced high-entropy interval. See `comparison_18659.md`.

## Example

Let A consist of two qubits and B of three, and let

    rho_A = (II + XX/20 + YY/40 + ZZ/5)/4.

In Bell order (Phi+, Phi-, Psi+, Psi-), its eigenvalues are

    p = (49, 47, 35, 29)/160.

Each is positive. Take any purification on the five qubits, with an explicit one defined in `separation_check.py`. Every such pure state has Schmidt rank four across A:B.

For each i, measure the other A qubit in the Z basis. Its two conditional A_i states have eigenvalues 3/5 and 2/5. Thus each mean conditional entropy is h_2(2/5), whereas E=S(rho_A)=H(p). Exact rational interval arithmetic proves

    0.026 < H(p) - 2 h_2(2/5) < 0.027.              (6)

The measurement criterion sum_i u_i <= E therefore holds strictly. The rational certificate uses ln(x)=2 sum_{k>=0} z^(2k+1)/(2k+1), z=(x-1)/(x+1), and bounds the positive tail by 2 z^(2N+1)/[(2N+1)(1-z^2)]. It also encloses ln(2) before converting to bits. Its implementation and exact assertions are in `certificate.py` and `separation_check.py`. A separate standard-library program, `separation_independent.py`, independently bounds the gap using the Taylor series for ln(1+t) about the maximally mixed state and a geometric remainder bound.

The example also admits nonprojective rank-one POVMs with noncommuting effects. For each i, on the other A qubit take the four effects

    (1-epsilon)|0><0|, (1-epsilon)|1><1|,
    epsilon|+><+|, epsilon|-><-|,       epsilon=1/1000.

This randomly chooses Z or X. Each mean entropy is at most h_2(2/5)+epsilon, since any qubit entropy is at most one. Equation (6) gives E-sum_i u_i > 0.024. Hence this explicit nonprojective POVM certificate also has strict margin.

## No local product basis meets B <= 1

For any orthonormal product basis {|x> : x in {0,1}^2}, put w_x=<x|rho_A|x> and D_xy=w_x w_y-|<x|rho_A|y>|^2. Submission #18638 defines

    B = 4 sum_{i=1}^2 (sum_{edges {x,y} in direction i} sqrt(D_xy))^2.

Let lambda be the least eigenvalue of rho_A. Every two-dimensional principal compression is at least lambda I. Its determinant D_xy is therefore at least lambda^2. Full rank makes all four basis words occupied, so there are exactly two edges in each direction. Consequently, uniformly over every local product basis,

    B >= 4 * 2 * (2 lambda)^2 = 32 lambda^2
      = 32 (29/160)^2 = 841/800 > 1.                (7)

This is independent of the choice of product basis. It excludes the stated B <= 1 test, the conjecture criterion B <= min(1,2(1-Tr rho_A^2)), and the unique-direction support condition. Equation (7) is a lower bound and need not be the exact minimum.

## Entanglement structure and openness

The state is entangled across A:B because rho_A has rank four. It cannot be a tensor product of two pure factors each containing one A qubit, regardless of how the B qubits are assigned, since such a factorization would make rho_A a product state. Here its single-qubit marginals are I/2 and its ZZ correlation is 1/5, so it is not a product. More generally, even an arbitrary joint unitary on A cannot turn its Schmidt spectrum into the product of two binary spectra. For four positive numbers in descending order, a binary-product spectrum must have p_max p_min=p_middle1 p_middle2. Here 49*29=1421 differs from 47*35=1645. The A correlation matrix diag(1/20,1/40,1/5) has rank three, so rho_A is nonclassical on either A qubit. A classical-on-one-qubit state has a correlation matrix of rank at most one when the marginal of that qubit is maximally mixed, as it is here.

The concrete seed-184 purification in the separate checker applies a B1B2 unitary and a pi/5 rotation of B2B3. The independent spin-flip SVD computation finds positive cross-pair concurrences A1:B2, A1:B3 and A2:B1. These values illustrate active B qubits and are numerical. The nonfactorization and the criterion separation are exact.

The sets lambda_min > 1/sqrt(32), H(p)-2h_2(2/5)>0, nonzero Pauli correlation determinant, and nonfactorizable sorted spectrum are open at this example, by continuity. More generally, fix the four POVM effects above and evaluate their conditional entropies on a perturbed state. Their sum remains strictly below S(rho_A). Thus an open neighborhood of the explicit five-qubit pure state satisfies our sufficient condition, has full Schmidt rank, has nonclassical A correlations, and violates B <= 1 in every product basis. Positive cross-pair concurrences also persist in a sufficiently small neighborhood. No claim is made that #18638 rules out proving these states by another method.

## Reproduction

From the PC-91711 directory, using Python 3.10.15 and NumPy 2.0.1:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B submission/separation_check.py > /tmp/pc-91711-separation-output.txt
cmp submission/separation_output.txt /tmp/pc-91711-separation-output.txt
python3 -B submission/separation_independent.py > /tmp/pc-91711-independent-output.txt
cmp submission/separation_independent_output.txt /tmp/pc-91711-independent-output.txt
PYTHON=python3 ./check.sh > /tmp/pc-91711-check-output.txt 2>&1
cmp check_output.txt /tmp/pc-91711-check-output.txt
```

The 256 sampled product bases in the program check the implementation only. The uniform assertion is the exact determinant argument in (7). Floating output may differ across NumPy and BLAS versions. Earlier scripts and outputs have not been modified.
