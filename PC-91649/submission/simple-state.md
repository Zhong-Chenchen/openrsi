# The sharp answer in every dimension when one input has simple spectrum

Consider the variant of PC-91649 in which one of the given density matrices itself has simple spectrum. For this class the sharp universal order is **$2d-1$ for all $d,n\ge3$**. This extra hypothesis holds for a generic single matrix. The problem as posed allows only a linear combination to be simple, in which case the pairwise promise need not apply to that combination.

The following proof is independent of the cyclic-vector upper bound in [the general argument](solution.md). For the matching lower bound, the Vandermonde triple of Shen, Fei and Ma [1, Appendix C.1] already has a simple first input and extends to every allowed $n$. The finite checks in this folder illustrate the argument. The proof does not extrapolate from them.

## Phase graph

Write $A$ for a simple input. Fix an orthonormal eigenbasis of $A$ with distinct real eigenvalues $\lambda_i$. Draw a directed edge $i\to j$ for every nonzero entry $H_{ij}$ of every input $H$, retaining its label and complex weight. Reverse edges have conjugate weights. Include parallel edges. The weight of a walk is the product of its edge weights.

All the inputs admit a common real basis if all closed walks have real weight. Indeed, in each connected component choose a spanning tree and rephase the basis along the tree to make its weights positive. Each remaining edge then closes a walk with real nonzero tree factors and must also be real. The converse follows because any real basis for the inputs permits real orthogonal diagonalization of the simple input, giving this eigenbasis up to phases and permutation.

Assume every word trace of length at most $2d-1$ is real, yet choose a shortest nonreal closed walk of length $k$. We have $k\ge2$. Select one of its nondiagonal edges and call its label $B$. By pairwise realifiability of $A,B$ we can and do rephase the eigenbasis to make $B$ real everywhere. Let $C$ be the connected component of that edge in the graph of $B$ alone, and write $c=|C|$. Removing the selected edge leaves a nonreal walk of length $k-1$ with both endpoints in $C$.

## A short real matrix-element test

For any $i,j\in C$ and product $W$ of inputs of length $\le d-c+1$, one has
$$
W_{ij}\in\mathbb R.
$$
Indeed the real vectors $Z e_i$ for words $Z$ on $A,B$ of length at most $c-1$ span the real coordinate space of $C$. The span over unrestricted lengths contains each coordinate reached along a $B$-edge, since the simple diagonal $A$ lets us isolate it by real interpolation. The dimension must grow at each length until the span stabilizes, starting at one. Express $e_j$ by this short real span. Each resulting scalar $e_i^*W Z e_i$ equals $\operatorname{Tr}(P_i W Z)$ where $P_i$ is the real interpolation polynomial in $A$ of degree $d-1$ for the $i$-th projector. Its cost is at most
$$
(d-1)+(d-c+1)+(c-1)=2d-1.
$$
This proves the test, including for real linear combinations of such products.

## Disjoint positions in nonreal excursions

Minimize the length $m$ of any nonreal walk with both endpoints in $C$. We have $1\le m\le k-1$. Every such shortest walk has all its internal vertices outside $C$, since an intermediate visit would split it into two shorter real-weight walks. The endpoints must be distinct, since $m<k$.

Fix the ordered endpoints $i,j$ of one such shortest walk. For $s=1,\ldots,m-1$ let $D_s$ be the set of vertices at position $s$ among *all* nonreal length-$m$ walks from $i$ to $j$. These sets are pairwise disjoint. In fact suppose that two walks meet the same vertex at positions $s<t$, and write their prefix and suffix products as $a,b$ and $u,v$ respectively. The spliced walk has product $av$ and length $s+m-t<m$, so $av$ is real and nonzero. Both $ab$ and $uv$ are nonreal. Thus $a\bar u$ and $b\bar v$ are nonreal, as follows by division by $av$. Closing each prefix or suffix by the reverse of the other yields two nonreal closed walks of lengths $s+t$ and $2m-s-t$. At least one length is at most $m<k$, a contradiction.

## Isolating a single walk

Choose a particular shortest nonreal walk $i=x_0,x_1,\ldots,x_m=j$ with labels $H_1,\ldots,H_m$. For each internal position take a real polynomial $f_s$ of degree at most $|D_s|-1$ equal to one at $\lambda_{x_s}$ and zero at the other eigenvalues indexed by $D_s$. Expand the $(i,j)$ entry of
$$
H_1 f_1(A) H_2 f_2(A) \cdots f_{m-1}(A) H_m.
$$
The labels are fixed. Every other nonreal walk is killed at a differing position and real walks contribute only real numbers. This entry therefore has nonzero imaginary part. On the other hand all terms in this expression have length at most
$$
m+\sum_s(|D_s|-1)=1+\sum_s|D_s|\le1+d-c.
$$
This contradicts the matrix-element test. Empty interpolation products cover $m=1$. This proves the upper bound.

The only use of the pairwise promise was to supply a real connected component for one edge of a shortest nonreal closed walk in the simple eigenbasis. The same proof works whenever such an edge belongs to a subfamily jointly realifiable with the chosen simple linear combination and containing it in its real span. For a general simple pencil, failure of that hypothesis is the part not covered by this argument.

[1] J. Shen, S.-M. Fei and S. Ma, [Detecting set imaginarity via Bargmann invariants](https://arxiv.org/abs/2612.46435), Appendix C.1. The new upper bound above uses only elementary spectral interpolation, the pairwise promise and the walk argument.
