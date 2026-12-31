# Stationarity audit of the PC-1335 geometry argument

This audit checks the assumptions behind the pair-normalized sixth-order obstruction in research/verification/PC-1335/geometry.md. The local polygon inequalities and the constants in that document are algebraic checks. The points below concern the probability and point-process steps that connect those inequalities to the revised disorder condition.

## Verdict

The shared-edge obstruction is valid for a stationary marked cell-center process once the correlation condition is stated as decay of the stationary radial pair measure. The proof does not require isotropy of an individual realization or ergodicity. It does require a connected face-adjacency graph, a translation-covariant center and neighbor rule, and a tail-uniform interpretation of g6(r) -> 0 on the radial pair measure. A finite second moment for counts in bounded windows is enough for the required pair measures and the window-count estimate.

The geometry document should state the following qualifications explicitly.

* b=0 must be a Palm or stationary expected RMS equal to zero. A finite-window empirical RMS or a zero-density set of defects does not imply that every vertex has three 120 degree angles.
* The g6 in the pair contradiction is the stationary pair-Palm ratio of the actual marks. The paper's formula averages unordered pairs in a finite cell. Passing to the infinite stationary statement requires a thermodynamic or ergodic identification.
* Radial decay must control the whole tail of the radial pair measure. Pointwise convergence after discarding an unspecified null set is too weak for the tail estimate unless it means an essential uniform limit.
* A progenitor extension needs one stationary point per face and the same six-edge incidence used in the geometric estimate. The source's final refinement does not supply that map or incidence.
* A Delaunay version needs a jointly stationary, locally finite triangulation and a stationary tie-breaking rule for cocircular configurations.

## Correct pair obstruction statement

Let Phi be a stationary, simple, locally finite point process of cell centers with intensity lambda > 0. Let each center carry a measurable mark psi_x with |psi_x| <= 1. Let U be a unit complex random variable that is invariant under translations of a realization. Assume the count in one unit square has finite second moment.

For a Borel set B in displacement space, define the ordered pair measure per unit area

~~~text
eta(B) = E sum_{x in Phi cap Q} sum_{y in Phi, y != x} 1_{y-x in B},
nu(B)  = E sum_{x in Phi cap Q} sum_{y in Phi, y != x}
              Re(psi_x conj(psi_y)) 1_{y-x in B}.
~~~

Here Q is any unit square. Push these measures forward by v -> |v| and call them eta_bar and nu_bar. Since the mark is bounded, nu_bar is a signed measure absolutely continuous with respect to eta_bar. Write g = d nu_bar / d eta_bar. A sufficient decay hypothesis is

~~~text
for every epsilon > 0 there is R_epsilon such that
|nu_bar|(A) <= epsilon eta_bar(A)
for every Borel A contained in [R_epsilon, infinity).
~~~

Equivalently, ess sup_{r >= R} |g(r)| -> 0 with essential supremum taken with respect to eta_bar. This formulation retains atoms at radial shells. If the intended g6 is complex, convergence of that complex ratio to zero implies this condition for its real part. The real part is the quantity entering the second moment below. For an unordered pair average, order both members and take the real part. The result is the same shell measure because Re(psi_x conj(psi_y)) is unchanged when the pair is reversed.

If the Palm projected mean satisfies

~~~text
Re E^0[conj(U) psi_0] >= q > 0,
~~~

then the stated radial decay is impossible. For a disk W_R, let A_R be its area and Z_R = sum_{x in Phi cap W_R} psi_x. Stationarity and Cauchy--Schwarz give

~~~text
E |Z_R|^2 >= |E[conj(U) Z_R]|^2
             = lambda^2 A_R^2 |E^0[conj(U) psi_0]|^2
             >= lambda^2 A_R^2 q^2.
~~~

The real pair expansion is

~~~text
E |Z_R|^2 = E sum_{x in Phi cap W_R} |psi_x|^2
            + integral alpha_R(v) nu(dv),
~~~

where alpha_R(v) = |W_R cap (W_R-v)|. For a disk, alpha_R(v) depends only on |v|, so the second term is the radial integral of alpha_R(r) against nu_bar. The diagonal is at most lambda A_R. The bounded radial part is at most A_R eta_bar([0,r0]). The tail is at most

~~~text
epsilon E[N_R(N_R-1)] <= epsilon E[N_R^2].
~~~

If m unit squares cover W_R and C2 bounds the second moment in one square, then

~~~text
E[N_R^2] <= m sum_i E[N_i^2] <= C2 m^2 = O(A_R^2).
~~~

After division by A_R^2, first let R tend to infinity and then let epsilon tend to zero. This contradicts the positive lower bound. The argument uses stationarity of the marked process, not isotropy or ergodicity.

## Stationarity and the six-fold frame

With three edges at every vertex, straight edges, and an edge-to-edge planar embedding, b=0 implies that the expected nonnegative angular error in every unit box is zero. A countable cover then gives zero error at every vertex almost surely. The face-adjacency graph must be connected for the three global edge directions to propagate through the whole realization. It is useful to state this as connectedness of the dual face graph.

All edge normals differ by multiples of pi/3 or pi, so U = exp(6 i arg n) is independent of the selected edge normal. It is translation invariant within a realization. A random global rotation can make E psi_0 equal to zero, but it rotates U and every psi_x by the same sixth-order phase. The projected mean E^0[conj(U) psi_0] and all pair products remain unchanged. This is why isotropy of the law does not invalidate the proof. A raw first-moment argument using E psi_0 would be invalid for a randomly rotated crystal, whose raw mean vanishes while its pair g6 is one.

