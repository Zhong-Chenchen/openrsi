# Positive probability of a balanced three-site core and eventual one-sided barriers

Consider the PC-91704 walk, with positive nondecreasing w(k)~k/ell(k), where ell(x)=exp(log x/loglog x), and L_i(n)=1 plus the number of visits to i through n. The following uses Qin's recurrence theorem as cited in the pinned proof of [#18689](https://github.com/OpenRSI-Foundation/physics-commons/issues/18689). All other probabilistic ingredients are stated below.

**Theorem.** The limiting occupation law (1/4,1/2,1/4) on (-1,0,1) has strictly positive probability. Also, almost surely there exist finite random integers J_+>0 and J_-<0 such that, simultaneously at every time n,

    N_n(j+1,j+2) <= N_n(j,j+1)/2       for all j>=J_+,             (1)
    N_n(j-1,j-2) <= N_n(j,j-1)/2       for all j<=J_-,

where N_n(a,b) counts directed crossings a->b through time n. The indices J_+,J_- may depend on the entire trajectory.

The proof adapts Denis Titov's one-sided barrier in #18689 §2, including its deep-edge estimates. The positive balanced-profile event and the simultaneous two-sided prefix below are the present deductions. The proof does not use that submission's claimed global classification. For the balanced profile it invokes the independently stated conditional profile theorem in [proof.md](proof.md). The finite-prefix probabilities below are positive but are not optimized.

## 1. Clocks and a summation bound

Let W(m)=sum_{1<=k<m}1/w(k), extended linearly. As in #18689 §1,

    W(x) ~ ell(x) loglog x,
    W(x/(log x)^a)/W(x) -> exp(-a),
    [W(cx)-W(x)]/ell(x) -> log c                                (2)

for fixed a,c>0. Also sum_k 1/w(k)^2<infinity. For each vertex, let Y_+ and Y_- be the cumulative sums of 1/w(L_destination) on its two outgoing directions. Their difference is a martingale. Its future expected quadratic variation, conditional on any stopping time, is bounded by the deterministic constant 2 sum_k 1/w(k)^2. Thus the probability that its future absolute maximum exceeds D is O(D^-2), uniformly in the past. Each directed clock minus its compensator has the same property, up to a constant. The compensators of the two clocks at one vertex coincide.

Put B(x)=x/(log x)^a with a=1/10, for all sufficiently large x. B is increasing eventually. If at a given input count m the number of returns from the next outer site is at most B(m), then the inverse-weight sum of those returns, measured at the inner destination, is o(ell(m)), uniformly for m>=K as K->infinity. Indeed partition the input into dyadic blocks [u,2u]. The inner destination has count at least u on such a block, while the number of charged returns is at most B(2u). The cost is O(ell(u)/(log u)^a). The total over all blocks up to m is O(ell(m)loglog(m)/(log m)^a)+O(1), using (2) or comparison with the integral of exp(v/log v)v^-a. This is o(ell(m)). The bounded initial term and all constants can be taken uniformly for m>=K. Initial counts only decrease the inverse-weight costs.

## 2. A deep-edge barrier estimate

The following is the quantitative deep-edge part of #18689 §2, reproduced for a half-line. After a finite stopping time, suppose the sites at distance at least two from the boundary are fresh. Let e_i count outward traversals of edge i->i+1, i>=0, relative to the boundary. Assume e_0>=K, e_i=0 for i>=1 at the start. Write T_i=2^i T. Stop at the first failure of

    e_1 <= B(e_0),       e_i <= e_{i-1}/T_i  (i>=2),             (3)

or of any additional boundary condition which is checked at the same time. Choose K so B(x)<=x/T_1 for x>=K. Uniformly over the state on the other side of the boundary and over the prefix satisfying these conditions, the probability that the first failure is one of the inequalities in (3) with i>=2 tends to zero as T->infinity. The estimate holds even if an additional stopping rule stops the process earlier.

For completeness, here is the clock calculation. For integer t>=1,

    sum_{j=1}^m 1/w(tj) <= W(tm+1)/t.                            (4)

