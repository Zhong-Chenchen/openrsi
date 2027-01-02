# Two bases and two rays force the standard completion in dimension eleven

Throughout, indices are in $\mathbb F_{11}$, $\zeta=\exp(2\pi i/11)$, $E$ is the coordinate basis and $B_a$ has columns $v_{a,b}(j)=11^{-1/2}\zeta^{aj^2+bj}$. These twelve bases form the standard family. A ray is a one-dimensional subspace. All hypotheses about matching use a **single** common unitary, with arbitrary relabeling of the bases, columns and column phases.

**Theorem 1.** A unit vector unbiased to any three distinct standard bases lies on one of the 99 rays of the other nine. Every orthonormal basis unbiased to those three is one of the remaining nine.

**Theorem 2.** Let two members of a complete MUB family in dimension 11 be two standard bases. If the family also contains two distinct rays of any one other standard basis, the family is standard. The two rays need not be supplied with the label of their actual basis.

This is an exact finite computation over small prime fields followed by characteristic-zero arguments. It does not assume the unknown vectors are algebraic. It is a sufficient condition on the intersection with a standard family. There is no proof here that an arbitrary complete family has such an intersection.

## 1. Standard family and coordinate changes

For $a\ne0$, the squared modulus of $\sum_j\zeta^{aj^2+bj}$ is 11. In the double sum take $u=j-k,v=j+k$: summing over $v$ kills every $u\ne0$. A nonconstant linear phase sums to zero. This proves orthonormality and all unbiasedness assertions for the standard family. The count-vector version is reproduced in verify.py.

Multiplication by the chirp $\zeta^{tj^2}$ fixes $E$ and sends $B_a$ to $B_{a+t}$. The normalized discrete Fourier transform swaps $E,B_0$ and sends $B_a$ to $B_{-1/(4a)}$ for $a\ne0$, by completing the square. Permuting coordinates by $j\mapsto cj+b$, $c\ne0$, preserves $E$ and replaces slope $a$ by $ac^2$ when the new vector at $j$ is the old vector at $cj+b$. Thus we may send any selected one of three bases to $E$ and arrange the others as $B_0,B_a$, $a\ne0$. Interchanging their roles replaces $a$ by $-a$. Since $-1$ is a nonsquare, in Theorem 1 scaling suffices to obtain $a=1$. For Theorem 2 we instead use the affine permutation to prescribe two coordinate positions and allow arbitrary nonzero $a$.

## 2. Bilinear equations

Consider independent variables $x_j,y_j$. At a physical vector they are the amplitude and its complex conjugate. Define
\[
 G_{d,f}=\sum_j\zeta^{fj}x_{j+d}y_j,\qquad \tau=G_{0,0}.
\]
Unbiasedness to $E$ is equivalent to $G_{0,f}=0$ for $f\ne0$. Unbiasedness to $B_a$ is equivalent to $G_{d,-2ad}=0$ for $d\ne0$. Indeed the squared Fourier magnitudes of $x_j\zeta^{-aj^2}$ are constant precisely when each nonzero cyclic autocorrelation vanishes. That autocorrelation is $\zeta^{-ad^2}G_{d,-2ad}$. Normalization gives $\tau=1$. When $y=\bar x$,
\[
 G_{-d,-f}=\zeta^{-fd}\overline{G_{d,f}}.
\]
The 12 lines of nonzero coefficients used by the standard bases are disjoint and cover all 120 nonzero pairs. On $v_{a,b}$ the only nonzero coefficients aside from $\tau$ are on $(d,-2ad)$, with value $\zeta^{ad^2+bd}$.

## 3. A small quotient on six sets of characters

For $E,B_0,B_1$ take the 30 vanishing polynomials just specified. In bidegree $(3,3)$ consider the subspace $I$ spanned by these polynomials times all monomials of bidegree $(2,2)$. All its elements vanish on every solution. Assign a monomial weight $k$ equal to the sum of $x$ indices minus the sum of $y$ indices. Let $T$ increment every index by one. Weight is preserved by $T$ at equal bidegrees. Set
\[
 P_l=11^{-1}\sum_{t=0}^{10}\zeta^{-lt}T^t,\qquad P_l T^j=\zeta^{lj}P_l .
\]
$G_{d,f}$ has weight $d$ and $T$ eigenvalue $\zeta^{-f}$. The generators are homogeneous in these two labels, so $I$ is stable under their projections. Every monomial orbit here has length 11 because a nonempty multiset of size two or three cannot be invariant under an eleven-cycle. The projections of one representative per orbit of weight $k$ form a basis of the $(k,l)$ block. There are 676 such representatives at bidegree $(3,3)$, and 36 at $(2,2)$. Indeed the counts are $\binom{13}{3}^2/121$ and $\binom{12}{2}^2/121$ respectively: translating just the $x$ indices distributes monomials uniformly over the weights.

To generate the relations of block $(k,l)$, use $P_l(m G_{d,f})$ for each generator and every small orbit representative of weight $k-d$. Translating the multiplier by $t$ only multiplies the projected row by $\zeta^{(l+f)t}$. If $mx_{j+d}y_j=T^s M$ for large representative $M$, its contribution in column $M$ is $\zeta^{fj+ls}$. This constructs a $1080\times676$ matrix from integers and powers of $\zeta$.

**Computational lemma 1.** For every $k=1,\ldots,10$ and $l=2ak$ with
\[
 a\in\{3,4,5,7,8,9\},
\]
the matrix has rank at least 675 over $\mathbb C$.

