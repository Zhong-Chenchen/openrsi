# Paired dynamical restrictions

## Intervention and stationary measure

For fixed pins, let $x$ denote a configuration of labelled particles on the periodic square, $G(x)$ its Delaunay edge set, $z_i$ the degrees, and define

$$
Q(x)=\sum_i|6-z_i|,\qquad I(x)=\#\{\text{isolated adjacent 5–7 components}\}.
$$

Both counts include pins. The signed sum $\sum_i(6-z_i)$ is identically zero on the triangulated torus. The absolute sum changes when coordination defects appear or vanish. Each individual Metropolis proposal first passes the ordinary thermal test. In a restricted branch it must also satisfy $F(x)=F(y)$ for its two endpoints, using just one of the following choices of $F$.

| Branch | Constraint | Motion it can still admit |
|---|---|---|
| open | constant | all ordinary moves |
| frozen | $G$ | vibrations, collective translations of mobile regions, and deformation within the initial connectivity |
| charge | $Q$ | split or recombination at constant total absolute charge, glide and rearrangements |
| isolated | $I$ | creation of a neutral defect quadrupole away from other defects, and glides preserving the isolated count |

The symmetric indicator $S_F(x,y)=1\{F(x)=F(y)\}$ multiplies the ordinary off-diagonal kernel. Detailed balance follows directly by multiplying both sides of $\pi(dx)K(x,dy)=\pi(dy)K(y,dx)$ by this same factor. Return the missing probability to the diagonal. Each modified kernel therefore preserves the original Gibbs law and its conditionals on the accessible sectors. A chain started from a given state cannot change its sector. Short continuations probe a dynamical sensitivity to this restriction. Only a start sampled from the stationary distribution ensures an unchanged marginal law at every time. Kinetic rates, including the short-time accepted step variance, can change. Compare lags in common attempted sweeps, with matched proposal and uniform random numbers.

For $h=16$ or $64$ Brownian times, the segment starts are $0,h,2h,\ldots,256-h$, including the post-warm-up state at zero. Reinitialize all branches at each start from the ordinary trajectory. Compute the same distance labels from that state for all branches. A paired map value is $\Delta_{\rm open}-\Delta_F$, where each $\Delta$ pools mobile mover–segment pairs at that lag within the two groups. A positive value means the constraint lowers the near-minus-far MSD. The sparse segment grid differs from the primary observational estimator. The contrast can include changes in the far group. It is essential to inspect both MSDs. The three interventions overlap and their effects are not additive.

## Implementation checks

For a single moved site, start with its old incident triangles. For every consecutive pair of neighbours $j,k$ in counterclockwise order check that the triangle retains positive orientation and that neither of the vertices across the radial edge $(i,j)$ or the opposite edge $(j,k)$ lies inside its circumcircle. These are the only edges initially incident to a triangle whose coordinates changed. With the moved point as origin, other vertices $a,b$ and opposite point $d$, the inside condition is

$$
|a|^2 (b\times d) + |b|^2 (d\times a) + |d|^2(a\times b) < 0.
$$

The sign follows by expanding the incircle determinant with the row for the origin. All vectors use minimum images. On failure, legalize a diagonal by replacing it by the opposite one, then check each of the four bounding edges whose incident triangles have changed. Repeat until no violation remains. Near-degenerate predicates and inverted triangles fail the run. The filter applies to the final proposed configuration after all flips in one move. A veto restores every affected ring and the old coordinates. The swap log records the attempt index, chosen mobile ID, veto flag, number of flips in this proposal, proposed changes in $Q$ and $I$, and the two diagonal pairs for each flip. Group by attempt before accumulating changes in either observable.

The open branch must reproduce the reference unwrapped coordinates exactly, including after each segment restart. Reconstruct the graphs independently by applying the accepted swap rows to each initial edge set, and compare with the full cached triangulations for the open run. For filtered runs also compute fresh periodic triangulations with the SciPy code at segment endpoints and diagnostic samples. Compare the integrated accepted energy change with a separate all-pair cutoff sum at both ends of every segment. [Local mesh](src/mesh.hpp) · [Native continuations](src/branch.cpp) · [Driver and assertions](src/branch.py)

A fixed $I$ prevents a change in the number of isolated graph components but can admit a redistribution at fixed count. It also affects mergers with larger clusters. A fixed $Q$ prevents net production of coordination charge in a move, including short-lived changes. Either filter can reroute paths. A frozen graph suppresses all these processes together with ordinary thermal flips. None provides a selective intervention on an individual named dislocation or a direct causal estimate for the original experiment.


The C ABI now rejects nonpositive dimensions, invalid cutoffs, invalid mode or timing counts, negative capacity and null buffers before constructing its random distribution. A direct include of mesh.hpp remains unsupported because it relies on Point and standard library declarations supplied by mc.cpp. The audit report records the failed standalone-header check and the duplicate-symbol failure from compiling both source files together.
