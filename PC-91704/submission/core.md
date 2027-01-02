# The occupation law is almost surely a balanced triple

For [Physics Commons PC-91704](https://openrsi.foundation/openrsi-physics/commons/p/PC-091704/) let \(L_i(n)=1+\sum_{m=0}^n{\bf1}_{X_m=i}\). Start at 0 and choose either neighbour proportionally to its weight \(w(L_i)\), where \(w\) is positive, nondecreasing and \(w(j)\sim j/\ell(j)\), with
\[
 H(x)=\log\log x,\qquad \ell(x)=\exp(\log x/H(x)),\qquad
 W(m)=\sum_{j=1}^{m-1}1/w(j)
\]
for large arguments, with linear interpolation of \(W\).

**Theorem.** Almost surely there is a unique integer \(c\) such that
\[
 (L_{c-1},L_c,L_{c+1})/n\longrightarrow(1/4,1/2,1/4).
\]
For \(R(n)=W^{-1}(W(n/2)/2)\) the total number of visits outside this triple is asymptotic to \(2R(n)\), and each adjacent outer site receives \((1+o(1))R(n)\) visits. For every fixed integer \(d\ge2\) and either sign,
\[
 \log\frac{n}{L_{c\pm d}(n)}
       \ \sim\ (\log 2)\,(\log\log n)^{d-1}.                       \tag{1}
\]
For the eventually exact weight \(j/\ell(j)\), the total exterior count is asymptotic to \(n/[2(\log n)^{\log 2}]\). The prefactor depends on more than the equivalence class of the weight. These are occupation statements despite recurrence.

## Attribution and proof map

[Denis Titov, #18689](https://github.com/OpenRSI-Foundation/physics-commons/issues/18689), [fixed text](https://raw.githubusercontent.com/DTitovAI/physics-commons-research/b5a309aeb0a06c5f5f13a55ebd66474d2c36f4fe/pc-91704/proof.md), already proposed an affirmative answer to the stated occupation question, with a choice between a balanced triple and an edge limit. Its status at the comparison was pending review. [Feng-Yuan Kuang, #18611](https://github.com/OpenRSI-Foundation/physics-commons/issues/18611) gave a five-site criterion with a quantitative tail hypothesis, together with a lower leakage bound. We claim no priority on the yes/no answer, the barrier, synchronization, stationary-block description or ordered clock transfer of #18689. We use those ideas and include the details needed to check the stronger conclusion. Sections 1–4 below are a derivation of the classification, with a cumulative-mass choice of cuts and a dyadic transition estimate in §3. Section 4 also uses the earlier local contraction in [five.md](five.md).

The main new step is the [exclusion of an occupied edge](../edge-late/exclusion.md), using the [two weak-neighbour balance equations](../edge-late/balance.md) and amplification for two fixed paths on a shorter time scale. It stands on its own, without §§1–4 of this file. The [exact adjacent growth law](leakage.md), [inverse calculation](../extension/inversion.md) and §5 then identify the total leakage and all fixed outer scales. These conclusions also apply directly to a given balanced-triple limit without the comparison of competing blocks. A separate [simultaneous barrier](positive.md) gives a positive probability for the prescribed centre 0.

## 1. Reduction to finitely many stationary blocks

Use the geometric tail bounds in [positive.md, §4](positive.md). They follow from the one-sided construction in #18689 §2 and recurrence in [Qin, Theorem 1.1](https://arxiv.org/abs/2612.44698v1). At a successful record the first outer edge beyond the new leaf has at most \(B(e_0)=e_0/(\log e_0)^{1/10}\) outward traversals for sufficiently large input \(e_0\). Each further edge carries at most half the preceding count. Since inward crossings are bounded by outward crossings on each of these edges, a random finite interval captures all but \(O(n/(\log n)^{1/10})\) visits. Work on the countable choices of a fixed such box, enlarged with a buffer on each side. All probability-one local estimates below hold simultaneously for fixed finite boxes.

For every fixed site \(L_i=n^{1-o(1)}\) by (14b) of [leakage.md](leakage.md), starting each time from a site with a linear share in that finite box. There are only finitely many choices of starting site and boundedly many neighbour steps to any chosen fixed site. Write \(a_i=w(L_i)\). The synchronized clocks (14c) there give a common increasing pre-step clock \(T\). On any subinterval of \([n,2n]\), for the directed crossing count \(N_{ij}\) and either neighbour \(j\),
\[
 \Delta N_{ij}=\int a_i a_j\,dT+O(n^{1/2+o(1)}),\qquad
 \Delta L_i=\int a_i(a_{i-1}+a_{i+1})\,dT+O(n^{1/2+o(1)}).          \tag{2}
\]
Multiply the edge-clock increments by the nondecreasing \(a_i a_j\) and use summation by parts. Sum the two incoming counts for the second identity. The error is uniform over subintervals, hence also over endpoints selected from a path.

Let \(x_i(n)=L_i(n)/n\) in the box, with zero extension for the limiting simplex. Put \(b_i(x)=x_{i-1}+x_{i+1}\) and \(Q(x)=\sum_i x_i b_i(x)\). Along the tail \(Q\) is bounded below by a positive constant. A site with a fixed positive share has a total neighbouring count at least its own minus a constant. The buffers contain these neighbours. As in #18689 §3, interpolate \(L_i(\lfloor nu\rfloor)/n\) and take a subsequential locally uniform limit \(y_i(u)\) on \(u>0\), using the Lipschitz bound. The sum is \(u\), and the buffers have zero limiting shares. Monotonicity and regular variation give convergence of the weights divided by \(w(n)\) to \(y_i\), uniformly on compact time intervals, including where the limit vanishes. The measures \(w(n)^2dT/n\) have bounded mass on such intervals by summing (2) and using the lower bound for \(Q\). In the limit \(dy_i=y_i b_i(y)d\nu\), \(du=Q(y)d\nu\) for a subsequential weak limit \(\nu\). Indeed one can test (2) against smooth functions by summation by parts. Hence every limit on a bounded log-time interval solves
\[
 \dot x_i=x_i(b_i(x)/Q(x)-1),\qquad
 \dot Q=2\sum_i x_i(b_i(x)-Q)^2/Q,                                 \tag{3}
\]
where \(x=y/u\) and the dot means differentiation in \(\log u\).

When the derivative of \(Q\) is zero each occupied site has neighbouring sum \(Q\). Each contiguous positive block is either \((Q,Q)\) or \((p,Q,Q-p)\) with \(0<p<Q\), by starting the equations at the first positive entry. With \(k\) blocks the only possible value is \(q=1/(2k)\). The observed \(Q\) converges to one such value. Indeed on a closed band avoiding this finite list the derivative has a uniform positive minimum on the simplex. Late downward passages across a strictly interior sub-band are impossible. For passages of log-time length at most one, extract a limit on a unit interval and use monotonicity. For a longer passage each full unit interval in the band gains a uniform positive amount by compactness and the final fractional interval can lose only \(o(1)\). This excludes distinct limit values, and a constant limit along every shifted window forces stationarity in (3). In particular the distance to the compact set of \(k\)-block laws tends to zero, and
\[
 \sup_{n\le m\le Cn}\|x(m)-x(n)\|\to0                              \tag{4}
\]
for each fixed \(C>1\).

## 2. Close comparisons in a finite box

We detail the comparison inherited from #18689 §§4–5 to specify its use below. Assume a positive-probability set with \(k\ge2\), fixed \(k\) and fixed finite interval \(I\) containing the occupied box plus at least four buffer sites on each side. Use (2) on a larger box as needed. In the paused-clock construction of [Basdevant, Schapira and Singh, §3.3, Lemma 3.2](https://arxiv.org/abs/1201.0658v2), subtract the same real parameter from all first right exponentials at sites of \(I\). Conditional on their transverse differences and all other clocks the parameter has positive density on the admissible interval. There is a bounded set of parameters of positive length giving the specified event. Almost every pair in that set is ordered at all local departure prefixes, by applying the one-coordinate lemma successively. To justify the intermediate paths, for each possible subset of changed coordinates the map from the transverse differences and the two parameters to the mixed vector has full rank, since restricting to equal parameters already spans the vector space. Fubini therefore allows fixing data for which almost every pair has all those mixed paths recurrent and tie-free. We only need finitely many such pairs at any scale.

Restrict the set by Egorov's theorem to obtain uniform tail estimates in (2)–(4), the bounds \(L_i=n^{1-o(1)}\), convergence to the stationary set, and the asymptotic fraction of visits to \(I\). These are countably many convergences or eventual inequalities, so one can discard a summable total length smaller than the measure of the set. We can also bound the first right traversal times in \(I\) by a fixed constant there. On the finitely many relevant directed lists, among the first \(4N^2\) exponentials all individual values are \(O(\log N)\), and every consecutive segment of length at least \(N^{1/3}\) has sum \((1+o(1))\) times its length. This follows from exponential concentration and a union bound over dyadic \(N\), using countably many fixed relative errors. Bounded changes in the first entries preserve the estimates.

For each large dyadic \(N\) choose two such parameters separated by at least \(N^{-1/4}\), with \(X\) the base and \(Y\) the more rightward path. They can be chosen so that the differences \(d_i(l)=R_i^Y(l)-R_i^X(l)\) in the first \(l\) right-departure counts at site \(i\) satisfy
\[
 0\le d_i(l)\le lN^{-1/20}
   \quad(N^{0.9}\le l\le 3N^2,\ i\in I).                        \tag{5}
\]
Here \(R_i^P(l)\) counts right moves among the first \(l\) departures. To see this, partition the parameter range into bins of width \(N^{-1/4}\), use every other occupied bin of the more numerous parity, and choose one admissible parameter from each, with all pair comparisons valid. There are at least a constant times \(N^{1/4}\) choices. Pair consecutive selected values disjointly. At any fixed index the count differences telescope to at most \(l\). On a multiplicative grid of mesh \(N^{-1/20}/10\), at most \(O_I(N^{1/10}\log N)\) pairs violate the half-sized bound somewhere. Interpolation by the unit step bound gives (5).

Use the visit index \(n\) in \(I\) for the base path, between \(N\) and \(N^2\), allowing a fixed factor extension of the range for short windows. All current weights refer to this path. Physical time at the indexed visits is \((1+o(1))n\). Any window of \(\lceil nN^{-1/50}\rceil\) visits beginning at a comparable index contains at least \(nN^{-1/50-o(1)}\) crossings of every fixed directed edge in the enlarged box. Indeed sum (2) over \(I\), obtaining the window length on the left and a bound \(C_I n^2\Delta T+O(n^{1/2+o(1)})\) on the right, then use the directed lower bounds from (2). Counts and weights at sites of \(I\) vary by relative \(o(1)\) during the window, since only \(O(nN^{-1/50})\) visits can be added there and the weights are regularly varying. All sites used in transfers below, with their neighbours, are interior to \(I\).

Use the nondecreasing differences \(D_i(l)\) of consumed durations at base prefixes, as defined in [exclusion.md, §2](../edge-late/exclusion.md). Each has a direct positive contribution at least \(cN^{-1/4}\) from its modified first right clock. At the \(s\)-th visit to site \(i\) at index \(n\), write \(D=D_i(s-1)\), \(d=d_i(s-1)\) and \(a_\pm=a_{i\pm1}\). The two sums in (6) of that file, plus the two terminal errors, bound \(D\) above. All the corresponding destination weights are \((1+o(1))a_\pm\). In fact the relevant directional indices differ from the base indices by at most \(O(nN^{-1/20})+O(1)\) by (5), and at a fixed local visit number the incoming prefixes in \(Y\) and \(X\) differ by the same bound by edge alternation. The preceding and following short windows have more crossings than both displacements combined, so all these indices are attained between the corresponding destination visit counts. Those counts are at least \(N^{0.9}\) for large \(N\), and the upper range in (5) also covers the two bracketing windows. Each terminal error is \(O(n^{-1+o(1)})\). The individual exponential bound first gives \(d\ge N^{2/3}\), and then the segment estimates give
\[
 d\ge(1-o(1))D/(1/a_-+1/a_+).                                   \tag{6}
\]

For clarity, use the normalized quantity \(D_i/a_i\). At arrival \(s\) the increase \(w(s)\to w(s+1)\) in its denominator loses a fraction \(\lambda_s=1-w(s)/w(s+1)\) of that quantity. Write \(J(s)=1/w(s)-1/w(s+1)\). The two incoming index segments of length \(d\) at the jump contribute at least \((1-o(1))d J(s)\) **each** to the neighbouring unnormalized differences. This is the exact expansion proved in [exclusion.md, §4](../edge-late/exclusion.md). Both segments have entered the respective base prefixes by the end of the next short window. Divide by the receiving weights at delivery and apply (6). At least \(1-o(1)\) of the loss is thus available with respective proportions
\[
 p_{i,i-1}=\frac{a_+}{a_-+a_+},\qquad
 p_{i,i+1}=\frac{a_-}{a_-+a_+}.                                  \tag{7}
\]
This works with plateaus, where the loss is zero. The distinct summands are indexed by the pair of directional index and weight jump. The direct first-clock contribution was separated before expansion.

## 3. A cumulative-mass cut and a contradiction

Use nonnegative amounts at a selected interval of sites, initialized at index \(N\) by direct contributions \(cN^{-1/4}/a_i\). At each visit retain \(1-\lambda_s\) of the active amount at that site, sending \((1-\varepsilon_N)\lambda_s\) of it in the proportions (7), with \(\varepsilon_N\to0\) chosen to cover all the uniform errors. Drop transfers leaving the selected interval. Count amounts in transit toward the receiver in the total, activating them only after the short delivery window. At all times the active amount is at most \(D_i/a_i\). Indeed retention preserves the unnormalized amount and deliveries use distinct jump summands by §2. Delaying activation requires no premature use of a transfer, since (7) already used the receiving denominator at delivery. We can also discard any part of these amounts. At index \(n\) the sum of active and pending amounts is at most \(n^{-1+o(1)}\). All are covered by distinct terms of the \(D_i\)'s at most one additional short window later, whose sum is at most \(O_I(\log N)W(3n)=n^{o(1)}\) as in (4) of the exclusion proof. All relevant weights are at least \(n^{1-o(1)}\). This argument counts the funding of surviving amounts only, including any outstanding deliveries.

More explicitly, the initial amounts draw only on the direct differences of the modified exponentials. Each subsequent transfer draws on a distinct collection of pairs (directed clock index, jump level), disjoint from all preceding collections. In transit its amount is already expressed using the receiving weight at delivery. Once active, its unused fraction is supported by the same unnormalized terms divided by the current weight. Thus no summand is counted both as active and as pending.

At each dyadic visit index \(n\) from \(N\) through \(N^2\), choose a nearest stationary law with \(k\) blocks. Write \(q=1/(2k)\), fix \(0<\delta<q/20\), and take one threshold \(\theta\) in \([2q-2\delta,2q-\delta]\) for all these dyadics. Select the first site \(u\) whose cumulative mass **from the left** reaches \(\theta\), and the first site \(v\) from the right using the same threshold. The cut interval is \([u,v]\). They belong to the first and last blocks respectively, separated by at least one other site. We may choose \(\theta\) so the interval changes only \(o(\log N)\) times. Indeed each cumulative sum changes by \(o(1)\) per doubling, by (4) and proximity to the stationary laws. For a uniform threshold the chance of crossing one of the finitely many sums is \(o(1)/\delta\) per doubling. Average the number of changes and avoid all finitely many ties. This deterministic selection may depend on \(N\) and the base path.

At the left endpoint \(u\) of a selected interval the mass is at least \(\delta\), the outer neighbour has mass at least \(q-2\delta\), and the inner neighbour has mass at most \(2\delta\). Indeed a left block consists of the pair \(q,q\) or the triple \(p,q,q-p\). The selected site in the triple is the centre if \(p+q\ge\theta\), otherwise its right leaf. The reflected facts hold at \(v\). They persist up to \(o(1)\) throughout the doubling, for both the interval selected at its start and that selected at its end, by (4). Each endpoint changes by at most one site between the two selections. For example, the cumulative mass through the site just past the old left cut is at least \(2q\), and that strictly before its preceding neighbour is at most \(q\), so a larger move is impossible. Thus the common intersection is nonempty.

On a doubling with an unchanged interval, (7) bounds the outward loss proportion by \(C_q\delta+o(1)\) at the two ends. At any arrival in this doubling the fraction lost from the whole total is at most
\[
 (\varepsilon_N+C_q\delta+o(1))\lambda_s.                         \tag{8}
\]
For a doubling with a change, the following rule suffices.

* If at least half of the total starts in the intersection of the two intervals, keep only those amounts and use the intersection for that entire doubling, then expand to the new interval. Its endpoints are chosen from the old and new cuts on their respective sides, so (8) applies.
* Otherwise a dropped endpoint holds at least one quarter of the total, including transfers due there. Keep that part alone. Suppose it is \(u\), with the new endpoint \(u+1\). The other case is reflected. Here \(u\) is the old centre, with mass \(q+o(1)\), and \(u+1\) has mass at least \(\delta-o(1)\). To see this, a rightmost leaf at the old cut would already give cumulative mass \(2q\), so could not be dropped to the right in one doubling. All pending amounts at \(u\) activate by \(1.1n\). Retain the surviving part there until \(1.1n\), then keep only its transfers to \(u+1\) from \(1.1n\) to \(1.8n\), and the fractions of those still there at \(2n\). A constant fraction survives. In fact the product of the retentions on any subinterval at either macroscopic site is the ratio of its endpoint weights, bounded below by a positive constant. At \(u\) from \(1.1n\) to \(1.8n\) that product tends to \(1.1/1.8\) by (4) and regular variation. The inward proportion is bounded below by (7), and all selected deliveries arrive before \(2n\).

Consequently there is at most a fixed multiplicative cost per changed doubling, depending on \(\delta\) but independent of \(N\). The sum of the \(\lambda_s\)'s over all arrivals in \(I\) through the comparison is bounded by \(\sum_{i\in I}\log(a_i(N^2)/a_i(N))=O_I(\log N)\) by telescoping, up to inconsequential endpoint shifts. Use \(\log(1-z)\ge-2z\) for \(0\le z\le1/2\) in (8). Starting with at least \(c'N^{-5/4}\), we retain at least \(c'N^{-5/4-C_{I,q}\delta-o(1)}\) at \(N^2\). The constant multiplying \(\delta\) is uniform for small fixed \(\delta\), and the other fixed factors over \(o(\log N)\) changes cost \(N^{-o(1)}\). Choose \(\delta\) small. This contradicts the upper bound \(N^{-2+o(1)}\). Only one stationary block remains.

## 4. Selection and exclusion of a limiting edge

The one-block stationary set is a chain of line segments. In a triple centred at \(c\) the shares are \(p,1/2,1/2-p\), with its two endpoints representing the neighbouring pair limits. The mean of the site index on the finite box is a strictly monotone coordinate on this chain. The limit set is connected by the vanishing step size. If it contained two points, there would be arbitrarily late traversals of an interior subsegment, lying to one side of its midpoint, in the direction away from the midpoint. One can take last and first passages of its two mean levels, since the actual vector is arbitrarily close to the chain.

On any such interval \([s,t]\), the two leaf counts \(A,B\) and the centre have shares bounded below, the centre has share \(1/2+o(1)\), and all other fixed sites have vanishing shares, uniformly as \(s\to\infty\). The centre gains a linear number of visits at every full doubling. Apply the local contraction [five.md, §2, (8)](five.md) to the five sites beginning at the left leaf and extending through the centre and the right leaf to two more sites, and then in reverse. In the notation there \(P\) is the centre, \(Q,R\) the two leaves, \(U,V\) the next two outward sites. The stated hypotheses are all local to this interval. The returns to either leaf from its outer neighbour thus cost \(o(\ell(t))\). Exchange the two clocks at the centre to obtain
\[
 \Delta[W(A)-W(B)]=o(\ell(t)).
\]
But \(W(A)-W(B)=\ell(n)(\log(A/B)+o(1))\) there, so the indicated traversal would increase its absolute value by at least a positive constant times \(\ell(t)\). This rules out two limit points. For a single interior limit apply the same estimate on a whole tail, sending \(t\to\infty\) and then \(s\to\infty\). It forces the two leaf shares to agree. The remaining pair alternative is impossible by the independent [edge-exclusion argument](../edge-late/exclusion.md). This proves the almost sure balanced profile. Its centre is unique because the unique site of limiting mass \(1/2\) identifies it.

## 5. The outer layers and total leakage

The [next-neighbour theorem](leakage.md) gives \(L_{c\pm2}\sim R(n)\) and (1) at \(d=2\). We prove (1) by induction with an upper bound for all fixed more distant sites. Put \(q_0=\log 2\). For \(d=2\) all sites of distance at least three have \(W(L_i)=o(W(n))\) by the same comparison as (16) of that proof, since both their neighbours are sublinear. Thus they are below every \(n/(\log n)^p\) eventually. Assume for fixed \(d\ge2\) that for each fixed \(|i-c|\ge d\),
\[
 L_i(n)\le n\exp[-(q_0-o(1))H(n)^{d-1}],
\]
with the corresponding lower bound with \(q_0+o(1)\) at distance exactly \(d\).

For a fixed site at distance at least \(d+1\) compare its clock (15) of [leakage.md](leakage.md) with the centre's over \([\lceil\sqrt n\rceil,n]\). The ratio of neighbouring weight sums is at most \(\exp[-(q_0-o(1))H(n)^{d-1}]\). At distance exactly \(d+1\) the inward neighbour gives the matching lower estimate. Indeed \(H(t)=H(n)+O(1)\) on this range and
\[
 \log\frac{w(t e^{-bH(t)^r})}{w(t)}
       =-(b+o(1))H(t)^r
\]
for fixed \(b>0,r\ge1\) by the stated weight equivalent and the mean value theorem. Rounding is harmless. The accumulated dyadic errors in (15) are bounded. The omitted initial potentials are at most \(W(\sqrt n+O(1))\), negligible relative to \(W(n)e^{-C H(n)^{d-1}}\) for every fixed \(C\), and the centre gains \((1+o(1))W(n)\). Hence the corresponding upper and boundary lower bounds hold for \(W(L_i(n))/W(n)\) with the same exponent. Since
\[
 \log\frac{W(n e^{-bH(n)^d})}{W(n)}
       =-(b+o(1))H(n)^{d-1},
\]
by \(W\sim\ell H\), monotone inversion proves the induction step. All the stated simultaneous assertions use only countably many sites and distances.

To sum over infinitely many sites, fix any layer \(d\) and take the two random geometric edge cutoffs from [positive.md](positive.md) farther out than \(d+1\) from the centre. Beyond either cutoff the total number of arrivals is bounded by a constant times the local time at the cutoff, by summing outward edge counts geometrically and using alternation. The finitely many sites between layer \(d\) and the cutoffs, and the cutoffs themselves, have total \(o(L_{c-d}+L_{c+d})\) by (1). The count of visits at distance at least \(d\) is therefore asymptotic to the sum of the two layer-\(d\) local times. Taking \(d=2\) yields \(2R(n)\). The [inverse-scale expansion](../extension/inversion.md) gives the canonical prefactor and a weight for which the ratio to that canonical asymptotic has liminf zero and limsup infinity.

## Verification scope

The proof uses Qin's recurrence theorem and the ordered clock lemma of Tarrès as stated by Basdevant, Schapira and Singh. The derivation above credits the pending comparison manuscripts at the points of use. The [rational jump tests](../edge-late/jump_check.py) check finite identities, including repeated indices, shifted starts and flat weight ranges. The mathematical conclusion requires expert review, in particular the two-path comparison, delayed transfer across cuts and the uniform tail estimates.
