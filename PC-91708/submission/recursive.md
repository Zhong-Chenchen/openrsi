# Stick percolation below 47/50 by a prefix test on compressed excursions

We strengthen the bound 19/20 in Feng-Yuan Kuang's [submission #18613](https://github.com/OpenRSI-Foundation/physics-commons/issues/18613). The recursive compression, two separator exclusions and use of a spatial and winding cover are due to [that submission, Sections 1–4](https://github.com/fykuang02/open-problem/blob/a2b57f158bf72d628f982c724bd1670ef3d10e1c/problems/PC-91708/README.md). We retain the true geometry of the first seven blocks of every excursion, including the positions of both parent edges, and certify a finite upper bound on **all** remaining suffixes. At the new parameters the suffix estimate applied from the start is insufficient. The prefix test makes the recursive inequality strict. The result is
\[
 \boxed{\varepsilon_c^{\rm stick}<47/50=0.94}.
\]

## 1. Compressed contours

Put $\delta=1-e$ and $r=1/2+\delta/4$. If the union of forward clusters of a finite square is finite, it is nearest-neighbor connected, contains the square and has no open outgoing arrow. Its outside dual circuit, with inside on the left, is simple and surrounds the square. This is the outer-boundary lemma of [Chen, Lemma 2](https://arxiv.org/abs/2609.10067), applied to the union. Primal sites are centers of dual unit cells. Group circuit edges by their inside cell. The local absence probabilities for one side, an adjacent pair, a triple, an opposite pair and all four sides are respectively
\[
 r,\quad\delta/2,\quad\delta/4,\quad1/2,\quad0.
\]
These follow from the single-arrow and two-opposite-arrow laws, and multiply across cells.

Two adjacent sides sharing an inside cell must follow consecutively, by simplicity. Such internal turns are left. Between cells the separator is straight ($0$) or right ($1$). For a cell with two opposite sides, draw a segment between their midpoints inside that cell. Different segments are disjoint. Thus the paired occurrences are nested or disjoint when the contour is cut at an ordinary cell with an internal left turn. Such a cell exists by net turn four. Choose its first edge as root.

Rotate a pair so that the first edge runs from $(-1,0)$ to $(0,0)$ and the second from $(0,1)$ to $(-1,1)$. The intervening excursion runs from $(0,0)$ to $(0,1)$, with straight or right separators at its ends. Its signed turn count, including these separators, is two. Indeed close it by the downward unit edge from $(0,1)$ to $(0,0)$. This edge is unused, since the cell has only the two opposite boundary sides. It is an interior chord, and the resulting simple subcircuit is positively oriented: along the original arc its bounded side is on the left. Closing adds one left quarter turn relative to each of the two separators. The total is four.

Replace each excursion by the north edge connecting its endpoints, from the inside out. Its parent now contributes a three-edge block with two left turns. This operation **deletes vertices** of the genuine circuit and inserts no vertices. The endpoints of the replacement edge are genuine vertices. The replacement preserves displacement, the two outer directions and the net turn of the pair with its excursion. At every level a word now consists of blocks of $1+j$ edges, $j=0,1,2$, with straight or right separators. Blocks within that word have distinct inside cells, since each original cell is represented by one block at its own level. Every compressed open excursion is simple and avoids the two other ends of the parent edges. Recording which three-edge blocks are expanded and their child words recovers the original contour.

Two necessary exclusions of #18613 will be used. A three-edge block between two straight separators forces its preceding and following edges to have the same inside cell. In a word with distinct cells this can occur only when the two neighbors are both the parent, or in a cyclic root with just two blocks. If both end separators of an excursion are straight, its first and last block have the same inside cell, so it must be a single three-edge block. Count this exceptional excursion separately. In the cyclic root at least two blocks are needed. With two blocks net turn four requires two three-edge blocks and two straight separators, giving a finite exceptional weight.

## 2. A finite majorant for arbitrary continuations

Bound the summed weights of all possible child excursions, excluding their parent, by $f$. For a block, summing ordinary and compressed choices gives the following upper bounds:
\[
 B_0=r,\qquad B_1=\delta/2,\qquad B_2=\delta/4+f/2.
\]
The $f/2$ term is the product of the opposite-pair probability and the child bound. Ignoring mutual incompatibility of child choices gives an upper bound since all weights are nonnegative.

Weight each signed quarter turn by $z$ raised to that signed increment. For the exact net turn two we will divide by $z^2$. On the cover
\[
 (x,y,u,a)\in(\mathbb Z/s)^2\times(\mathbb Z/t)\times\{0,1\},\qquad 4\mid t,
\]
the state is the tail of the next block, its signed initial direction in quarter turns from east, and its preceding separator. For a block $j$ followed by separator $b$, exclude $j=2,a=b=0$ and otherwise move by $\sum_{l=0}^j i^{u+l}$, using complex coordinates for the plane. Put $u'=u+j-b$, $a'=b$. The transfer entry is $B_j z^{j-b}$, added over choices. Call this row matrix $T$.

For first separator $g$ start at $(0,0,-g,g)$ with weight $z^{-g}$. A permissible endpoint of a nonexceptional excursion has $(x,y,u)=(0,1,2)$ and $g+a>0$. Let $e_g$ be the indicator of this set on the cover. The cover accepts spurious stops and possible repeated visits. This is an upper bound for suffixes starting in any state. We obtain positive $h$ and nonnegative $v_g$ satisfying
\[
 Th<h,\qquad e_g+Tv_g\le v_g .
\]
Thus $\rho(T)<1$ and $\sum_{k\ge0}T^k e_g\le v_g$. See Section 4 for the integer check.

## 3. Restricting the first seven blocks

Before projecting to this cover, keep exact position and signed angle for the first $d=7$ blocks. Mark the already occupied vertices $(-1,0),(0,0),(-1,1)$, and the parent cell with doubled center $(-1,1)$. Vertex and cell sets are separate. Start at the same state as above in ordinary coordinates.

1. For each new block with initial direction $D=i^u$ at $p$, its doubled center is $2p+(1+i)D$. Reject a repeated cell. Visit its successive edge endpoints one by one, rejecting a vertex already present. These rules follow from the deletion and distinctness properties above. All intermediate vertices count, including the two ends of every replacement edge.
2. The first visit to $(0,1)$ must end the excursion, since the genuine contour is simple. Accept a stop only at a block end with new signed angle **exactly** two and $g+b>0$. The straight-straight singleton is counted separately. Never pass through $(0,1)$ to continue. Each allowed step carries the same weight as in Section 2.
3. At depth $d$ without a stop, forget the visited sets and use the corresponding $v_g$ on the cover as a suffix bound. For $d=0$ this just gives the cover bound.

Let $A_g$ be the resulting tilted total including the suffix weights, before paying the initial separator. The unweighted excursion sum is at most
\[
  B_2+z^{-2}(A_0+z^{-1}A_1).
\]
Here $B_2$ is the exceptional singleton. Every genuine nonexceptional excursion survives the prefix tests by Section 1 and is counted using either its exact termination or its unique prefix followed by a covered suffix. Counting extra suffixes can only raise the bound. Because all tests on a compressed block use its genuine vertices and its own cell, any possible child realization is covered by the same test.

## 4. Reproducible strict inequality

The program excursions.py uses
\[
 \delta=3/50,\quad f=11/250,\quad z=11/5,\quad (s,t)=(32,24).
\]
There are 49,152 states, with denominator $D=275000$ and the six entry numerators in $(j,b)$ order
\[
 (141625,64375,18150,8250,49247,22385).
\]
The vector $h$ is 1000 for separator zero and 1179 for separator one. The minimum coordinate of $D(h-Th)$ is 3186210. With scale $S=10^9$, the program starts at $Se_g$, performs 700 floored integral iterations of $v\mapsto Se_g+Tv$, then adds a nonnegative integer multiple of $h$ to cover the largest deficit. What matters is the final direct verification $Dv\ge DSe_g+(DT)v$ in every coordinate. The two minimum slacks are 735320 and 362747. Divide by $S$ for the vectors used in Section 3. Each NumPy product and sum is bounded by a Python-integer precheck against $2^{63}$. The depth calculation uses Python integers, with each returned value scaled by $SD^{\text{remaining depth}}$. All coordinates in the short prefix are Gaussian integers of magnitude below 50, represented exactly by their real and imaginary integer components.

| Exact prefix depth | terminal prefixes | frontier prefixes | bound, rounded |
|---:|---:|---:|---:|
|0|0|2|0.0445242453|
|3|8|253|0.0442388354|
|7|669|129309|0.0434447772|

Only the last bound is below $f=0.044$. The exact final comparison uses
\[
 \frac{846615802667979955241734662447074297}
 {19487171000000000000000000000000000000}<\frac{11}{250}.
\]
At the parameters of #18613 the same program with depth zero gives $0.0390158479<1/25$, independently reproducing its strict test with a different rounding scheme.

## 5. From excursions to percolation

Give every distinct cell an extra factor $\lambda$. This multiplies each block weight by $\lambda$ when the weighted sum for any child is bounded by $f$. The two vector inequalities at $\lambda=1$ have strictly positive slack, and the finite prefix sum has a strict margin. All quantities in those inequalities with fixed certificate vectors are continuous in $\lambda$ and $\delta$. Thus they still hold for some $\lambda>1$ and on a neighborhood of $\delta=3/50$. Induction on allowed nesting depth, starting with no child pairs and then taking the increasing limit, gives the same bound $f$ for every weighted excursion sum. No assumption of a uniform bound on nesting depth is needed.

Cyclic roots of at least three blocks obey the first exclusion. Drop the closure constraint, sum over initial separator and direction choices and divide by $z^4$ for total turning. The resulting sum is bounded by a constant times the sum of maximum row sums of $(\lambda T)^k$, which is finite by contraction. Two-block roots contribute a finite additional amount. Hence up to translation the total probability weight of the circuits, multiplied by $\lambda^N$ for $N$ distinct cells, is finite. Each circuit has length at most $3N$, so at most $O(N^2)$ translations surround the origin. Surrounding a square of side $L$ requires $N\ge c L$ for some absolute $c>0$. The probability of finite reach from all sites of that square therefore decays exponentially in $L$. At least one vertex has positive probability of infinite reach, hence the origin does by translation invariance. The same proof works at a slightly larger $\delta$ by the strict margins. This gives the claimed strict upper bound, while the ordering against the corner model remains unresolved.