It follows by grouping the inverse weights into blocks of size t. On a return from i+2 to i+1, the j-th such return occurs after at least T_{i+1}j arrivals to i+1 from i, up to bounded indexing corrections. Hence, through the first violation, its clock is at most W(e_i+1)/T_{i+1}. Since i+1 was fresh, the outgoing clock Y_{i,i+1} at the first violation of e_i<=e_{i-1}/T_i satisfies

    Y_{i,i+1} >= (1-1/T_{i+1}) W(e_i+1) - O(1).                 (5)

The finite indexing corrections in (4)–(5) are harmless for the large T bounds below. Also, for i>=2, the j-th step i->i-1 has destination count at least T_{i-1}j up to a bounded correction. This uses e_1<=e_0/T_1 when i=2. Thus its total clock through input m=e_{i-1} is at most a constant multiple of W(m+1)/T_{i-1}.

If the first outward step at i occurs while m<=T_i^2, equality of the expected outgoing clocks, stopping also at that step or the input threshold, gives probability at most C w(1) W(T_i^2+1)/T_{i-1}. The first outward clock increment is exactly 1/w(1), because i+1 is fresh. If instead a first violation occurs at m>T_i^2, then e_i>m/T_i>T_i. Potter bounds for the slowly varying W give W(m+1)<=C T_i^(1/2) W(e_i+1), uniformly in i and such m. For large T, (5) and the inward-clock bound then require the absolute outgoing-clock martingale at i to exceed c W(T_i), with constants independent of i and T. The conditional maximal inequality bounds this probability by C/W(T_i)^2. Both sums

    sum_{i>=2} W(T_i^2+1)/T_{i-1},     sum_{i>=2} 1/W(T_i)^2

converge and tend to zero as T->infinity. This follows from W(x)=x^{o(1)} and W(2^k) growing faster than any fixed power of k. A union bound proves the claim. No independence between distinct vertices or the two half-lines is used.

## 3. Positive probability for two simultaneous barriers

Fix T large enough that the combined deep-edge failure probabilities on the two sides are below 1/4. Fix D so that the probability that any of the three post-prefix outgoing-clock differences at -1,0,1 exceeds D is below 1/4, uniformly in the prefix. Finally choose K sufficiently large for all estimates below, and B(x)<=x/T_1 for x>=K.

Starting at 0, prescribe a finite sequence of K excursions 0->1->0 and K excursions 0->-1->0, for example alternating directions. Each specified step has strictly positive conditional probability, so this prefix has strictly positive probability. At its end L_1=L_-1=K+1, no site beyond ±1 has been visited, and there have been K outward crossings of each central edge.

For each sign, let E_0^± be the total number of 0->±1 crossings, including the prefix, and E_i^± the total number of outward crossings from ±i to ±(i+1), i>=1. Stop at the first failure of

    E_0^+/2 <= E_0^- <= 2E_0^+,
    E_1^± <= B(E_0^±),     E_i^± <= E_{i-1}^±/T_i  (i>=2).     (6)

The prefix satisfies (6). Until the first failure, including its triggering step where relevant, the inverse-weight arrival sum from ±2 to ±1 is o(ell(E_0^±)), uniformly as K->infinity, by §1. Since both ±1 had the same initial weight at the end of the prefix, the difference between the post-prefix 0->1 and 0->-1 clocks is

    W(E_0^+ + O(1)) - W(E_0^- + O(1))
         + o(ell(E_0^+)) + o(ell(E_0^-)).                        (7)

To justify the argument of W in (7), replacing the true leaf count by E_0+1 removes at most B(E_0) extra arrivals from the next site, costing at most B(E_0)/w(E_0)=o(ell(E_0)). Their actual clock costs were estimated separately in §1. At a first violation of the central ratio, E_0^+ and E_0^- differ by a factor 2+o(1), and the absolute value of the main term is (log 2+o(1))ell(max(E_0^+,E_0^-)), by (2). For sufficiently large K, this exceeds D. Therefore a first failure of the central ratio is impossible on the event that the center clock difference stays bounded by D.

