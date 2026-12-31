# A shorter trace bound for pairwise-realifiable tuples

Chen Zhong, Wuhan University · Physics Commons PC-91649

## Combined results and proof map

The original question remains open in odd dimensions $d\ge7$. The combined
results stated in this research package, for every $n\ge3$, are

$$
\begin{aligned}
L(d,n)&=2d-1 &&(d=3,4,5),\\
L(d,n)&=3d-6 &&(d\ge6\text{ even}),\\
\max(2d-1,3d-9)&\le L(d,n)\le3d-7 &&(d\ge7\text{ odd}).
\end{aligned}
$$

In particular, $13\le L(7,n)\le14$; for odd $d\ge9$ the gap has width at
most two. The even-dimensional matching lower construction and its
simple-spectrum verification are in [even.md](even.md). The independent
odd-dimensional improvement is in [odd.md](odd.md). Both use the general
upper bound proved below. Sharp $2d-1$ results under additional hypotheses
are in [simple-state.md](simple-state.md), [commuting.md](commuting.md), and
[rank-two.md](rank-two.md); the latter includes some noncommuting pencils.
Independent audits, exact counterexamples and numerical limitations are
linked from the repository README.

For irreducible tuples in odd dimensions at least nine, [a further
reduction](top-order.md) gives an adaptive test after the order $3d-8$
conditions pass. At most $2n-1$ scalar linear combinations at the last
order suffice when the input matrices are given explicitly.

## General upper bound proved in this file

