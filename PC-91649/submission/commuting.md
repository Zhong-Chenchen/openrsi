# The sharp order when commuting inputs separate the joint eigenvectors

The order $2d-1$ is sharp for every $d,n\ge3$ if a mutually commuting subfamily of the inputs has a real linear combination with simple spectrum. The subfamily can be a singleton, but it can also contain several states, **none individually simple**. The Vandermonde lower example already has a simple first input. We prove sufficiency for the larger class.

## Interpolation cost

Jointly diagonalize the commuting inputs $A_1,\ldots,A_b$ and write their distinct spectral points as $p_j=((A_1)_{jj},\ldots,(A_b)_{jj})\in\mathbb R^b$. Choose a real linear function separating all points, yielding a simple diagonal $T$. For each further input $C$ in turn, consider just the subfamily $A_1,\ldots,A_b,C$. Use the phase graph and choice of a shortest nonreal closed walk from [the simple-input proof](simple-state.md) for this subfamily. If $b=1$ then $T,C$ are already pairwise realifiable, so assume $b\ge2$.

To isolate one point $p$ relative to $r$ other points, group the latter by their unoriented lines through $p$. If the largest group has size $a$, one needs at most $\max(a,\lceil r/2\rceil)$ affine linear factors. Pair points from distinct groups and use an affine equation for a hyperplane containing their line and missing $p$. Cover singletons by hyperplanes through them missing $p$. When $a>r/2$, pair each minority point with a different majority point. Otherwise, order the groups consecutively and pair the first $\lfloor r/2\rfloor$ points with the last $\lfloor r/2\rfloor$ in order. Paired points are separated by at least the largest group size. Normalize all factors at $p$. Evaluation on the commuting inputs costs one letter per factor, allowing identity shifts.

## Eliminating a short cycle

Suppose a shortest nonreal closed walk has length $k$ and a specified edge $j\to i$ with weight $h\ne0$ and label $H$. There are no repeated vertices apart from the endpoints, since a repetition splits the walk into two shorter closed walks. The complementary walk from $i$ to $j$ has length $k-1$. Consider **all** such walks with product $a$ satisfying $ah\notin\mathbb R$, with any labels. Their internal position sets are disjoint, and avoid $i,j$. Indeed, if two walks meet at distinct positions $s<t$ with decompositions $ab,uv$, the spliced product $avh$ is real by minimality of $k$. Since $abh$ and $uvh$ are nonreal, the prefix and suffix ratios give two nonreal closed walks of lengths $s+t$ and $2(k-1)-s-t$. One length is smaller than $k$.

Use real polynomials in $T$ at the internal positions to isolate the chosen complementary walk among those with nonreal product after multiplication by $h$. As in the earlier argument the total cost in polynomial degrees is at most $(d-2)-(k-2)=d-k$. Let $W$ denote the resulting complementary product (the original $k-1$ labels plus the interpolants).

It is enough to isolate $i$ at all points by a polynomial $P$ and $j$ at all points except possibly $i$ by $Q$, of combined degree at most $d-1$. Indeed $\operatorname{Tr}(P W Q H)$ costs at most $(d-1)+(d-k)+k=2d-1$. Its extra term from $Q(p_i)$ is real because every closed walk contributing to $W_{ii}$ has length $k-1$ before the real scalar interpolants. Its surviving imaginary part from $W_{ij}h$ contradicts trace reality.

If the largest collinear set has size at most $\lfloor(d+1)/2\rfloor$, the two degrees are at most $\lceil(d-1)/2\rceil$ and $\lceil(d-2)/2\rceil$ by the interpolation estimate. Their sum is $d-1$. This case allows arbitrary other inputs, even without the pairwise promise.

## A long line

Otherwise let a line contain the maximal number $M$ of points and write $r=d-M$. For a point off the line the first cost is at most $r$, by using a hyperplane containing that line and missing the chosen point, and one factor per other off-line point. The second cost for any other point is at most $M-1$ by the interpolation estimate. Consequently **every** shortest nonreal closed walk must stay entirely on the line.

In the subfamily under consideration the only off-diagonal label is $C$. Choose one of the commuting inputs, say $A$, whose coordinate varies along the line, so that its values there are distinct. If $r=0$ this already gives a simple input. Otherwise, for each successive vertex of a proposed shortest nonreal cycle on the line take the full spectral projector $F_s$ of $A$ for that vertex's eigenvalue, including any points off the line with the same value. The trace
$$
\operatorname{Tr}(F_1 C F_2 C \cdots F_k C)
$$
is real **at arbitrary order** by pairwise realifiability of $A,C$ and real polynomial interpolation. Expanding the trace gives exactly one all-on-line term, the proposed nonreal product. All other nonzero terms are real by the preceding exclusion of shortest nonreal walks off the line. This contradiction finishes the test of the subfamily.

## Combining the subfamilies

Thus **each** original input separately is realifiable with the **same** simple $T$. The rephasing can depend on the input. The proof in [simple-state.md](simple-state.md) uses only this property and the short trace hypothesis for words on $T$ and all original inputs, available by real expansion. It now makes the entire tuple real in one basis. The general question still permits a simple spectrum that requires a noncommuting linear combination.
