# Next-neighbour growth on a balanced three-site core

Consider the vertex-reinforced nearest-neighbour walk and local times of PC-91704, with positive nondecreasing weights satisfying

    w(k) ~ k / ell(k),    ell(k) = exp(log k / loglog k).

Let W(x) be the linear interpolation of sum_{1 <= k < x} 1/w(k). On an event of probability one, the following conclusion holds simultaneously for every integer c. If the empirical occupation fractions at c-1,c,c+1 tend to 1/4,1/2,1/4, respectively, then, for each sign,

    L_{c±2}(n) = n/(log n)^(log 2+o(1)).                          (0)

In fact, the local clock argument in §3 of [#18689](https://github.com/OpenRSI-Foundation/physics-commons/issues/18689) implies L_{c±3}(n)=o(n/(log n)^r) for every r>0 on a balanced-triple path. We reproduce the local argument below. Consequently,

    W(L_{c±2}(n)) = (1/2) W(n/2) + o(ell(n)).                    (1)

Consequently, with R(n) the inverse of W at W(n/2)/2,

    L_{c±2}(n) / R(n) -> 1.                                      (2)

For the canonical weight w(k)=k/ell(k) for sufficiently large k,

    L_{c±2}(n) ~ n / [4 (log n)^(log 2)].                        (3)

These statements require only the balanced-triple profile. The derivation of (1)–(3) uses the local clock method of [#18689, §3](https://github.com/OpenRSI-Foundation/physics-commons/issues/18689) independently of its proposed global classification. [#18611](https://github.com/OpenRSI-Foundation/physics-commons/issues/18611) gave a lower leakage bound and a sufficient five-site hypothesis. The separate [main proof](core.md) derives almost sure balance using [edge exclusion](../edge-late/exclusion.md). The [inverse-scale calculation](../extension/inversion.md) supplies an admissible example where the ratio of either distance-two local time to n/[4(log n)^(log 2)] has liminf zero and limsup infinity.

## Clock and summation facts

Write L_i=1+number of visits to i, and omit irrelevant finite initial and final corrections. At each fixed site i, the difference between the two outgoing sums of 1/w(L_destination) is a martingale with almost surely finite limit. Its squared increments sum to at most 2 sum_k 1/w(k)^2. The latter series converges. This holds simultaneously at all sites. Denote ell(n) by a(n) and loglog n by H(n).

We use the following bounds for every fixed p>0 and fixed c>0. If E(n) is nondecreasing and o(n), then

    sum_{t<=n} (E(t)-E(t-1))/w(max(1,floor(ct))) = o(W(n)).      (4)

If E(n)=O(n/(log n)^p), the same sum is

    O(a(n) H(n)/(log n)^p).                                      (5)

The finite initial range is absorbed into the bounds. Partition time into dyadic blocks. The contribution of [u,2u] is bounded by E(2u)/w(floor(cu)), and w(cu)~cu/a(u). For (4), coefficients E(2u)/u tend to zero. For (5), bound the sum by a constant times sum_j a(2^j)/j^p. With h(v)=v/log v, its comparison integral is integral^log(n) exp(h(v)) v^(-p) dv, which is O(a(n) H(n)/(log n)^p), by differentiation. The case p=0 gives W(n)~a(n)H(n). Thus (4) follows from the same summation and the vanishing coefficients.

We also use a signed version. If D(n)=O(n H(n)/(log n)^p), and a nondecreasing integer process Z(n) satisfies Z(n)~cn with c>0, then

    sum_{t<=n} [D(t)-D(t-1)] / w(Z(t-1)) = o(a(n)).              (6)

Indeed summation by parts and monotonicity of w bound the absolute value by a constant plus |D(n)|/w(Z(n)) and, on each dyadic block [u,2u], sup |D| times the decrease of 1/w(Z). The decrease is at most 1/w(Z(u))=O(a(u)/u). Consequently the total is O(a(n) H(n)^2/(log n)^p)=o(a(n)), using the preceding dyadic estimate. The same proof with D=o(n) gives o(W(n)). No monotonicity of D is required.

## Local clock lemma and distance-three bound

We reproduce the local argument of #18689 §3. Fix any finite box, including the neighbours of the sites to be estimated, and let a_i(t)=w(L_i(t)). For the application to the balanced profile, translate its centre to 0 and use L_0(n)~n/2. More generally (14a)–(15) require only that at each large n some site of a fixed finite set has at least a fixed positive fraction of n visits. All fixed sites in the box satisfy

    L_i(n) = n^{1-o(1)}.                                        (14a)

For the proof, the outgoing clock from i to a neighbour j differs by a bounded convergent martingale from the sum, over departures from i, of 1/(a_{i-1}+a_{i+1}). Its square-summability follows from the uncentered clock increments. Since the latter clock contributes to W(L_j),

    W(L_j(n)) >= L_i(n)/(2 w(n+2)) - O(1).                       (14b)

Here O(1) may depend on i,j and the sample path. Starting with a linear share, apply this to consecutive neighbours. More explicitly, with H=loglog n, a lower bound L_i>=n exp(-A H^d), for fixed A and d>=1, makes the right side at least a constant times ell(n) exp(-A H^d). By W(x)~ell(x)loglog x, taking a sufficiently large fixed B gives W(n exp(-B H^(d+1))) strictly smaller. Monotonicity then yields L_j>=n exp(-B H^(d+1)). The linear share is enough to start with d=1. Iteration over a bounded number of steps proves (14a).

On a dyadic window [u,2u], set

    T_i = sum_{t:X_t=i} 1/[a_i(t)(a_{i-1}(t)+a_{i+1}(t))],
    G_ij = sum_{t:X_t=i,X_{t+1}=j} 1/[a_i(t)a_j(t)].

The conditional compensator of G_ij is T_i. Stop a window if any relevant weight drops below u^(1-delta). Before stopping, each martingale increment is O(u^(-2+2delta)), and there are at most 2u+1 increments. Azuma's inequality and the maximal inequality, followed by Borel–Cantelli over dyadic u and a countable sequence delta down to zero, give uniformly on every subinterval [s,t] of the window

    Delta G_ij - Delta T_i = O(u^(-3/2+o(1))).                   (14c)

The stopping is eventually inactive by (14a) and regular variation of w. The traversals i->j and j->i alternate, while 1/(a_i a_j) is nonincreasing, so their sums differ on any subinterval by at most O(u^(-2+o(1))). Hence the increments of all T_i in the fixed box agree up to O(u^(-3/2+o(1))) by chaining adjacent edges. Write T for T_0.

For an arrival j->i, the contribution to W(L_i) is a_j times the corresponding increment of G_ji. Summation by parts replaces each G_ji by T at a cost at most a constant times max a_j times the uniform error above. Since max a_j<=w(2u+2)=u^(1+o(1)), this gives, uniformly on subintervals,

    W(L_i(t))-W(L_i(s))
      = integral_[s,t] (a_{i-1}+a_{i+1}) dT + O(u^(-1/2+o(1))). (15)

This is the local common-clock estimate underlying #18689 §3. For i=0 and i=3, the balanced-triple profile gives uniformly for t in [u,2u]

    (a_2(t)+a_4(t))/(a_{-1}(t)+a_1(t)) -> 0.

This uses L_2,L_4=o(t), L_{±1}~t/4 and monotonicity plus regular variation of w. By (15), the growth of W(L_3) on [u,2u] is at most o(1) times the growth of W(L_0) on that window, plus O(u^{-1/2+o(1)}). Summing dyadic windows, the accumulated errors are bounded and the vanishing coefficients yield

    W(L_3(n)) = o(W(L_0(n))) = o(W(n)).                           (16)

For a final partial window use (15) on that subinterval. Finally (10) shows that if L_3(n) were at least n/(log n)^r infinitely often for any fixed r>0, the ratio in (16) would have positive limsup, a contradiction. Reflection gives the same result for L_{-3}. This proves the stated distance-three bound using the local clock method of #18689 §3.

## Proof

Translate c to 0. Let A=L_1, B=L_{-1}, Z=L_0, C=L_2 and C'=L_{-2}. By assumption A,B~n/4, Z~n/2 and C,C'=o(n). Let Q be the number of arrivals to 0 from 1. Nearest-neighbour edge crossing counts differ by at most one in the two directions. The number of arrivals to 1 from 2 is at most C+O(1), and the reflected statement holds. Therefore

    Q - Z/2 = (A-B)/2 + O(C+C'+1).                               (7)

This is a signed bound, with absolute value on the error. First it gives Q-Z/2=o(n). Since the pre-arrival local time at 0 increases by one on every arrival, the outgoing clock 1->0 equals

    sum dQ/w(Z before arrival) = (1/2)W(Z) + o(W(n)),             (8)

by the signed form of (6) with D=o(n). The clock 1->2 differs from this by a bounded convergent martingale. Let E be the number of departures 2->3. Since L_3=o(n) and L_1~n/4, regular variation implies that the conditional probability of choosing 3 at a departure from 2 tends to zero. The strong law for bounded martingale differences, indexed by departures from 2, gives E=o(C) whenever C tends to infinity. The clock 1->2 diverges by (8), so W(C) and C tend to infinity. Each 3->2 return corresponds to a previous departure 2->3, and L_2 is constant between that departure and return. Summation by parts, using E=o(C) and monotonicity of 1/w, therefore shows that the 3->2 contribution to W(C) is o(W(C)). Since W(C)<=W(n+O(1)),

    W(C) = (1/2)W(Z) + o(W(n)) = (1/2+o(1))W(n).                (9)

The reflected statement holds for C'. For every fixed alpha>0,

    W(n/(log n)^alpha) / W(n) -> exp(-alpha).                    (10)

This follows from W(x)~ell(x) loglog x and expansion of log ell. Monotonicity in (9) and (10) yields

    C(n), C'(n) = n/(log n)^(log 2 + o(1)).                     (11)

In particular, for any fixed 0<p<log 2, both are O(n/(log n)^p).

Next compare the two outgoing clocks at 0. The arrivals at 1 and -1 from 0 give their respective inverse-weight potentials, apart from arrivals from ±2. The latter are bounded by (5), using the visit counts C,C' and the linear lower bounds on A,B. Thus

    |W(A)-W(B)| = O(a(n)H(n)/(log n)^p).                         (12)

Because A,B~n/4 and w is nondecreasing, the potential difference is bounded below by |A-B|/w(max(A,B)). Since w(max(A,B))=O(n/a(n)),

    |A-B| = O(n H(n)/(log n)^p).                                 (13)

Combining (7), (11), and (13) gives the same bound for D=Q-Z/2. Equation (6) upgrades (8) to (1/2)W(Z)+o(a(n)). It remains to control the clock contributed by returns from 3.

At each departure from 2, the inverse-weight cost 1/w(L_2) of a subsequent return from 3 has a bounded-increment martingale difference relative to its conditional expectation. The sum of the squared increments is at most sum_k 1/w(k)^2, so the total martingale error converges. The distance-three bound and regular variation imply that the conditional probability of departure 2->3 is O((log t)^(-r+epsilon)) for every epsilon>0. By (11), for each epsilon>0, C(t) lies between t/(log t)^(log 2+epsilon) and t/(log t)^(log 2-epsilon) eventually. On a dyadic block [u,2u], the sum of 1/w(C) over departures from 2 is at most C(2u)/w(C(u)), which is O(a(u)(log u)^(2epsilon)). Thus the expected weighted return costs on the block are O(a(u)/(log u)^(r-3epsilon)). Choosing 3epsilon<r, (5)'s dyadic estimate shows that their total is o(a(n)). The martingale error is bounded, and one unfinished excursion contributes at most one bounded term. Hence the 3->2 contribution is o(a(n)). Finally Z~n/2 and regular variation imply W(Z)-W(n/2)=o(a(n)), proving (1). Reflection gives the other sign.

For (2), (10) also implies R(n)=n/(log n)^(log 2+o(1)), and therefore ell(R(n))/ell(n)->1/2. For each fixed d>0, regular variation gives

    W(d R(n))-W(R(n)) ~ ell(R(n)) log d.

Here d=1 means the difference is identically zero. If L_2/R failed to converge to one, monotonicity and this formula with fixed d above or below one would contradict (1). The same applies on the left. The canonical constant and nonuniversal example then follow from [inversion.md](../extension/inversion.md).

The exact finite-path check in [leakage_check.py](leakage_check.py) tests the accounting identities and martingale centering. It does not establish the asymptotic bounds or replace expert review.
