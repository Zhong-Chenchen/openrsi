# Saving a further order in odd dimension

**Proposition.** For odd $d\ge7$ the order $3d-7$ suffices under the promises of PC-91649. Combined with [the even lift](even.md), this gives
$$
\max(2d-1,3d-9)\ \le L(d,n)\le 3d-7 .
$$

This argument uses the branching and terminal-link lemmas from [the general proof](solution.md). We give the exceptional two-dimensional terminal case in detail.

Titov's accepted [solution #16738](https://github.com/OpenRSI-Foundation/physics-commons/issues/16738), discovered at the final duplicate check, had already established the same general bound and the necessary two-dimensional terminal pattern, including the quadratic constraint on the link kernel. The case analysis below was developed independently and addresses that remaining pattern in odd dimensions; it goes beyond the result stated in that submission.

## 1. Reduction to the terminal plane

Let $L=3d-7$, and assume reality of all traces through $L$. For a proper irreducible block of size $m\le d-2$ the cost $d+2m-3$ in §1 of the general proof suffices. For a block of size $d-1$, subtract the scalar block. The pairwise promise descends here: in any real basis for a pair, its common eigenspace for the two scalar values has a real orthonormal basis, and a unitary acting only there can move the scalar line to a real line without changing the pair. The simple-spectrum promise descends by restriction as well. The already proved general bound in dimension $d-1$ now suffices.

In the irreducible case let $S$ be the real span of the generators and the identity, of dimension at least four as before. Choose the simple $T$ and cyclic vector $v$ with two independent new directions at level one, as in §2. The two largest lengths need sum at most $2d-7$ to run the full matrix-element argument. The largest length can be at most $d-2$. If it is $d-2$, the profile is $0,1,1,2,\ldots,d-2$. Ignore the final vector when computing Gram products. The largest lengths of the other vectors have sum $2d-7$. They give a real core of dimension $d-1$. An arbitrary orthogonal unit complement can couple only to the penultimate coordinate, so the terminal-link lemma (§4, cost at most $2d-1$) applies.

The only remaining profile has lengths
$$
0,1,1,2,\ldots,d-4,d-3,d-3 .
$$
All Gram products are real, and all entries except those within the final plane $Q$ have the required cost. Let $P=Q^\perp$, and let $p$ be the real unit coordinate at the unique level $d-4$. In the resulting orthonormal basis each $H\in S$ has the form
$$
H=\begin{pmatrix} A_H & p z_H^t \\ z_H p^t & K_H\end{pmatrix},\qquad
A_H=A_H^t\text{ real},\quad z_H\in\mathbb R^2,\qquad
\operatorname{Im}K_H=h_H J,\quad
J=\begin{pmatrix}0&1\\-1&0\end{pmatrix}.
$$
Here imaginary part is entrywise. The map $z$ has rank two by growth at the last level. Assume $h$ is nonzero, since otherwise the problem is finished.

## 2. Excluding short operators supported on the core

No nonzero real operator $D$ supported on $P$ can be of any of the following forms:

* a real word combination of degree at most two, symmetric or skew-symmetric;
* a symmetric combination of degree at most three whose square has degree at most five.

In fact the real compressed generators $A_H$ act cyclically on $p$ by irreducibility of the full tuple. Choose the smallest $j$ with $D A_{H_1}\cdots A_{H_j}p\ne0$ on the core. Thus $j\le d-3$. Put $Z=H_1\cdots H_j$. By minimality $DZ$ remains real and supported on the core: any first step to the plane is killed by $D$ times fewer than $j$ compressed factors applied to $p$.

Now $R=Z^*D^*DZ$ is real, supported on $P$, and $p^tRp>0$. If $j\le d-4$ its cost is at most $2(d-4)+5=2d-3$. If $j=d-3$, the kernel of $D$ on $P$ has dimension at least $d-3$, so $D$ has rank one. A nonzero skew-symmetric matrix cannot have rank one. In the symmetric case use $D^2=\operatorname{Tr}(D)D$ to get cost at most $2(d-3)+3=2d-3$. Choose $X,Y,H$ with independent $z_X,z_Y$ and $h_H\ne0$. Then
$$
\operatorname{Im}\operatorname{Tr}(R X H Y)
=(p^t R p) h_H z_X^t J z_Y\ne0
$$
at cost at most $2d\le 3d-7$, a contradiction.