At a first failure of E_1^+<=B(E_0^+), (5), applied at i=1, gives the outward 1->2 clock at least

    (1-1/T_2) W(B(E_0^+)+O(1)).

At the j-th return 1->0, the center has received at least j+floor(j/2)-O(1) visits, because the central ratio held until the triggering step. Consequently the inward 1->0 clock is at most (2/3+o(1))W(E_0^+)+O(1); the O(1) and o(1) bounds are uniform as K->infinity. The ratio in (2) makes the outward lower bound asymptotic to (1-1/T_2)e^-a W(E_0^+). Since e^-1/10>2/3, our choice of large T leaves a strict margin. For sufficiently large K, the required difference exceeds D. Reflection treats the negative side. Thus, on the event that the three clock differences stay below D and no deep-edge failure occurs, no first failure of (6) is possible. The union bound gives conditional probability at least 1/2 after the prefix, and hence (6) forever has strictly positive probability.

At any time, directed crossings of a fixed edge in opposite directions differ by at most one. Therefore visits outside {-1,0,1} are at most a fixed multiple of sum_{i>=1}(E_i^++E_i^-), plus a constant. The product bounds in (6) make this sum O(B(E_0^+)+B(E_0^-))=O(n/(log n)^a). This includes an unfinished excursion, because every edge traversed in it is included in the directed counts. Consequently the exterior count is o(n/loglog n). The theorem in [proof.md](proof.md), applied at center 0, yields the balanced limiting profile. This proves the first assertion.

## 4. From a one-sided barrier to eventual geometric edge bounds

At the first hit of a fresh positive integer b, translate b to 0. All positive sites on that translated half-line are fresh. Let e_i be the subsequent outward crossing counts and l the subsequent number of 0->-1 steps. By recurrence, every required finite excursion returns almost surely. Require the first K departures from 0 to go left, and require immediate return from 1 on the first K visits to 1. The former choices have conditional probability at least 1/2 each because the left neighbor has weight at least that of the fresh right neighbor. At the first K visits to 1, the choice of immediate return has probability at least 1/2 because 0 has weight at least that of the fresh site 2. The prefix therefore has conditional probability at least 4^-K, uniformly in the state to the left. It ends with e_0=K, l>=K and e_i=0 for i>=1.

Use the deep-edge estimate of §2 and impose

    l>=e_0/2,    e_1<=B(e_0),    e_i<=e_{i-1}/T_i  (i>=2).      (8)

The proof of no first failure is the same as in #18689 §2. In detail, after the prefix the 0->1 clock is at least W(e_0+1)-W(K+1)-o(ell(e_0)), and the 0->-1 clock is at most W(l+1)-W(K+1), because the destination on the left may already have additional visits. At the first failure of l>=e_0/2, their difference exceeds D for K large, by (2). At the first failure of e_1<=B(e_0), the 1->2 clock is at least (1-1/T_2)W(B(e_0)+O(1)), while the 1->0 clock is at most (2/3+o(1))W(e_0)+O(1), since the center has at least j+floor(j/2)-O(1) visits at its j-th return from 1. These inequalities contradict a D-bound on the two relevant clock differences. Deep-edge failures have probability as small as desired by §2. Choosing T,D,K in that order gives a fixed p>0 such that, conditional on every fresh positive record, (8) holds forever with probability at least p.

Let A_+ be the event that such a one-sided barrier occurs at some positive record. For the first hitting times tau_m of m=1,2,..., recurrence gives tau_m<infinity and tau_m->infinity almost surely. The previous paragraph shows P(A_+ | F_{tau_m})>=p. The increasing sigma-fields F_{tau_m} generate the full path sigma-field, so conditional martingale convergence gives P(A_+ | F_{tau_m})->1_{A_+} almost surely. Hence P(A_+)=1. On A_+, take b at a successful record and put J_+=b+1. Every edge to its right was fresh before tau_b, so its full-history directed crossing count equals the count after tau_b. Since T_i>=2, (8) yields (1) for all j>=J_+ and all times n, including n<tau_b when those counts vanish. Reflection yields J_- almost surely. The intersection of the two almost-sure events proves the second assertion.