For every $d,n\ge3$, with the two promises on the [problem page](https://openrsi.foundation/openrsi-physics/commons/p/PC-091649/),

$$
2d-1\ \le\ L(d,n)\ \le\ \max(2d-1,3d-6).
$$

In particular the exact answers in dimensions 3, 4 and 5 are 5, 7 and 9 for **every** $n\ge3$. The lower bound is due to Shen, Fei and Ma [1, Theorem 3(ii)]. Titov's accepted submission [3] already establishes this general upper bound and these three exact values, with a branching and terminal-link argument. The proof below was developed independently before the submission was discovered in the final duplicate check; it is included as a self-contained alternative and is not claimed as a new record over [3]. The even-dimensional equality and odd-dimensional upper bound linked above go beyond the results stated in [3].

## 1. Setup and proper blocks

Let $S$ be the real linear span of the Hermitian inputs and $I$. The trace hypothesis for words of length at most $L$ holds with arbitrary factors in $S$, by expansion. An irreducible family has no common nonzero proper invariant subspace over $\mathbb C$. Invariance implies reduction here by Hermiticity.

For a unit eigenvector $v$ of simple-spectrum $T\in S$, its projector is the real Lagrange polynomial in $T$ of degree at most $d-1$. Let $V_j$ be the complex span of $Wv$ over products of at most $j$ letters of $S$, including the empty word. Until the generated invariant subspace is reached, each step increases dimension by at least one. Choose an ordered basis of such vectors in order of first appearance and write their lengths as $\ell_i$. This is the cyclic-vector argument of [1, Appendix A, Lemmas 1–2]. We give its cost because the saving below depends on the individual lengths.

For two distinct indices the degree costs of the inner product and of the matrix element with an extra generator $H$ are bounded by
$$
(d-1)+\ell_i+\ell_j,\qquad (d-1)+\ell_i+\ell_j+1.
$$
Indeed these quantities are traces with $vv^*$ times $W_i^*W_j$ or $W_i^* H W_j$. All diagonal entries are real. A real Gram matrix allows Gram–Schmidt with real coefficients, respecting the filtration.

If the tuple is reducible, decompose orthogonally into irreducible blocks. Each block of dimension $m$ contains an eigenvector of a fixed simple $T$. Words on this vector span its block. For $m\ge2$ the two largest lengths have sum at most $2m-3$. The displayed costs therefore suffice with $L=d+2m-3$. When $m\le d-2$ this is at most $3d-7$. If there is a block of size $d-1$, the remaining scalar block has real traces of all words, so subtracting its traces leaves the hypothesis on the large block alone. Interpolation there costs only $d-2$, giving $(d-2)+2(d-1)-2=3d-6$. One-dimensional blocks are automatic. The union of real bases works.

We may henceforth assume irreducibility. If $\dim_{\mathbb R} S\le3$, at most two of the original matrices together with $I$ span $S$, and the pairwise promise already gives a common real basis. Suppose $\dim_{\mathbb R} S\ge4$.

## 2. A simple eigenvector with two independent directions

We claim that some simple-spectrum $T\in S$ has an eigenvector $v$ with $\dim_{\mathbb C}V_1\ge3$. Suppose this fails for every simple-spectrum element of $S$. Diagonalize one such element $A$. The union of the off-diagonal support graphs of $S$ in this basis is connected by irreducibility. Choose $B\in S$ nonzero on every edge, possible by avoiding finitely many proper real linear subspaces.

At each basis vector $e_i$, the projections of $He_i$ to $e_i^\perp$ for $H\in S$ must be proportional to the corresponding nonzero projection of $Be_i$. The proportionality coefficient is real. Indeed $\langle Be_i,He_i\rangle$ is real by the trace test at cost $d+1$, and the diagonal components are real. Hermiticity makes the coefficients at either end of an edge equal. Connectedness makes them a single real number. Thus $S\subseteq\mathbb R B+\{\text{diagonal matrices in the }A\text{ basis}\}$. Choose a diagonal $D\in S$ independent of $I,A$, possible by the dimension assumption.

Use $T=A+tB$ for nonzero sufficiently small real $t$, retaining simple spectrum. In its eigenbasis the off-diagonal support of **the same** $B$ remains connected by continuity of the finitely many spectral projections and nonvanishing on the original spanning tree. By the same proportionality argument, for some real $c$ the matrix $D-cB$ commutes with $T$. It follows that
$$
0=[A+tB,D-cB]=[B,tD+cA].
$$
The diagonal $tD+cA$ must then be constant on every edge of the connected original graph of $B$. This contradicts the choice of $D$ and proves the claim.

## 3. The possible last entry

Start at the branching $v$ from Section 2. There are at least two vectors of length 1. If $d=3$, both other lengths equal 1 and all costs are at most 5. For $d\ge4$, the largest two lengths are bounded by $d-2,d-3$ respectively. This suffices at cost $3d-5$, which is 7 for $d=4$.

For $d\ge5$ set $L=3d-6$. The Gram matrix is real even at the two largest lengths. If the last length is at most $d-3$, all matrix-entry costs are at most $L$. Otherwise the sorted lengths are exactly
$$
0,1,1,2,3,\ldots,d-2.
$$
Only the two positions linking the last and penultimate vectors can exceed the available degree. Gram–Schmidt preserves reality of the earlier entries, as it replaces each vector by a real linear combination of itself and preceding ones. Also $S V_j\subseteq V_{j+1}$, so the last vector is uncoupled to all but the penultimate vector and itself. In the resulting orthonormal basis every $H\in S$ takes the form
$$
H=\begin{pmatrix}A_H & z_H p\\ \overline{z_H} p^T & h_H\end{pmatrix},
\qquad A_H=A_H^T\in M_{d-1}(\mathbb R),\quad h_H\in\mathbb R,
$$
where $p$ is the real unit coordinate vector for the penultimate basis vector in the first $d-1$ coordinates.

## 4. Eliminating the last complex link

If all $z_H$ lie on one real line through zero, a phase of the last basis vector finishes the proof. Otherwise choose $X,Y\in S$ with $\operatorname{Im}(z_X\overline{z_Y})\ne0$. The map $H\mapsto (z_H,h_H)\in\mathbb C\oplus\mathbb R$ has real rank at most three. As $\dim_{\mathbb R} S\ge4$, choose $0\ne C\in S$ with $z_C=h_C=0$. Its only nonzero block is a real symmetric matrix $D=A_C$.

The real span of products of $A_H$ applied to $p$ fills $\mathbb R^{d-1}$. Otherwise its complexification together with the final basis vector would be a proper common invariant subspace. Choose minimum $k$ and letters $H_1,\ldots,H_k$ such that
$$
D A_{H_1}\cdots A_{H_k}p\ne0.
$$
The span grows strictly until full, hence $k\le d-2$. If $k=d-2$, $D$ kills a subspace of dimension at least $d-2$ in dimension $d-1$, so $D$ has rank one.

Put $Z=H_1\cdots H_k$ (empty product allowed). Then $CZ$ has only a real upper-left block, namely $D A_{H_1}\cdots A_{H_k}$. To see this, expand the product as block paths from left to right. The first transition to the last coordinate would be preceded by $D$ times fewer than $k$ compressed factors applied to $p$, which is zero by minimality. Consequently $R=Z^*C^2 Z$ is supported on the real core, symmetric there, and $p^T R_{\rm core}p>0$. If $k=d-2$, use $C^2=\operatorname{Tr}(C) C$ to express $R$ with one fewer letter.

The trace of $R[X,Y]$ is purely imaginary. Its exact value follows from multiplying core blocks and using the vanishing of the trace pairing of a real symmetric and a real skew-symmetric matrix:
$$
\operatorname{Tr}(R[X,Y])
=2i\,\operatorname{Im}(z_X\overline{z_Y})\,p^T R_{\rm core} p \ne 0.
$$
Its cost is at most $2k+4\le2d-2$ when $k\le d-3$ and $2k+3=2d-1$ otherwise. Both costs are affordable for $d\ge5$. This contradicts trace reality and completes the upper bound.

## 5. Lower endpoint and remaining gap

As in [1, Appendix C.1], set $A=\mathrm{diag}(1,\ldots,d)$, $P=aa^*$ with $a$ the all-ones vector, and $Q=bb^*$. Solve the real Vandermonde system with complex right-hand side $a^* A^j b=0$ for $0\le j\le d-3$, $1$ at $d-2$ and $i$ at $d-1$. Each pair can be made real, by diagonal rephasing for pairs involving $A$, and by orthogonality for $a,b$. Compressing a word at successive rank-one factors gives real diagonal moments and equally many cross moments in each direction. A nonreal product needs at least two crossing exponents, at least $d-2$ each and at least one at least $d-1$. Its length is at least $2d-1$. At this length $\operatorname{Tr}(A^{d-2} P A^{d-1}Q)=i$.

Adding positive multiples of the identity and normalizing traces preserves all the promises and the first nonreal degree by expansion in both directions. Extra distinct states can be taken as different scalar shifts of $A$ normalized to trace one. Thus the lower bound holds for every $n\ge3$. This general argument alone leaves a gap of $d-5$ orders for $d\ge6$; [even.md](even.md) closes the even cases, while [odd.md](odd.md) gives the stronger odd-dimensional bounds stated above.

## Sources

[1] Shen, Fei and Ma, [Detecting set imaginarity via Bargmann invariants](https://arxiv.org/abs/2612.46435), Theorem 3, Appendix A and Appendix C.1. We used the simple-projector argument and adapted their lower example. The argument above for the improved degree is independent of their unrestricted upper bound.

[2] [Sufficiency and Limits of Bargmann-Invariant Tests for Set Imaginarity](https://arxiv.org/abs/2612.22054), for the role of the simple-spectrum hypothesis. The hypotheses here are exactly the pairwise and simple-spectrum promises.

[3] D. Titov, [Physics Commons solution #16738](https://github.com/OpenRSI-Foundation/physics-commons/issues/16738), accepted with status AI-checked, and its [pinned proof](https://github.com/DTitovAI/physics-commons-research/blob/ae0ca3732953359bdd70c96fe2994a183dda17e2/pc-91649/proof.md). The issue was submitted before our general proof was completed; its acceptance was not yet reflected in the public bulk catalogue during the final refresh.
