# A measurement criterion for arbitrary multiqubit cuts

## Result

All entropies are in bits. Let |psi> be pure on qubit registers A=A_1...A_m, B=B_1...B_n, let E=S(rho_A), e_ij=E_F(rho_{A_i B_j}), and let a=alpha_W=ln(2)/[-ln h_2((2-sqrt(2))/4)]. Put G(t)=floor(t)+(t-floor(t))^a.

For every i independently, choose a rank-one POVM on A_{-i}, and let p_x and rho^x_{A_i} denote the probabilities and conditional qubit states. Define u_i=sum_x p_x S(rho^x_{A_i}). Then

    sum_j e_ij^a <= u_i^a,     0 <= u_i <= 1.                 (1)

Consequently **the conjectured bound holds whenever sum_i u_i^a <= G(E)**. A simpler sufficient condition is sum_i u_i <= E. The POVMs need not be the same, local, or fixed independently of the state. The theorem requires no restriction on n or the Schmidt rank.

For any product basis, write p(x_1,...,x_m) for the outcome distribution of measuring A in that basis. Taking the corresponding product projective measurements on each A_{-i},

    u_i <= H(X_i | X_{-i}).                                  (2)

Hence sum_i H(X_i|X_{-i}) <= S(rho_A) is an easily evaluated sufficient condition. For every m>=2, n>=m, any full-support non-product classical distribution on m bits gives a strict instance, and therefore an open neighborhood of full-Schmidt-rank pure states satisfies the conjecture, including states with nonclassical A-side correlations and genuinely active B qubits. The statement also applies when n<m, although the full-rank open-set construction then does not apply.

## Proof

We use the single-focal-qubit monogamy result at a in Dong et al., Theorem 1, which states for any pure multiqubit state |phi> and any focal qubit q that

    (sum_{r != q} E_F(rho_{qr})^a)^(1/a) <= S(rho_q).          (3)

A rank-one POVM element on A_{-i} has the form |v_x><v_x|, with unnormalized vectors satisfying sum_x |v_x><v_x|=I. The corresponding unnormalized partial inner product gives a pure conditional state on A_i B. Outcomes of zero probability are omitted. Applying (3) to each conditional pure state and retaining only the B qubits gives

    (sum_j (e_ij^x)^a)^(1/a) <= S(rho^x_{A_i}).              (4)

The original A_i B_j marginal is sum_x p_x rho^x_{A_i B_j}. EOF is convex, so e_ij <= sum_x p_x e_ij^x. As a>1, Minkowski's inequality gives

    (sum_j e_ij^a)^(1/a)
       <= sum_x p_x (sum_j (e_ij^x)^a)^(1/a)
       <= sum_x p_x S(rho^x_{A_i}) = u_i.

This proves (1), including u_i<=1. The first criterion is immediate. For the second, if z_i in [0,1] and sum_i z_i=s, convexity of t^a implies sum_i z_i^a <= G(s). Indeed, shifting mass from the smaller of two fractional entries to the larger never decreases their power sum. Repeating leaves floor(s) ones, one fractional entry, and zeros. G is continuous and increasing, so sum_i u_i<=E gives sum_ij e_ij^a<=G(sum_i u_i)<=G(E).

For (2), measurement of A_i in the chosen basis cannot decrease its entropy: S(rho^x_{A_i}) <= H(X_i|X_{-i}=x). Averaging proves (2).

For a product-diagonal rho_A, S(rho_A)=H(X_1,...,X_m). The chain rule yields

    sum_i H(X_i|X_{-i}) <= sum_i H(X_i|X_1,...,X_{i-1}) = H(X_1,...,X_m). (5)

When the full-support distribution is not a product, the inequality in (5) is strict. To see this, equality forces every X_i to be conditionally independent of its future given its past. At i=1 this makes X_1 independent of all later variables; repeat inductively. Finite-dimensional entropy and the conditional-state expression (including zero-probability outcomes by continuity) are continuous. Thus strictness persists in an open neighborhood. For n>=m a full-rank A state has a purification in B, and the inverse image of that neighborhood on the pure-state sphere is open. Non-product-diagonal perturbations with two independent Pauli correlations give nonzero discord, as the example below shows. The strict condition is sufficient, not asserted necessary.

## Adaptive information corollary

The earlier recursive approach is also useful as a way of constructing the POVMs. At a node write A=qR, choose a rank-one measurement on each of q and R, and define J(q->R)=S(R)-sum_x p_x S(R_x), J(R->q)=S(q)-sum_y p_y S(q_y). If every node of a finite adaptive q-measurement tree satisfies I(q:R)<=J(q->R)+J(R->q), then sum_i R_i<=S(A), where R_i=(sum_j e_ij^a)^(1/a). Indeed, the measured R ensemble gives R_q<=S(q)-J(R->q). Measuring q and applying convexity and Minkowski to the other rows, induction bounds their sum by S(R)-J(q->R). The claimed inequality follows by adding. Each row's sequence of prior q measurements followed by the R measurement at its node is a rank-one POVM on all other A qubits, after refining any final unmeasured registers. Thus this corollary is contained in the main criterion.