Consequently every nonscalar $C\in\ker z$ has a nonscalar compression $K_C$, since otherwise subtracting a constant would give such a $D$. Applying the quadratic characteristic polynomial of $K_C$ to $C$ gives a real matrix supported on $P$, so it must vanish. After an affine change $C$ is a projection, with rank one on the plane. Such a nonscalar element exists since $\dim S\ge4$.

Write $S_0=\ker h$ for the real matrices in $S$. For every word $W$ on $S_0$ of length at most $L-1$, its $Q,Q$ block is symmetric. Indeed for $h_H\ne0$ the imaginary part of $\operatorname{Tr}(H W)$ tests precisely the antisymmetric part of this real two-by-two block.

## 3. Nonzero $h$ on $\ker z$

Here choose the projection $C\in\ker z$ with $h_C\ne0$. Then $S=S_0+\mathbb R C$ and $z(S_0)=\mathbb R^2$. Let $R_0=P\ominus\mathbb R p$ denote the real coordinate complement in the core (and its complexification as needed). For $X\in S_0$ put $b_X=\operatorname{proj}_{R_0}A_Xp$.

For any $X,Y\in S_0$ let $D=[X,Y]$. The $Q,Q$ block of $D$ vanishes by symmetry and skew-symmetry. The $Q,Q$ block of $D Z$ for every $Z\in S_0$ is $(D_{Q,p})z_Z^t$. This must be symmetric for two independent choices of $z_Z$, forcing $D_{Q,p}=0$. Next the corresponding block of $D Z W$ is $D_{Q,R_0} b_Z z_W^t$. The same argument gives $D_{Q,R_0}b_Z=0$ for every $Z$. But
$$
D_{Q,R_0}=z_X b_Y^t-z_Y b_X^t .
$$
Choosing independent $z_X,z_Y$ and taking $Z=X,Y$ proves $b_X=b_Y=0$. Including a generator with zero link by adding it to one of these choices shows $b_Z=0$ for every $Z\in S_0$. Thus $S_0$ preserves $\Omega=\mathbb R p\oplus Q$, and every $D$ above is supported on $P$. Section 2 forces $D=0$.

Simultaneously diagonalize $S_0$ by real orthogonal changes within $\Omega$ and its complement. Its three joint points on $\Omega$ are affinely independent because the links span two dimensions and $I$ is present. Any different joint point outside $\Omega$ could be separated from those three by a polynomial of degree at most two vanishing on the triple. Indeed a line through two of the three misses the other point for some choice of the pair, then use a hyperplane through this line missing the point and a second hyperplane for the third vertex. Evaluation gives a forbidden real symmetric operator supported on $P$. Thus there are exactly three joint points, and $S_0$ is the span of their orthogonal projections $E_1,E_2,E_3$.

Replace $C$ by its complement if needed so $r=\operatorname{rank} C\le(d-1)/2$. Write $C=VV^*$ for an isometry $V$, and $F_i=V^*E_i V$. The pair $F_1,F_2$ admits a simple real pencil. To see this, fix distinct $a_i$ and a coefficient $s_0$ such that $D+s_0 C$ is simple for $D=\sum a_i E_i$. Such a choice follows by perturbation from the simple-spectrum promise. For all but finitely many $s$ the same pencil is simple by its discriminant. If no combination of $F_1,F_2$ were simple, $G(x)=\sum_i F_i/(x-a_i)$ would have a repeated eigenvalue for every $x>\max_i a_i$, since $F_3=I-F_1-F_2$. These eigenvalues are positive and tend to zero at infinity. Their reciprocals would give infinitely many $s$ for which $D+sC$ has a multiple eigenvalue $x$, by the eigenspace bijection in [the lift](even.md). This is impossible.

