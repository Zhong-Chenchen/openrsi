# PC-91684 — audit of Virasoro-to-quantum-group fusing matrices

Date: 2027-01-02 China Standard Time (2027-01-01 UTC). Scope: local literature audit. References identify pages actually opened. This is not a proof of the cyclotomic-field conjecture.

## Normalization check

For four Ising spin fields, \(h=1/16\), with intermediate weights \(0,1/2\), the symmetric-core exponents are \(-1/12,5/12\) and \(N=12\). Govindarajan et al., [arXiv:2609.19904v2](https://arxiv.org/pdf/2609.19904v2), §5.1, printed pp. 19–20, Eqs. (5.1), (5.4)–(5.5), give the leading-normalized connection matrix
\[
F=\frac1{\sqrt2}\begin{pmatrix}1&1/2\\2&-1\end{pmatrix},\qquad D=\operatorname{diag}(1,1/2).
\]
Exact rational arithmetic gives \(DFD^{-1}=2^{-1/2}\begin{pmatrix}1&1\\1&-1\end{pmatrix}\). Its transpose times itself is the identity, and every squared entry is \(1/2\in\mathbb Q(\zeta_{24})\). This is a normalization check outside the six-channel question.

## What the original theorem says

J. Teschner, [hep-th/9512096v2](https://arxiv.org/pdf/hep-th/9512096v2), §6.2, Theorem 6.1 on p. 12, states existence of the associativity matrix for minimal-model chiral vertex operators. Proposition 6.2 on pp. 12–13 uses both null vectors and a system of equations. Section 7, Eq. (46) and the following paragraph on p. 15, assert that the pentagon recursively determines all matrices from two fundamental degenerate insertions. Section 8, Theorem 8.1, Eq. (47), p. 15, **does state** a general formula for admissible minimal-model labels, including degenerate internal modules. Its assertion is stronger than a formula for generic internal Liouville momenta.

In Teschner's notation \(J_i=(j_i',j_i)\), his formula is a product of restricted quantum 6j symbols times a vertex-normalization ratio. His double 6j includes the explicit sign
\[
(-1)^{2j_2'(j_{12}+j_{23}-j_2-j_4)+2j_2(j'_{12}+j'_{23}-j'_2-j'_4)}.
\]
The 6j factors use the primed and unprimed spins, respectively, and are printed with parameters \(q^{-1}\) and \(q\). Take the exact placements and square-root conventions from Eq. (47). The scalar prefactor is the ratio of the two products of three-point vertex normalizations for the two fusion trees and is generally not a sign. Teschner asserts existence of the vertex factors \(g\), while the proof sketch cites Cremmer–Gervais–Roussel for their determination at irrational central charge. That paper is cited in Teschner's references on p. 17 and was not independently opened here.

A change \(v_{ab}^{e}\mapsto u_{ab}^{e}v_{ab}^{e}\) of nonzero trivalent bases changes an associator entry by a ratio of four \(u\)'s, with direction depending on the definition of \(F\). For fixed external labels, the ratio separates into row and column factors. A bare 6j symbol is not automatically the unitary change of basis. Transport the positive Hermitian pairing and normalize each channel first. Two orthonormal choices of the same one-dimensional channel lines differ only by phases, hence give the same \(|F_{ef}|^2\). The nonzero complex vertex gauges cannot simply be dropped before normalization. The explicit cross sign requires either an allowed gauge calculation or a direct check of its effect on the invariant.

## Truncation and identification

Write \(M(p,p')\) with coprime \(p>p'\), \(1\le r<p'\), \(1\le s<p\), and \(j'=(r-1)/2\), \(j=(s-1)/2\). The labels obey \((r,s)\sim(p'-r,p-s)\). The fusion summands have step-two ranges with upper bounds \(\min(r_1+r_2-1,2p'-1-r_1-r_2)\) and \(\min(s_1+s_2-1,2p-1-s_1-s_2)\). These ranges and identification appear in [arXiv:2002.11125](https://arxiv.org/pdf/2002.11125), §8.1, Eqs. (8.1)–(8.2), printed p. 36. Teschner, Proposition 3.2, pp. 3–5, derives the two truncated spin inequalities using both singular vectors.

Apply admissibility to all four triples of each fusion tetrahedron before evaluating restricted symbols. A Kac orbit represents one irreducible object, so reflected labels do not give separate physical channels. The rectangular product of two unrestricted spin categories does not automatically implement the identification. A proof must specify coherent representatives and intertwiners relating reflected labels, including their phases. The quantum parameters must be matched to the source's convention, including whether \(q\) or \(q^{1/2}\) enters a quantum integer. Govindarajan et al., printed pp. 12–13, describe the two root parameters in their convention. Teschner uses the shorthand \(q,q^{-1}\) in Eq. (47). Matching these notations requires a convention check.

## Remaining verification obligations

Teschner's proof sketch on p. 15 uses hypergeometric connection matrices for \((1,2)\) and \((2,1)\), asserts the needed root-of-unity limit and nonvanishing for admissible triples, and invokes pentagon recursion. It does not display a complete case-by-case analysis of denominators, field-identification maps, and recursive boundary coefficients. On p. 11 the analytic continuation of formal series is also indicated as something that “should be easy to prove”, with a reference, rather than proved in detail. These are obligations when treating the paper as a self-contained rigorous proof. They do not by themselves constitute a counterexample to Theorem 8.1.

A generic-momentum derivation alone does not establish the result at fully degenerate internal weights. One needs a well-defined irreducible quotient, admissible channel basis, finite nonzero vertex rescalings, and a proof that taking the rational limit commutes with projection to physical blocks. Resonant exponents can require care even when weights are distinct. The problem's nonlogarithmic channel-line assumptions do not by themselves supply that limiting argument. Teschner's simultaneous-null-vector construction is the relevant proposed remedy, and its scope should be cited directly.

## Temperley–Lieb route and its missing bridge

An alternative proof strategy is to construct the two fundamental degenerate objects in the minimal-model tensor category, compute their BPZ associators and pivotal data, and prove that their planar endomorphisms satisfy appropriate root-of-unity Temperley–Lieb relations with Jones–Wenzl truncations. Then prove that the induced functor from the appropriately Galois-conjugated, semisimplified product category, with parity and identification data and any required associator twist, is full, faithful and essentially surjective. Finally match trivalent bases and Hermitian forms. This would transport recoupling matrices to the Virasoro ones and address the rational-point quotient.

Dittrich and Geiller, [arXiv:1604.05195v2](https://arxiv.org/pdf/1604.05195v2), §III.A, pp. 14–16, Eqs. (3.3), (3.5), (3.8)–(3.9), and Appendix A, pp. 57–58, Eqs. (A2)–(A8), explicitly give truncated SU(2) admissibility, Frobenius–Schur signs, and the relation between a normalized \(F\)-symbol and the quantum 6j. This verifies the recoupling side only. That source does not establish the required functor from the minimal-model Virasoro category or Teschner's mixed sign. Matching fusion rules or central charges alone would not prove the tensor equivalence. The Galois-conjugated factors need not individually carry the standard positive unitary structure.

The supplied snapshot provides a directly stated product theorem and recoupling formulas. This audit has not found and checked an independent, complete Temperley–Lieb equivalence theorem for all cases needed here. No inference about \(\mathbb Q(\zeta_{2N})\) follows without an additional arithmetic argument relating both root orders and normalization factors to the local exponent denominator \(N\).
