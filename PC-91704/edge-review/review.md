# Independent review of the sublinear-centre lemma

## Verdict

The argument is valid almost surely under the stated full-trajectory hypotheses `F(n)=o(n)` and `m(n)=o(n)`, subject to the standard martingale convergence lemma proved below. It implies that the fraction of steps across one of the two fixed edges `{-2,-1}`, `{1,2}` tends to one. The evidence supplied here does not establish that either hypothesis holds. The published logarithmic-rate hypothesis is not used.

The proposed clock and logarithmic equalities require the initial-local-time terms, martingale errors, and endpoint terms discussed below. In particular, the weighted count at departures from 1 has compensator `w(m)/(m*(w(m)+w(C)))`, not `1/A` exactly. The latter is only an asymptotic equivalent in a fixed interior band.

## Setup and finite identities

The local official question defines `L_n(j)=1+# {0<=k<=n : X_k=j}` and the transition weights used here. We use the clocks and `W` of pinned 18611 §§1,3. Translation can place the original starting point anywhere. All clock errors below depend on the sample path but are finite, simultaneously for the finitely many involved edges.

Crossing alternation and the outside count give `C=A+o(n)` and `D=B+o(n)`. For example, arrivals to 1 are paired with departures from 1 up to an endpoint. Departures to 0 number at most `m+O(1)`, arrivals to 2 pair with departures from 2 up to an endpoint, and departures from 2 to 3 cost outside visits. Local-time initial offsets are bounded. Parity gives `A+B=n/2+o(n)` and `m+C+D=n/2+o(n)`.

Put `E_1=Y_{1,0}-Y_{1,2}` and `E_{-1}=Y_{-1,0}-Y_{-1,-2}`. With all clocks starting at time zero, the exact identity is

`W(C)-W(m)=Y_{3,2}-Y_{-1,0}-E_1+W(C_0)-W(m_0)`,

and the mirror identity holds for D. The outgoing-clock martingales converge, so both E terms are uniformly bounded. Therefore, with `Q=max(0,Y_{3,2}-Y_{-1,0},Y_{-3,-2}-Y_{1,0})`,

`Q = max(W(m),W(C),W(D))-W(m)+O(1)`.

For all sufficiently large k, a term that increases Q has its outer target local time at least `c k`, for a deterministic small positive c. Indeed `max(C,D)>=k/5` eventually, `m=o(k)`, and the difference `W(k/5)-W(c k)` diverges for `c<1/5`; the bounded clock errors then prevent a smaller outer count or m from winning. If a positive maximum is newly created, the same comparison applies. An increase of Q is bounded by the increase of the corresponding incoming clock from site 3 or -3, whose preceding step is an outside visit. This gives `Q(n)<=O(1)+sum_{k<=n} O(Delta F(k)/w(c k))=o(W(n))`. Endpoint and floor shifts are harmless. For the last estimate, use the monotonicity of `1/w` and summation by parts with `F(k)=o(k)`.

As `max(C,D)` lies between fixed multiples of n, `W(max(C,D))~W(n)` by pinned (3). Thus `W(m)~W(n)`. For every fixed b>0, pinned (3) yields eventually `m>n/(log n)^b`. Consequently `log(n/m)=o(log log n)`, so `ell(m)/ell(n)->1`, and the given asymptotic for w gives `w(m)/w(n)~m/n`. This also proves `m->infinity`. No rate of convergence in `w(k)~k/ell(k)` is needed.

## Weighted crossing and martingale estimates

Fix an interior band `eta<=r=A/(A+B)<=1-eta` and consider an arbitrary interval `[s,t]` that stays in it, with s tending to infinity. Then `A,B,C,D` are uniformly comparable to time and the preceding estimates hold uniformly on the interval. In particular, `w(A)/(w(A)+w(B))=r+o_s(1)` and `w(m)/(w(m)+w(C))=(1+o_s(1))*m/A`, with a similar formula on the left. Uniformity follows by taking the supremum over all times at least s, and the regular variation is uniform on compact positive ratios. Here we used `C/A->1`, `m/A->0`, and `ell(m)/ell(A)->1`.

For either edge from 0, the signed sum of `1/m_k` over departures and reverse arrivals differs by at most `1/m_s`. Crossings alternate and their successive weights are nonincreasing. For either directed count, subtract the predictable compensator. The resulting weighted martingale converges almost surely, so its increment on every interval starting at or after s is `o_s(1)` uniformly in t. For departures from 0, the sum of squared actual weights is bounded deterministically by `sum_j 1/j^2`. For arrivals at 0 from a fixed neighbour, each pre-arrival level of m occurs at most once, so the same bound holds. The expected total predictable quadratic variation is at most the expected total squared actual weights, by conditional variance. It is therefore finite, and the martingale converges in L2 and almost surely.

The total `1/m` weight of departures from 0 on `[s,t]` is `Delta log m+O(1/m_s)`, with endpoint terms. Likewise the total `1/A` weight of departures from 1 is `Delta log A+O(1/A_s)`. Combining these facts with the compensators and crossing alternation gives, uniformly over all such intervals,

`Delta log A = sum_{k=s}^{t-1} r_k Delta log m_k + e_A(s,t)`,

`Delta log B = sum_{k=s}^{t-1} (1-r_k) Delta log m_k + e_B(s,t)`,

where `|e_A|+|e_B| <= epsilon_s*(1+Delta log m+Delta log A+Delta log B)` for a random `epsilon_s->0`. The precise placement of r at arrivals or departures changes the sum by `o_s(1)` times the nonnegative log increments, plus endpoint terms. This uniform additive term is essential when the interval is short.

## Selection of an edge

Adding the two equations gives `Delta log A+Delta log B=(1+o_s(1))*Delta log m+o_s(1)` uniformly on interior-band intervals. On a band `1/2+delta<=r<=1-eta`, subtraction gives `Delta log(A/B)>=2 delta Delta log m-o_s(1)*(1+Delta log m)`. Hence an inward crossing between two fixed levels on that side is impossible at sufficiently late times. The reflected argument works below 1/2. Since the increments of r tend to zero, two distinct subsequential limits would force infinitely many such inward crossings on one side of 1/2. Thus r converges.

If the limit were interior, take s fixed and sufficiently late and let t tend to infinity. The sum equation implies `(1-o_s(1))*(log A_t+log B_t) <= (1+o_s(1))*log m_t+O_s(1)`. Both A and B are of order t, while m<=t+2, a contradiction. Therefore `r->0` or `r->1`. If `r->1`, then `B=o(n)`, `D=o(n)`, `m=o(n)`, and F=o(n). Alternation across `{1,2}` shows that all but o(n) steps cross that fixed edge. The other limit is symmetric.

## Scope of computational audit

`check.py` enumerates finite nearest-neighbour paths, translated centres, and three positive nondecreasing rational weight sequences. It checks the exact initial-time clock identity and every subinterval of each path for the signed weighted-crossing bound, using exact fractions. The sequences are finite-path probes and are not examples of the target asymptotic class. This computation does not test the asymptotic martingale lemma or prove the theorem.