Every compressed word of length $m$ has its trace represented by an alternating word of length $2m$. For $r\ge3$, the unrestricted simple-spectrum result of [Shen, Fei and Ma, Appendix A](https://arxiv.org/abs/2612.46435) gives a common real basis for $F_1,F_2$, since $2(3r-3)\le3d-9$. Equivalently one can use the ordinary cyclic-vector cost $(r-1)+(2r-3)+1$ for each irreducible block. For $r\le2$ a Hermitian pair is always jointly real. Since $F_3=I-F_1-F_2$, every cyclic trace in the projections $C,E_1,E_2,E_3$ is now real by collapsing adjacent orthogonal projections and compressing. The general bound applies to the original tuple, whose traces of every degree are consequently real.

## 4. Vanishing $h$ on $\ker z$

Here $h$ factors through $z$. Choose real orthonormal coordinates $q_1,q_2$ on $Q$ so $z(S_0)$ is the $q_2$ line. Let $C$ be a nonscalar projection in $\ker z$. For any $H\in S_0$ with $z_H\ne0$, symmetry of the plane blocks of $CH$ and $CH^2$ gives
$$
[K_C,K_H]=0,\qquad [K_C,z_H z_H^t]=0.
$$
Thus $K_C$ is diagonal in these coordinates. Taking its complement if needed gives $Cq_1=q_1,\ Cq_2=0$. All $K_H$ for $H\in S_0$ commute with $K_C$ and are diagonal. Restriction to $Q$ is injective on $\ker z$ by §2. Consequently $\ker z$ has dimension two and is spanned by $I,C$. Fix $H\in S_0$ with $z_H=q_2$ and $X$ with $z_X=q_1$. Then $S$ is spanned by $I,C,H,X$, and $h_X\ne0$.

The vector $q_1$ is a common eigenvector of $S_0$. On its orthogonal complement the only imaginary entries of $X^2$ come from the outer product of the link $p+\kappa q_2$ to $q_1$, with $\operatorname{Im}\kappa\ne0$. They are a nonzero multiple of $p q_2^t-q_2 p^t$. Since $[C,H]$ is real skew and annihilates $q_1$, the imaginary part of $\operatorname{Tr}(X^2[C,H])$ forces
$$
0=p^t[C,H]q_2=p^t C p .
$$
Hence $Cp=0$. Now $[C,H]$ is supported on the core and vanishes by §2. The real symmetric operator $C(H-\langle q_1,Hq_1\rangle I)$ is likewise supported on $P$ and must vanish. Subtract a scalar from $H$ so that $CH=HC=0$.

Two more operators of the second form in §2 are available. First, $C(X-\langle q_1,Xq_1\rangle I)C$ is real and kills $q_1,q_2$, so it vanishes. Put $U=I-C$. The operator $UXU$ is real and maps $q_2$ to a scalar multiple of $q_2$, since $z_X=q_1$ and $Uq_1=0$. Subtracting that scalar times $U$ gives a real symmetric operator supported on $P$, so this also vanishes. In both cases the square costs at most five letters by idempotence. Thus subtracting a combination of $C,U$ from $X$ leaves a purely off-diagonal Hermitian matrix $Z$ between the two spaces of $C,U$.

Some two original inputs have independent coefficients of $H,Z$ modulo $\operatorname{span}\{I,C\}$, since they span $S$ together with $I$. Their common real basis makes $H+aC$ and $Z+bC$ real for suitable real $a,b$ after affine recombination. In that basis
$$
(Z+bC)^2-b(Z+bC)=Z^2
$$
is also real. Both $Z^2$ and $H+aC$ preserve the two spaces. On the $C$ space the latter is scalar, so this block contributes real traces. Subtraction leaves all traces on the $U$ space of the pair $H|_U,Z^2|_U$ real. Finally every word on $C,U,H,Z$ can be expanded into block paths. Only an even number of switches $Z$ can contribute to a trace. Between successive visits to the $U$ space, the $C$ space has only scalar operators, so every excursion reduces to $Z^2|_U$. Words staying wholly in a single block have real trace as well. Thus all original word traces are real, and the general bound again supplies a common real basis. This completes the proposition.