If the problem's b is defined only from a finite realization or from a limiting empirical density, stationarity alone does not justify the countable-cover step. One needs the stationary Palm RMS definition, or an ergodic theorem and uniform integrability that identify the empirical statistic with the stationary one. The same distinction applies to an empirical per-realization g6 limit. The theorem above assumes the stationary pair-Palm ratio itself has the stated radial tail decay. To use an almost-sure empirical condition, add ergodicity of each stationary component or explicitly assume the componentwise pair-Palm decay.

## Singular radial shells and finite second moments

The radial pair measure may have atoms. Periodic or partially constrained processes give shell masses, and a statement about a Lebesgue density alone can miss them. The Radon--Nikodym formulation above includes every atom with its mass. The finite second moment assumption is enough for local finiteness. If Q_r is the finite union of unit squares meeting the radius-r neighborhood of Q, then

~~~text
eta_bar([0,r]) <= E[N(Q) N(Q_r)]
                   <= (E[N(Q)^2] E[N(Q_r)^2])^(1/2) < infinity.
~~~

No global second moment of the total count is needed. The covering estimate uses the same local bound and gives the required O(A_R^2) control.

The source paper defines g6 with an average over unordered pairs in a finite periodic cell and integrates it only to L/2. That finite-cell quantity does not by itself establish the infinite stationary tail condition used here. The PC-1335 revision supplies the asymptotic decay requirement, so the theorem should cite the revised condition rather than the paper's finite-cell I6.

## Endpoint and progenitor wording

For vertex means and area centroids, the endpoint argument in geometry.md can retain the non-strict threshold a <= sqrt(192456/802009) if its equality hypotheses are stated. At equality, equality in the Cauchy step gives H = k(H^2 + w X^2) with k > 0, hence H > 0 almost surely. This is the reason the displacement has a well-defined angle at the equality case. The sentence that attributes H > 0 to distinct assigned points is insufficient for arbitrary assigned points. Equality in the angular polynomial leaves the two possibilities sin^2(theta) = 0 and sin^2(theta) = 11/108. Equality in the six-incidence average would require the fraction 7267/26950 of the six sides to have the first value, which is not an integer multiple of 1/6. The endpoint contradiction therefore needs the full equality chain, not only the displayed lower bound q(a) >= 0.

A corrected statement for assigned progenitors is

~~~text
Let C_F be one distinct point per face, jointly stationary with the tiling,
with finite local second count moment and the same six shared-edge incidence.
Set delta^2 = E_face |C_F-P_F|^2 / mu^2. If

    a^2 + 8 delta^2 / 3 <= 192456/802009,

then the shared-edge pair-normalized g6 cannot tend to zero, provided the assigned points are distinct, jointly stationary, and retain the same six-edge incidence. At equality, distinctness gives Q>0 and Cauchy equality with E[H]>0 gives H>0, so the endpoint six-side contradiction applies.
~~~

The endpoint equality argument is valid under those added conditions. Distinctness alone does not put an assigned point inside its face and does not imply H > 0. The Cauchy equality implication does. The source optimization does not provide a stationary map from final faces to progenitor points with preserved shared-edge incidence, so this conditional theorem cannot be applied to the paper's final refined networks without new data.

## Delaunay-neighbor wording

The Delaunay estimate concerns geometric centers that lie inside their convex cells, such as vertex means and area centroids. A corrected statement is

~~~text
Assume the geometric center process is simple, stationary, locally finite, and
has a jointly stationary, locally finite planar Delaunay triangulation. Use a
stationary tie-breaking rule when cocircular points admit several triangulations.
Under the four-good-cell empty-disk estimate in geometry.md, the Delaunay
shared-edge mark has positive projected mean for

    a <= 1/sqrt(2310).

Consequently its stationary pair-normalized g6 cannot tend to zero.
~~~

The constant follows from a missing shared-edge fraction at most 576 a^2, a planar mean-degree bound of six, and the loss 2304 a^2 in the normalized mark. At the endpoint, 2304 + B L < 2310, so the lower bound remains strictly positive.

The phrase \"any stationary choice of planar Delaunay triangulation\" must include local finiteness and translation-covariant measurability. A nonstationary tie-breaker can destroy stationarity of the mark even when the centers are stationary. If the chosen Delaunay graph has unbounded degree or is not a locally finite planar triangulation, the mean-degree step is unavailable.

## Progenitor and exact centroid-dual limits

The exact triangle-centroid periodicity argument is a theorem about an unrefined centroid dual. A precise version assumes a connected locally finite triangulation, degree six at every progenitor, network vertices

~~~text
z_i = (x + y_i + y_{i+1}) / 3,
~~~

and a final edge-to-edge trivalent network with b=0. The telescoping identity makes the centroid hexagons alternating, and the endpoint-star reflection propagates through the connected network. Two independent compositions of parallel reflections give periods, so the final centroid network has Bragg peaks.

This conclusion concerns the final centroid network. It does not imply that the progenitor point process itself is periodic, and it does not survive an arbitrary second-stage movement of the network vertices. If the order parameter is measured on progenitors after that movement, a separate relation between the progenitor Delaunay graph and the final shared-edge graph is required.

## Reproducible checks

stationarity_pair_check.py checks the endpoint constants, verifies the diagonal plus real ordered-pair shell expansion on a finite marked point set, and records the unit-square second-moment covering inequality. It is an algebra and measure bookkeeping check rather than a simulation of a stationary ensemble.

The command

~~~sh
python3 -B stationarity_pair_check.py | tee stationarity_pair_output.txt
~~~

produces the committed output.