## Exact nonclassical example on a 2-by-3 cut

Let rho_A=(I tensor I + 0.10 X tensor X + 0.05 Y tensor Y + 0.70 Z tensor Z)/4. Its Bell probabilities are (7/16,33/80,9/80,3/80), all positive. Both one-qubit marginals are I/2. With Z measurements on the two A qubits,

    I(A_1:A_2)=2-H(7/16,33/80,9/80,3/80)
               =0.418998455700726,
    J(A_1->A_2)=J(A_2->A_1)=I_classical=1-h_2(3/20)
               =0.390159695283600.

The strict information gap is H(Bell probabilities)-2 h_2(3/20)=0.361320934866..., which also establishes sum_i u_i < E. `certificate.py` proves with rational arithmetic that this gap lies in (0.36,0.37), using positive atanh-series bounds for logarithms. A 2-by-3 purification is explicitly reconstructed in `example_open_bell_diagonal.py`: a fixed seed-184 QR unitary on B1B2 is followed by a rotation by pi/5 mixing B2 and B3. Its cross-pair EOFs are approximately

    [0.0019214454, 0.3248843597, 0.1775023508]
    [0.5189493604, 0,            0           ].

B3 has a positive cross-pair EOF and is therefore active. Schmidt rank is four, outside the rank-two case. Its sorted Bell spectrum fails p_max p_min=p_middle1 p_middle2, a necessary condition for a product of two nontrivial binary spectra, so it is outside the independent paired-product family of S4 under local unitaries. The Pauli correlation matrix has rank three. A state classical on either qubit has correlation-matrix rank at most one when that qubit's marginal is maximally mixed, so this state is nonclassical on both sides. The rank-three condition and strict certificate persist on an open neighborhood. The example is outside the four-qubit setting because B3 has nonzero pair entanglement with A.

## Overlap with submission #18659

The later Denis Titov submission #18659 §6 states the same row-wise conditional-entropy inequality, the A-side sum test, and the upper bound Y <= sum_i r_i^alpha_W. The direct power test stated here follows immediately from that upper bound. Both examples previously discussed above satisfy the #18659 sum test, so the separation from #18638 below does not distinguish them from #18659's marginal criterion. The #18659 issue also gives a separate high-entropy balanced-cut separation from #18638.

`comparison_18659.md` gives an exact optimization for all two-qubit Bell-diagonal marginals. If t=max|t_j| and u=h_2((1-t)/2), the optimized sum and power tests are 2u and 2u^alpha_W, and min B=2(1-t^2) over local product bases. It provides a rigorously certified full-dimensional open set where the power test holds, while the A-side sum test and B<=1 fail for every admissible measurement or product basis respectively. This only separates those named tests. The power conclusion follows from #18659's stated upper bound and may also be covered by its other results or by reversing sides.

## Separation from submission #18638

The later submission #18638 proves a sufficient weighted Gram-minor condition B <= min(1,2(1-Tr rho_A^2)) in a local product basis. The separate note `separation.md` proves an open set where that test fails in every such basis while our fixed nonprojective rank-one POVMs satisfy sum_i u_i < E. In the explicit example rho_A=(II+XX/20+YY/40+ZZ/5)/4, the least eigenvalue 29/160 gives B >= 32(29/160)^2=841/800>1 in every product basis. Exact rational entropy bounds establish a margin exceeding 0.024 bits for the POVMs. The example has a nonfactorizable Schmidt spectrum and nonclassical correlations on both A qubits. The comparison concerns the stated sufficient tests and leaves the unrestricted conjecture open.

## Independent checks and limitations

`independent_check.py` uses singular values of the spin-flip overlap matrix constructed from a spectral factor of rho, independently of the eigenvalues of rho times its spin flip used by `scan.py`. It checks all cross pairs in the examples and two four-qubit states. The balanced W4 state has E=1, concurrence 1/2 on all four edges and sum e_ij^a=0.9756821168. The weighted W3 state sqrt(1/2)|1000>+(|0010>+|0001>)/2 attains E=1 and sum e_ij^a=1, confirming the exponent threshold with a fourth product qubit. These floating-point checks corroborate the implementation; the rational certificate above certifies the information gap, and the theorem supplies the exact bound.

`numeric_scan.py` separately records a fixed-seed falsification search. It is not a proof and cannot exclude counterexamples. No argument here shows that the POVM criterion holds for all pure states, and PC-91711 remains open. The original source proves the exponent for a focal qubit, balanced four-qubit pure cuts and Schmidt rank at most two, with the general result at exponent 2. The measurement criterion and full-rank open families extend those stated cases, subject to independent literature review. The earlier snapshot had no direct accepted solution. The later submission #18659 overlaps as described above. This is not a comprehensive novelty guarantee.

## Sources actually opened

- Dong, Aziz, Song, Ye and Wang, *Revealing Entanglement Across Multiqubit Bipartitions with Two-Qubit Measurements*, Theorems 1–3 and Supplements S4–S5. https://arxiv.org/abs/2612.28570
- Wootters, *Entanglement of Formation of an Arbitrary State of Two Qubits*. https://arxiv.org/abs/quant-ph/9709029
