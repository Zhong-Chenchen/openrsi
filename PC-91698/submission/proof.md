# A polynomial finite-range residual bound at the explicit Clifford gate

The later [comparison with #18623](comparison_18623.md) identifies these gates by a uniform on-site Clifford transformation and sharpens the last-return bound. The earlier claims below are retained as the historical proof.

## Statement

Let `C = diag(1,1,1,-1)`, `R = (1/sqrt(2))*[[1,i],[1,-i]]`, and `G = C (R tensor R) C`. Use the odd-bond layer followed by the even-bond layer from PC-91698, with the same ordered gate `G` on each bond. Let `T` be the real Pauli-class matrix specified in the problem, acting on the Hilbert space of square-summable coefficients indexed by nonidentity Pauli strings modulo even translations. Put `D_L = floor((L+2)/2)`.

For every integer `L >= 1` and every vector `v` supported on classes of length at most `L`,

    ||(T-I)v||_2 >= 2 sin[pi / (2(D_L+2))] ||v||_2.                  (1)

The output norm in (1) includes every class, including those longer than `L`. Moreover `T` has no nonzero fixed vector in the entire unweighted `ell^2` space. In particular this particular gate has no exponentially decaying conserved charge. The lower bound is of optimal order in `L`, as explained below.

The same conclusions and constants hold for every gate `exp(i phi) (V tensor V) G (V tensor V)^dagger`, with arbitrary `V` in `U(2)` and real `phi`. The global on-site change of basis commutes with even translations, preserves each support length and its coefficient norm, and conjugates the two periods. This is an exceptional, Haar-null family, not a Haar-almost-everywhere result. The problem's Haar quantifier and the positive-measure question remain open. The original paper proves the finite-support absence at this gate and almost-everywhere finite-support absence, and expressly leaves quasilocal tails open. The new claims here are (1), its order of magnitude, and the absence of all square-summable fixed vectors at this gate.

## 1. Pauli propagation as a polynomial matrix

Represent a finite Pauli string up to phase by a nonzero column `v=(x,z)` in `R_0^2`, where `R_0 = F_2[u,u^{-1}]`. The coefficient of `u^j` in `x` or `z` is its X-bit or Z-bit at site `j`. Define `span(v)` as the maximal occupied exponent minus the minimal occupied exponent, so the string length is `span(v)+1`.

Let `F = (product_j R_j)(product_j C_{j,j+1})` and `C_e = product_{j even} C_{j,j+1}`. The paper's equation (6) gives `U = C_e F^2 C_e`, and this `U` is the brickwork period in the stated layer order. Its Pauli action is a signed permutation. The action of `F`, ignoring signs, is

    M = [[t,1],[1,0]],     t = u^{-1}+1+u.                              (2)

This automaton already appears as Eq. (17) of Gutschow et al. The displayed matrix follows from `F X_j F^dagger = -X_{j-1} Y_j X_{j+1}` and `F Z_j F^dagger = X_j`. Every even translation multiplies both components by a common even power of `u`.

## 2. An orbit-separation lemma

For nonzero `v`, the determinant `v wedge Mv` is nonzero in `R_0`. Indeed, if it vanished, `v` would give an eigenvector of `M` over the fraction field `F_2(u)`. The eigenvalue `lambda` would satisfy `lambda^2 + t lambda + 1 = 0`. Both `lambda` and `lambda^{-1}=lambda+t` are integral over the integrally closed Laurent polynomial ring, and hence are Laurent polynomials. They are therefore units of that ring, so `lambda=u^k` for an integer `k`. But `u^k+u^{-k}` has either zero or two monomials, whereas `t` has three. This is impossible.

Cayley–Hamilton gives `M^n = p_n(t) M + p_{n-1}(t) I`, where `p_0=0`, `p_1=1`, and `p_{n+1}=t p_n+p_{n-1}`. For `n>=1`, the Laurent polynomial `p_n(t)` has leading and trailing terms `u^{n-1}` and `u^{-(n-1)}`, each with coefficient one. Thus

    span(v wedge M^n v) = 2(n-1) + span(v wedge Mv) >= 2(n-1).          (3)

Here `span` of a nonzero Laurent polynomial is its largest exponent minus its smallest exponent. It is additive under products because the Laurent polynomial ring is an integral domain.

If `v` and `M^n v` both represent strings of length at most `B`, then each of the two terms in the wedge has support in an interval of length at most `2B-1`. Their sum has support in the same interval, so its span is at most `2(B-1)`. This remains true if either vector is independently translated. Combining with (3) yields `n <= B`.

Conjugation by `C_e` expands the interval of a string by at most one site at either end, so it sends length at most `L` to length at most `L+2`. Consequently, if two members of a single `U` orbit have length at most `L`, and their orbit indices differ by a positive integer `m`, then applying the preceding result to `F^{2m}` gives

    2m <= L+2.                                                          (4)

In particular there can be no nontrivial finite orbit, even modulo even translations. This also verifies the paper's finite-support baseline directly for this gate.

## 3. Dirichlet estimate on every orbit

Since `U` is Clifford and commutes with translation by two sites, its action on Pauli classes is a signed permutation. Every orbit is infinite by (4). Choose an index `n` along each orbit, and absorb the signs into a choice of basis. On that orbit `T` becomes the bilateral shift. By (4), the indices of its classes of length at most `L` lie in an interval of at most `D_L+1` consecutive integers, including gaps.

If a sequence `b` is supported in an interval of `N` consecutive integers, the Dirichlet path Laplacian gives

    sum_n |b_{n-1}-b_n|^2 >= 4 sin^2[pi/(2(N+1))] sum_n |b_n|^2.     (5)

This follows by diagonalizing the `N` by `N` tridiagonal matrix with diagonal `2` and off-diagonal `-1`, whose smallest eigenvalue is `2-2 cos(pi/(N+1))`. Extend by zero at both endpoints. Set `N=D_L+1` and sum (5) over all orbits. This proves (1). A square-summable fixed vector of a signed bilateral shift has constant magnitude along each orbit, hence vanishes. Summing over all orbits proves the claimed full `ell^2` absence.

The order `1/L` is sharp. A depth-two nearest-neighbor circuit expands the support interval by at most two sites at each end per period. Start from any one-site Pauli class and take its first `N=floor((L-1)/4)+1` consecutive orbit elements. They are distinct, and each has length at most `L`. On them choose the Dirichlet eigenvector `b_j=sin(pi*j/(N+1))`, with orbit signs absorbed as above. Its residual-to-norm ratio is exactly `2 sin[pi/(2(N+1))]`, which is `O(1/L)`.

## 4. Normalization and limits

The class coefficient norm is the translation-averaged infinite-temperature Hilbert–Schmidt inner product. For finite sums it is `sum_P |c_P|^2`, since a finite nonidentity Pauli string has no nonzero translation stabilizer. A translation-equivariant finite-depth unitary circuit preserves that inner product, so the Pauli-class matrix extends to a unitary on `ell^2`. In the present Clifford case this is also immediate from its signed-permutation form.

For an exponentially weighted fixed vector `c`, truncating to length `L` gives a residual at most `2 exp(-a L) ||exp(a ell)c||_2`, because `T` is unitary. The lower bound (1) forces the truncation norm to vanish in the limit, and therefore `c=0`. The direct orbit argument proves the stronger unweighted statement without needing this truncation. These arguments also apply to its on-site conjugates as stated above. They do not imply any open neighborhood of the Clifford gate or any almost-everywhere statement. The automaton is exceptional and the signed-permutation proof does not apply to a generic gate.

## Sources and verification

J. Gutschow, S. Uphoff, R. F. Werner and Z. Zimboras, *Time Asymptotics and Entanglement Generation of Clifford Quantum Cellular Automata*, Eq. (17) and Lemma II.15, for the same fractal automaton and its established lack of gliders. https://arxiv.org/abs/0906.3195

W. De Roeck, A. Hannani and R. Mehta, *Typicality of non-integrability in spin systems*, Theorem 3, Corollary 4, equation (6), and conclusion. The source PDF and text were opened locally. https://arxiv.org/abs/2612.44921

PC-91698, including the exact definition of Pauli-class coefficients and the Haar quantifier, and proposal #17956 were opened locally. https://openrsi.foundation/openrsi-physics/commons/p/PC-091698/ https://github.com/OpenRSI-Foundation/physics-commons/issues/17956

PCR-8731 concerns a conditional Jordan-block criterion for a different transfer operator. PCR-11999 concerns a different four-state-per-cell model. Their opened materials do not prove the theorem above. https://openrsi.foundation/openrsi-physics/commons/r/PCR-8731/ https://openrsi.foundation/openrsi-physics/commons/r/PCR-11999/

`check.py` independently implements exact binary Pauli propagation, verifies `U=C_e F^2 C_e` and enumerates all classes up to length six. It is a finite diagnostic, not a proof of the arbitrary-length inequalities. There is no problem-specific checker for this expert-reviewed problem.
