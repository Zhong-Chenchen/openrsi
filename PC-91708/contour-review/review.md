# Independent review of the stick contour bound

The proposed argument establishes the rigorous upper bound ε_c^stick ≤ 39/40 = 0.975, provided the finite graph certificate is included as a reproducible computational lemma. I found no error in the local probability bound, cyclic transfer construction, or finite-box contradiction. This bound alone does not establish the ordering requested in PC-91708.

## Probability and geometry

I checked the model against the locally saved PC-91708 page and Chen's `2609.10067.txt`, Sections 2–4. Put δ=1−ε, r=1/2+δ/4 and A=707107/1000000. For a prescribed set of closed outgoing arrows at one vertex, the probabilities are r for one, 1/2 for two opposite, δ/2 for two adjacent, δ/4 for three, and 0 for four. As 2A²>1 and r<A at δ=1/40, these costs are at most A, A², A²δ, A⁴δ and 0 respectively.

Orient a simple dual circuit counterclockwise and put its inside on the left. For each contour edge, the corresponding inside primal vertex is the center of the adjacent left-hand dual square. The contour edges associated with a given inside primal vertex form a subset of that square's four sides. For a contour of length greater than four, four such sides are impossible. An adjacent pair gives one L turn; three sides give two L turns and one LL occurrence; an opposite pair gives none of either. A cyclic LLL would close a four-edge square, so it is impossible for a longer simple circuit. Therefore, with c denoting the number of L turns and m the number of consecutive cyclic LL pairs, the usual cost bound is A^(ℓ+m) δ^(c−m).

Now inspect a 13-edge self-avoiding window with central edge a→b, traversed with interior on the left. Let u be its left unit normal. The opposite edge of the same dual square, if it occurs in the counterclockwise circuit with the same primal vertex inside, must be b+u→a+u. If the window already contains a different edge leaving b+u, or a different edge entering a+u, that opposite edge cannot occur in the simple circuit. If both turns immediately before and after a→b are non-L, this edge also cannot belong to an adjacent or three-side requirement, since either would force an adjacent L. Consequently the relevant requirement has exactly one side and the factor A for this edge may be replaced by r. Different marked edges belong to different single-side requirements, so these replacements are simultaneous. The marked-edge criterion in `contour.py` implements these two tests with the correct orientation.

## Transfer matrix and exact certificate

A state is an 11-turn word whose associated 12-edge path is self-avoiding. A transition appends one turn and requires the resulting 13-edge path to be self-avoiding. It charges the central edge, the turn after that edge, an extra factor δ for a first L or A for a second consecutive L, and z^turn with z=15/4. Its base edge factor is r for the certified singleton above and A otherwise. For a simple circuit of length ℓ≥14 every cyclic 13-edge window is self-avoiding. Its labeled turn word specifies a closed walk of length ℓ in the transfer graph. Each edge and turn is charged exactly once. Since c−k=4, the original contour event has probability at most z^(-4) times this walk's weight. The graph may also contain walks which do not describe a simple closed circuit, which only increases the trace bound.

The independent DFS construction in `check_matrix.py` reproduced all 81,233 rows and 220,375 transitions of `submission/contour.py` exactly. With δ=1/40 its common weight denominator is 2,400,000,000,000. Exact integer iteration proves Mv<v on every positive coordinate for v=M^15 1, while Mv=0 at every zero coordinate. There are 602 zero coordinates. The original checker correctly permits such coordinates. To justify the spectral conclusion without assuming v is strictly positive, choose q<1 as the maximum ratio (Mv)_i/v_i over positive coordinates. Then Mv≤qv, so M^(16+t)1≤q^(t+1)v for all t≥0. This gives an exponentially decaying bound on a matrix norm, hence ρ(M)<1. No numerical eigenvalue approximation is needed.

The separate geometric enumerator checks every fixed-first-edge rooted, positively oriented simple polygon of lengths 14, 16 and 18. For each edge in each polygon it constructs the actual primal requirement groups from square centers, checks the turn identities, compares the implemented local test to an independently expressed incoming/outgoing edge test, and verifies that each marked edge is truly a one-direction requirement. It then compares the exact rational event probability to the product bound with all marked factors replaced simultaneously. The respective polygon counts are 2,058, 11,752 and 68,706, with 2,086, 13,024 and 80,532 marked edge occurrences. These finite checks support the general geometric proof; they do not replace it.

## Peierls contradiction

Assume θ(39/40)=0. Translation invariance gives a finite forward cluster almost surely from each vertex in any fixed finite box. Their union is finite, forward-closed and connected because it contains the box and every forward cluster contains its starting vertex. Chen's outer-boundary lemma gives a simple closed counterclockwise dual circuit whose crossed inside-to-outside arrows are all closed and which surrounds the entire box. Thus for every N there is almost surely such a circuit surrounding [−N,N]², of length at least 8N+4.

Rooting each contour at an appropriate crossing of the positive horizontal ray, as in Chen's Lemma 5, gives at most ℓ/2 possible roots for contours of length ℓ surrounding the origin. Their union probability is bounded by z^(-4) Σ_(ℓ≥8N+4) (ℓ/2) tr(M^ℓ), which tends to zero because ρ(M)<1. This contradicts the almost-sure existence for every N. Therefore θ(39/40)>0, and monotonicity gives the stated critical upper bound. The proof needs no explicit numerical bound on θ.

## Reproduction

Run the following from the repository root. Outputs saved alongside this review contain the complete results.

```
python3 -B PC-91708/submission/contour.py 12 15/4 1/40 --iterations 16
python3 -B PC-91708/contour-review/check_matrix.py
python3 -B PC-91708/contour-review/check_polygons.py
```