Reproduce using blocks.cpp as described in the README. At both $(q,\zeta\bmod q)=(23,2),(89,2)$ all 60 ranks equal 675. Each is independently reproduced modulo 23 in cubic-review/independent.cpp. The reduction is a ring homomorphism from $\mathbb Z[\zeta]$ because 2 has exact order 11 in each field. A nonzero minor there is nonzero in characteristic zero. In particular, this certifies a lower bound on complex rank, without assuming equality under reduction. The matrix entries use the displayed basis formula, so no division by 11 is needed. The full 121-block sum of the computed codimensions is 225. A trial seeking an upper bound of 99 on that sum failed. Only the 60 selected blocks enter the proof.

## 4. Converting a one-dimensional quotient into a classification

Fix such a block, $u=(k,-l)$. The class of $G_u\tau^2$ in the block modulo $I$ is nonzero since it evaluates nontrivially at $v_{a,0}$. Consequently the quotient has dimension exactly one, and evaluation there is injective on it. For any nonzero pair $e$ off the line of $u$, the polynomial $G_uG_eG_{-e}$ belongs to the same block and evaluates to zero at that ray. It is therefore in $I$. This gives, at every physical solution,
\[
 G_u\,|G_e|^2=0 .
\]
If one of the 60 coefficients $G_u$ is nonzero, all off-line coefficients vanish. For an explicit reconstruction apply Fourier inversion at $d=1$: $x_{j+1}\bar x_j$ is a constant times $\zeta^{2aj}$. All $|x_j|=1/\sqrt{11}$, so the ratios of successive coordinates have the form $c\zeta^{2aj}$ with $c^{11}=1$ by cyclicity. This is a column of $B_a$ up to phase.

If all 60 vanish, the vector is unbiased to $E$ and the eight bases of slopes $0,1,3,4,5,7,8,9$. Corollary 1 of Nietert, Szilágyi and Weiner, [arXiv:1907.02469](https://arxiv.org/abs/1907.02469), identifies **every** transversal rank-one projection of such a completable family with one of the missing projections when at most $\sqrt d$ bases are missing. Here $3\le\sqrt{11}$, and the known completion uses $B_2,B_6,B_{10}$. This step applies to a single ray. Finally, distinct standard bases have no orthogonal cross-pair, so any orthonormal basis assembled from the resulting 99 rays lies in one standard basis. This proves Theorem 1.

## 5. Rigidity from two missing coordinates

**Lemma.** A unit vector unbiased to $B_0,B_a$ for $a\ne0$ and having two zero coordinates in $E$ is a coordinate vector up to phase.

Use the affine permutation from Section 1 to make the two positions 0 and 1. This changes the nonzero slope to another nonzero slope. Delete the four variables $x_0,x_1,y_0,y_1$. Use the twenty generators $G_{d,0},G_{d,-2ad}$ for $d\ne0$ after deletion, without any equations for $E$.

**Computational lemma 2.** The projected equations span the entire weight-zero monomial space in bidegree $(4,3)$ over $\mathbb C$.

For $a=1$, form every sorted triple of indices $2,\ldots,10$ on the $x$ side and every sorted pair on the $y$ side, allowing repetition. For their product $m$ let $d=-\mathrm{wt}(m)$. Skip $d=0$. Use both rows $mG_{d,0}$ and $mG_{d,-2d}$, retaining exactly the terms $j,j+d\notin\{0,1\}$. Columns are all weight-zero monomials in bidegree $(4,3)$ using the nine indices. The resulting $13500\times7425$ matrix has rank **7425 modulo 89** at $\zeta=2$, as checked by holes.cpp. Thus a full minor survives over $\mathbb Q(\zeta)$. Sending $\zeta\mapsto\zeta^a$ in the matrix and this minor preserves its nonvanishing for every $a\ne0$. This use of conjugation acts only on the polynomial coefficients. The alternative modulus 23 gave rank 7424 and was inconclusive.

It follows that every weight-zero monomial of that bidegree vanishes at a solution. If three coordinates are nonzero, take any three of their indices as $S$. Then $4S$ intersects $3S$ (sumsets with repetition). The program checks all $\binom93=84$ possibilities directly by forming both sets. Any common residue produces a nonzero product of four amplitudes and three conjugates of weight zero, a contradiction. A support of size two is impossible already from $G_{d,0}=0$ for the difference $d$ of the two indices: the sum then has exactly one nonzero term in odd dimension. This proves the lemma.

In Theorem 2 send the third standard basis to $E$. The two given coordinate rays are orthogonal, so they must belong to the same actual basis. Each of its other nine rays is unbiased to the two matched bases and has those two zero coordinates. The lemma makes this entire basis $E$. Now Theorem 1 applies, proving Theorem 2.

## 6. Consequences and reproducibility

In particular, after aligning two standard bases, every nonstandard completion would have to use **at most one** ray from each other standard basis. This leaves a concrete test on proposed constructions. The [phase estimates](solution.md) further replace exact matching by a dephased transition bound and just two nearby designated rays. The computational part uses no unknown real input, random search or floating-point rank estimate. Both eliminators reduce modulo the prime after pivot normalization. An unreduced entry receives at most one addition of at most $(q-1)^2$ per pivot. Even $(7425+1)89^2$ fits in a signed 32-bit integer. The executables check the corresponding bounds, pivot inverses and index construction. All assertions must be enabled.
