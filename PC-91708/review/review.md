# Independent review of the PC-91708 geodesic bound

## Verdict and scope

I found no counterexample to the stated bookkeeping or to the finite-memory matrix construction. The probability argument is valid at the two proposed interior parameter values, subject to making the conditioning, deletion of charged long chords, boundary terms, and treatment of zero entries in the spectral certificate explicit. The numerical W=18 PASS lines quoted below are existing output, not an independently repeated W=18 computation. The accompanying Python program independently enumerates short paths and checks local probabilities exactly at epsilon = 5/8. It is not a proof for arbitrary path length and does not independently compute the W=18 spectral radius.

The model and problem statement were checked against the local snapshot `research/submission-refresh/round17/refresh-20270101T171655Z/pc-91708.html`. The implementation reviewed was `PC-91708/submission/paths.cpp`.

## Path events and dependence

Fix an endpoint and choose its lexicographically first shortest open directed path, with vertical steps preceding horizontal steps. Every forward chord must be closed, since it would shorten the path. For an HV turn whose alternative middle site is outside the path, the vertical-then-horizontal alternative cannot have both arrows open. This necessary event follows by comparing two equal-length paths to the same endpoint. One may take a union bound over these canonical endpoint paths, so no separate construction of a lexicographically least infinite geodesic is needed.

Write p = (1+e)/4 and q = 1-e/4. At a path vertex, condition on its main arrow being open and its perpendicular forward chords closed. If the vertical arrow initiating an HV alternative points to an off-path site, it is distinct from every forbidden chord. Its conditional opening probability is at least e/(1+e), including when another perpendicular arrow is forbidden. These conditional site variables are independent across path vertices.

Now condition on the off-path middle sites. Each middle site has at most two relevant outgoing horizontal arrows, since their endpoints are distinct sites of the self-avoiding path. If there are two they are opposite, hence cannot both open in the corner model. Grouping by middle site and integrating over its arrow choices therefore bounds the joint avoidance probability by the product of the individual bounds 1 - [e/(1+e)]p = q. This order of conditioning accounts for all dependence introduced by shared middle sites and chords. In particular, the lower bound on the initiating-arrow probability must be preserved after conditioning on chord closure.

## Collisions and deletion of long chords

When the alternative middle site y lies on the path, its corresponding q is not justified directly. Charge its removal to a perpendicular forward chord as follows. If y is later than the turn start, use the chord from the turn start to y. If y is earlier, use the chord from y to the turn start when the main step from y is horizontal, and otherwise use the chord from y to the turn end. These are forward, perpendicular chords.

Each such chord receives at most two charges. If its main step is horizontal, at most one charge comes from a turn beginning at its initial vertex and at most one from a turn beginning at its terminal vertex. If its main step is vertical, the first kind is impossible and at most one charge comes from the unique turn ending at its terminal vertex. The Python enumeration checks this assignment independently for every self-avoiding path through length 12.

At a corner-model path vertex with m forbidden perpendicular arrows, the main-arrow-and-chords probability is p - m e/4. Each forbidden arrow costs a multiplicative factor at most 1/(1+e), in the sense that p - m e/4 <= p/(1+e)^m for m = 0, 1, 2. Since 1/(1+e) <= q^2, deleting one chord restriction together with up to two of its q-cancellations can only increase the bound. For a vertex with two chords this remains true when the chords are deleted separately, because the subsequent restriction ratio is no greater than 1/(1+e). This permits deletion of chords longer than W-2 and of the corresponding cancellations. The same argument allows retaining a selected set of short chords.

For every complete W-step window retain the short chords based at its first site, and the cancellations assigned to those chords. The implementation also counts the HV turn at that first site. Turn and chord anchors near the right boundary can differ by at most W; the resulting finitely many missing or extra local factors are bounded by a constant depending on W and e, independently of path length. The final W-1 sites are handled by such a constant. At e = 5/8 every relevant local chord weight is strictly positive, so inverses used in this comparison are finite.

## Matrix and certificate

A state records a self-avoiding W-1 step path up to rotation and, for corners, the absolute axis of its first step. There are at most three nonbacktracking extensions. The next state is the shifted path, with the axis updated from the second step. The source row's weight is [p - m e/4] q^k, where m is the number of retained chords at the first site and k is its HV-turn indicator minus the cancellations charged to those chords. The exponent lies in {-2,-1,0,1}. In `paths.cpp`, a stride of 64 cannot alias points in an at-most-18-step window, and the parity loops cover all possible equalities and nearest-neighbor chords on the bipartite square lattice.

For e=a/d the integer coefficient divided by H^2 Q^2, where H=4d and Q=H-a, equals [p - m e/4]q^k. The code rounds every matrix-vector entry upward, so each computed vector dominates the exact product. The existing W=18 outputs report:

- corner, 625/1000, 23,233,338 states and 62,329,366 transitions, PASS at iteration 29 with `nondecreasing_positive=0`;
- stick, 500/1000, 11,616,669 states and 31,164,683 transitions, PASS at iteration 28 with `nondecreasing_positive=0`.

Those PASS lines use strict coordinatewise decrease, not the alternative `maximum < scale` condition. With rounded iterates v and w satisfying w >= Mv, all positive coordinates of w are strictly smaller than their corresponding v. For zero coordinates of v, the zero-exception condition forces w=0, so no edge of positive weight leaves a zero coordinate for a positive coordinate. Every zero coordinate of v has no positive-weight walk as long as the number of preceding iterations, because the initial vector is strictly positive and rounding is upward. Consequently the zero-coordinate submatrix is nilpotent, while the positive-coordinate submatrix has spectral radius below one by the strict vector inequality. Thus the full nonnegative matrix has spectral radius below one. The same conclusion follows immediately from the other code branch when the maximum falls below the initial scale.

Strict spectral contraction bounds the total probability of canonical paths of length n by C times a geometrically decaying function of n. Infinite reachability supplies vertices at arbitrarily large directed distance, and hence such paths for arbitrarily large n. This gives theta(e)=0. Continuity of the finite matrix entries and spectral radius at each tested interior parameter extends contraction to an interval on the right, establishing strict lower bounds above 5/8 and 1/2 respectively. This does not establish the desired ordering between the two critical parameters.

## Independent checks and limitations

Run `python3 PC-91708/review/check_paths.py`. The complete output is in `check_paths.out`. For all fixed-first-step self-avoiding paths through length 12 it verifies the collision-to-chord mapping, maximum charge two, and at most two different targets per external midpoint. For widths 5 through 9 where the path is long enough it compares the code's local chord count and exponent with independently formed path sets. For all paths through length 9 it computes the corner event probability using rational arithmetic at e=5/8 and checks the product upper bound. The local exact calculation counts the necessary events considered here and does not enumerate the full canonical-geodesic event.

The stick weight uses the one possible backward chord, with local factor (1-e)/4 when present and p otherwise. The short-path collision and exact probability program covers the corner case only. No independent W=18 matrix generation or numerical rerun is claimed in this review.
