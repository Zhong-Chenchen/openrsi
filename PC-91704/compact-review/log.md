# Compact occupation review

## Setting and a conditional finite-support result

Assume the walk and weights of the pinned 18611 manuscript. Almost surely, suppose that every fixed occupation fraction converges,

    L_n(i)/n -> p_i,

and that sum_i p_i = 1. The latter holds, for example, if visits outside one fixed finite set are o(n). Then the positive support is a union of disjoint consecutive components, each containing two or three sites. On a two-site component the two masses are equal. On a three-site component the centre mass is the sum of the endpoint masses.

There is an additional restriction at a zero-mass site z. Put h_j = p_{j-1}+p_{j+1}. Then

    sum_{j=z-1,z+1: p_j>0} p_j/h_j <= 1.            (A)

In particular, a two-site positive component cannot be separated by exactly one zero site from any other positive component. If two three-site components are separated by exactly one zero site, the sum of the fractions of their component masses at the two facing endpoints, each normalized by its own centre mass, is at most one.

This result does not require a bound on the speed of convergence. It does not prove that occupation fractions converge, nor that only one positive component exists.

## Proof

Write N_ij(n) for the number of transitions i -> j. If p_i>0, then h_i>0 because each visit to i, except at most one, has an adjacent visit. Regular variation and convergence of the occupation fractions give, on visits to i,

    P(X_{k+1}=j | history at k) -> p_j/h_i.

The bounded-increment martingale strong law and Cesaro summation imply

    N_ij(n)/n -> p_i p_j/h_i.

The two counts across a fixed edge differ by at most one, so adjacent positive sites satisfy h_i=h_j. On a positive component, all h_i are equal to a constant h. At the left endpoint v this gives p_{v+1}=h. The next two equations give p_v+p_{v+2}=h and p_{v+1}+p_{v+3}=h. Hence p_{v+3}=0. A singleton component is impossible by the first observation. A component has size two or three, with the stated masses. An infinite positive component is impossible by the same calculation.

For (A), fix a zero site z with a positive neighbour j. Its local time M_k=L_k(z) tends to infinity almost surely. This follows from the recurrence theorem cited in the pinned manuscript; alternatively it follows by conditional Borel-Cantelli from the positive density of visits to j. For every epsilon>0 and all large k, uniformly for 1<=m<=k+O(1),

    w(m)/m >= (1-epsilon) w(k)/k.

This follows from w(m)~m/ell(m) and monotonicity of ell, treating the finitely many small m separately. At times X_k=j, the other neighbour of j has mass h_j>0, whereas M_k=o(k), so

    E[ log M_{k+1}-log M_k | history ]
        >= (1-o(1)) 1{X_k=j}/(k h_j).

The same bound holds with the sum over both positive neighbours. The compensated log-increment martingale converges almost surely: the sum of its actual squared increments is bounded by sum_{m>=1} log(1+1/m)^2, and the expected sum of the predictable squared increments is therefore finite. Also, summation by parts gives

    sum_{k<=n} 1{X_k=j}/k = p_j log n + o(log n).

Consequently log M_n >= (sum_j p_j/h_j-o(1)) log n. Since M_n<=n+O(1), (A) follows.

The probability-one martingale events can be chosen simultaneously for the countably many fixed sites and edges.

## Checks and limitations

* The pair-component exclusion is strict because the positive endpoint of a two-site component has p_j/h_j=1, and the other component contributes a strictly positive term.
* In the proof of (A), the coefficient must use h_j, the mass of the other neighbour of j. Merely summing positive-site masses would give the wrong condition.
* Condition (A) leaves two three-site components separated by one zero site when the facing endpoint ratios have sum at most one. It also leaves components separated by two or more zero sites. Thus this approach has not established concentration on a single triple from occupation of an arbitrary finite set.
* A naive fluid-limit argument does not exclude several macroscopic components separated by sublinear bottlenecks. Positive connected components satisfy the equations above, and the zero sites require a separate invasion estimate. Even (A) can be compatible with several components.
* The proposed exchange inequality at an exterior vertex appears compatible with only o(n) visits farther outside. The bounded clock error contributes O(w(n)), which is o(n/(log n)^b) for every fixed b. The term involving the farther local time multiplies the number of departures from the exterior vertex and can be absorbed as o(1) of its increase. It would be incorrect to estimate this multiplicative term as an additive O(n/(log n)^b) without absorption.
* The argument above is a conditional profile classification. It does not supply a proof of finite-set occupation, convergence of occupation fractions, or unconditional three-site concentration.
