# Sharp order from a rank-two commutator, including noncommuting pencils

**Theorem.** For an irreducible tuple under the promises of PC-91649 it is sufficient to check through order $2d-1$ whenever two members $A,B$ of its real span (allowing the identity) have $\operatorname{rank}[A,B]=2$. This bound is sharp in this class for all $d,n\ge3$. The two members need not be original inputs. Their span need not be simple on the full space. A second sufficient condition for the same bound is that **each** pair of original inputs have commutator rank at most two, with no irreducibility assumption on the tuple.

We give the proof using only elementary finite-dimensional arguments and the terminal-link lemma proved in [the general solution, §4](solution.md). The adjoint of a word reverses its order. All word spans below are real linear spans, and degree counts letters from the full family and allows constant shifts at zero cost.

## 1. Isolating a real core

Decompose the Hermitian pair into common irreducible orthogonal blocks. On any nonscalar irreducible block the commutator is nonzero, skew-Hermitian and traceless, so has rank at least two. There is exactly one such block $C$ of dimension $c\ge2$. All other blocks are scalar. Let $J=[A,B]$.

Choose $T=A+tB$ with the maximum number of distinct eigenvalues on $C$. On $C$ this $T$ has simple spectrum. To prove it, suppose the eigenspace $E$ for one eigenvalue has dimension at least two. In a neighborhood of $t$ each eigenvalue cluster stays separated from every other cluster. Maximality implies that the eigenvalue within each cluster remains a single value of constant multiplicity. Thus $P_E B P_E$ is a scalar on $E$. For detail, the spectral projection is differentiable by the resolvent integral on a small circle, and the eigenvalue is the trace on this projection divided by the constant multiplicity. Differentiate $T P_E=\lambda P_E$ and multiply on the left by $P_E$.

Write $J=i\alpha(uu^*-vv^*)$ for orthonormal eigenvectors $u,v$ and $\alpha>0$. Since $P_E J P_E=0$, the projections of $u,v$ into $E$ give the same rank-at-most-one outer product. A nonzero $w\in E$ orthogonal to both thus exists. Now $Jw=0$ implies $Bw\in E$, so $Bw$ is a scalar multiple of $w$ by the compression identity. This contradicts irreducibility on $C$.

Diagonalize $T$ there. The diagonal of $J$ vanishes, giving $|u_i|=|v_i|$ at every coordinate. Rephase each coordinate to make $v_i=\overline{u_i}$. Then $J$ is real skew-symmetric and $B_{ij}=J_{ij}/(\lambda_i-\lambda_j)$ is real for $i\ne j$. The diagonal is real by Hermiticity. These arguments also cover a pair of arbitrary linear combinations despite the promise being only on original pairs.

For each coordinate $e_i$ of $C$ choose the Lagrange polynomial $p_i$ of degree at most $c-1$ on this block alone. Then
$$
p_i(T)J=e_i e_i^T J
$$
on the full space with the right hand side extended by zero. All other blocks disappear because of $J$. No row $e_i^T J$ vanishes, since a zero row would give a reducing coordinate. The real span of this row times words of length at most $c-1$ in $T,B$ is all real rows of $C$, by strict dimension growth up to invariance and irreducibility on $C$. Hence **every real matrix unit on $C$**, extended by zero, is a real linear combination of words of length at most
$$
(c-1)+2+(c-1)=2c.
$$

## 2. Propagating the core

The whole core is contained in one irreducible block $D$ of the original tuple. Indeed the projection onto any such block commutes with the pair, hence preserves the range of $J$ and its pair-cyclic span $C$. Its restriction to $C$ is zero or the identity by irreducibility. Write $r=\dim D-c$.

Start with the $c$ coordinate vectors in $C$ and extend them to a basis of $D$ with vectors $W_i e_{a_i}$ selected in order of first appearance by word length. Until all of $D$ is spanned, dimension grows by at least one per step. All lengths on the core are zero. For two distinct vectors their inner product costs at most $2c+\ell_i+\ell_j$, and the entry of a further generator costs one more, by inserting the corresponding matrix unit into a trace. Diagonals are already real.

If $D$ is proper, these costs are at most $2\dim D$ when $r\ge1$. For $r=0$ the pair alone gives all units for the trace test at cost $2c+1\le2d-1$. In either case a real Gram–Schmidt procedure gives a real basis on $D$.

Suppose $D$ is the whole space. If $r=0$, interpolation for the simple $T$ and the row span from $e_i^T$ directly give matrix units at cost $2c-2$, which suffices. For $r\ge2$ the two largest lengths have sum at most $2r-1$. Thus the Gram matrix is real. An entry of a generator can exceed the bound only if the positive lengths are exactly $1,2,\ldots,r$, and only on the edge between the last two vectors. After real Gram–Schmidt, the last vector can couple only to the penultimate one and itself, by the filtration. Section 4 of [the general proof](solution.md) then removes this last complex link using traces of degree at most $2d-1$. That argument only needs irreducibility and a real span of dimension at least four including $I$. At smaller dimension two original inputs and $I$ span the tuple, so the pairwise promise suffices directly.

## 3. The one-dimensional complement

For $r=1$ the core is real for the full tuple by the $2c$ matrix-unit bound. We need reality of the core compression of every two-letter product $HK$. In the basis already chosen, at most one eigenvalue of $T$ on $C$ coincides with the scalar on the complement. For every other $i$ the full-space projector costs at most $c$ and its row generates all rows of $C$ at additional cost $c-1$. This gives all matrix units involving such an $i$ at cost $2c-1$, using adjoints for the opposite orientation. Therefore the only potentially nonreal entry in the compression of $HK$ is the diagonal at the exceptional index $j$.

When $c\ge3$, the real matrix $J^2$ vanishes on the complement and $(J^2)_{jj}=-\|Je_j\|^2<0$. The trace $\operatorname{Tr}(J^2HK)$ of degree at most six is real, eliminating this last imaginary part. If $c=2$, the full dimension is three, already proved in [the general solution](solution.md). Finally, write $z_H$ for the last column of $H$ above its diagonal. All products $z_H z_K^*$ are real by subtracting the real product of compressions. A single phase now makes every $z_H$ real, using any one nonzero entry as a reference.

## 4. Consequences and scope

This proves the irreducible claim. For the second claim, whenever a noncommuting pair remains, its commutator has rank two. The construction just proved supplies a real irreducible tuple block $D$. Subtract its real word traces, then repeat with the restricted inputs on the complement. The commutator ranks cannot increase. The simple-spectrum promise restricts as well. To see that the pairwise promise persists on these subspaces, note that a restricted pair is either commuting or has rank-two commutator and is jointly real by §1. If eventually all inputs commute, simultaneous diagonalization finishes the proof. Dimensions one and two in this induction require no separate trace theorem: for a noncommuting pair filling the space the $r=0$ argument applies.

The lower witness of Shen, Fei and Ma, [Appendix C.1](https://arxiv.org/abs/2612.46435), as recalled in [the general proof](solution.md), lies in both classes. Its simple diagonal and full-support rank-one matrix already act irreducibly, and every pairwise commutator has rank at most two, including additional diagonal shifts. These conditions therefore have the exact worst-case order $2d-1$.

The matrix-unit and propagation proof also works if a jointly real pair has exactly one nonscalar irreducible block and a pencil simple on that block, with arbitrary commutator rank there. General tuples need not admit such pairs. The argument does not settle that case.
