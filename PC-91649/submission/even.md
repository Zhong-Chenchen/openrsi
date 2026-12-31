# Exact answer in every even dimension by a three-projection lift

Chen Zhong, Wuhan University · Physics Commons PC-91649

**Theorem.** For all $n\ge3$ and even $d\ge6$,
$$
L(d,n)=3d-6.
$$
For odd $d\ge7$ this construction gives $L(d,n)\ge 3d-9$ by adjoining a scalar block. Combine with the $2d-1$ lower bound in [the general proof](solution.md). The upper bound $3d-6$ used here is proved there independently. The lower examples below use three projections, made into density matrices by positive scalar normalization. The proof is exact.

The starting point is the sharp *unrestricted pair* construction of Shen, Fei and Ma, [arXiv:2612.46435, Appendix A, Lemma 5](https://arxiv.org/abs/2612.46435). Their pair has no common real basis, so it cannot be used directly in this problem. We encode its trace words by alternating products of three projections. The dimension count, doubling of the first nonreal order and simple-spectrum check are essential.

## 1. A pair in dimension $k=d/2$

Let $A=\operatorname{diag}(1,\ldots,k)$. Take $B=UU^*$ of rank two, as follows. For $k=3$ use the three rows $(1,0),(1,1),(1,-i)$ of $U$. Thus $B_{12}B_{23}B_{31}=1+i$. Direct expansion gives $\operatorname{Im}\operatorname{Tr}(A^2 B A B^2)=-2$. Every shorter binary word has a letter occurring at most twice, so reversal is a cyclic shift and its trace is real.

For $k\ge4$, here is the construction of [Lemma 5](https://arxiv.org/abs/2612.46435). Solve the Vandermonde equations for real three-vectors $\xi_j$,
$$
\sum_{j=1}^k j^p \xi_j =
\begin{cases}
0 & 0\le p<k-3,\\
e_{p-k+4} & k-3\le p\le k-1 ,
\end{cases}
$$
with $e_1,e_2,e_3$ the standard basis. Put $s_0=\sum_j\|\xi_j\|$, and let the $j$th row of $U$ be any row whose adjoint times itself is
$$
E_j=(\|\xi_j\|I_2+\xi_j\cdot\sigma)/s_0
$$
with the usual Pauli matrices. This matrix is positive semidefinite of rank at most one. Their sum is $I_2$, hence $U^*U=I_2$. The moments $M_p=U^*A^pU$ are scalar for $p<k-3$, and
$$
\operatorname{Im}\operatorname{Tr}(M_{k-3}M_{k-2}M_{k-1})=2/s_0^3 .
$$
Indeed the three Pauli components are $e_1/s_0,e_2/s_0,e_3/s_0$. By cyclicity, a trace containing $q$ letters $B$ reduces to the trace of a product of $q$ such moments with total word length $q+\sum p_i$. Two Hermitian $2\times2$ matrices always share a real basis by diagonalizing one and rephasing the other. A nonreal trace therefore requires at least three distinct nonscalar moments, costing at least $3+(k-3)+(k-2)+(k-1)=3k-3$. The preceding display attains it.

## 2. Three effects of total rank $2k$

Set
$$
F_1=\frac{A-I}{2(k-1)},\quad D_0=I-F_1,\quad
t=\lambda_{\max}(U^*D_0^{-1}U)^{-1},\quad
F_2=tB,\quad F_3=I-F_1-F_2 .
$$
Here $F_1$ is simple, has rank $k-1$, and $D_0\ge I/2$. The two nonzero eigenvalues of $D_0^{-1/2} B D_0^{-1/2}$ are the eigenvalues of $U^*D_0^{-1}U$. They are distinct. For $k=3$ its off-diagonal entry is a positive real number plus a nonzero imaginary number. For $k\ge4$ let $f(x)$ have degree at most $k-1$ and agree with $[1-(x-1)/(2(k-1))]^{-1}$ at $1,\ldots,k$. Its leading coefficient is nonzero. Otherwise $[1-(x-1)/(2(k-1))] f(x)-1$ has degree at most $k-1$ with $k$ roots, yet takes value $-1$ at $2k-1$. By the moment equations the third Pauli coefficient of $U^* f(A) U$ is this nonzero leading coefficient divided by $s_0$. Thus the maximum eigenvalue is simple in every case.

By congruence $F_3$ is positive semidefinite of rank exactly $k-1$. The ranks of $F_1,F_2,F_3$ therefore sum to $2k$. The pair $F_1,F_2$ has exactly the same first nonreal length $3k-3$ as $A,B$, by real affine expansion in both directions. For the explicit witness above the imaginary part is multiplied by the positive product of the leading scale factors, since every lower-degree term has real trace.

## 3. Lifting and counting

Factor $F_i=V_i^*V_i$ with $r_i=\operatorname{rank} F_i$ rows of full row rank. Stack the three $V_i$ vertically to form $V$. Then $V^*V=I_k$. On $\mathbb C^{2k}$ let $P_i$ project onto the $i$th coordinate group and put $Q=VV^*$. Use $P_1,P_2,Q$ as our original generators. Every pair of orthogonal projections can be made real simultaneously. For instance, diagonalize the compression of the second to the range of the first. For each eigenvector $u$ with eigenvalue $0<\lambda<1$ the normalized component of the second projection of $u$ outside the first range gives its partner. These partners are orthonormal, and on the two-dimensional planes the off-diagonal entry is $\sqrt{\lambda(1-\lambda)}$. The remaining parts are commuting projections.

A trace word reduces cyclically by $P_i^2=P_i$, $Q^2=Q$, $P_1P_2=P_2P_1=0$. Unless zero or a single projection's trace, the reduced word alternates, and
$$
\operatorname{Tr}(Q P_{i_1}\cdots Q P_{i_m})
=\operatorname{Tr}(F_{i_1}\cdots F_{i_m}),\qquad i_j\in\{1,2\}.
$$
Thus every word of length less than $2(3k-3)$ has real trace. Replacing each letter $F_i$ of the witness by $Q P_i$ attains the first nonreal trace at precisely $6k-6$.

## 4. Verifying the simple-spectrum promise

Let $D=a_1P_1+a_2P_2+a_3P_3$ with distinct real $a_i$, for example $1,2,0$. We show $D+sQ$ is simple outside finitely many real $s$. At an eigenvalue $z$ away from the $a_i$, for $s\ne0$ the eigenvectors correspond bijectively under $x\mapsto V^*x$ to the kernel of $I-sG(z)$, where
$$
G(z)=\sum_{j=1}^3\frac{F_j}{z-a_j}
=\frac{I}{z-a_3}
+\frac{a_1-a_3}{(z-a_1)(z-a_3)}F_1
+\frac{a_2-a_3}{(z-a_2)(z-a_3)}F_2 .
$$
The inverse map is $y\mapsto s(z-D)^{-1}Vy$. All the matrices whose multiplicities are at issue are Hermitian, so multiplicities are eigenspace dimensions and the bijection detects them directly. Since $F_1$ is simple, the discriminant of $F_1+t'F_2$ is a polynomial nonzero at $t'=0$. The ratio of the last two coefficients in $G$ is nonconstant fractional linear, so only finitely many real $z$ off the poles have repeated eigenvalues of $G(z)$. For each, only finitely many $s$ can give an eigenvalue $1/s$. This excludes off-pole multiplicities generically.

At $z=a_i$, the compression of $Q$ to group $i$ is $V_iV_i^*>0$. In the determinant of $D+sQ-a_i I$ the coefficient of $s^{r_i}$ is $\det(V_iV_i^*)\prod_{j\ne i}(a_j-a_i)^{r_j}\ne0$, by expanding in the rows of group $i$. Thus each pole is avoided for all but finitely many $s$. Since $P_3=I-P_1-P_2$, subtracting the constant part gives a simple real combination of the three generators.

Normalize each projection by its trace. Extra distinct states can be chosen by adding different positive scalar shifts to the first projection and normalizing. All pairwise real bases still exist and neither the first nonreal order nor the simple-spectrum property changes. For odd dimension $2k+1$, first append a zero block of size one to each of the three projections. Choose $a_3=0$ in the previous argument. Zero was excluded from the even spectrum, so the augmented pencil remains simple. This proves the claimed lower bounds for every allowed number of states.
