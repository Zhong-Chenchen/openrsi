# An occupation profile under a near-linear excursion bound

Consider the walk and weights in PC-91704. Let V_n(y) count visits through n, let B_n(x) count visits outside {x-1,x,x+1}, and put A(n)=n/w(n).

**Theorem.** With probability one, simultaneously for all x in Z, if B_n(x)=o(n/log log n), then the fractions of visits to x-1,x,x+1 converge respectively to 1/4,1/2,1/4. This includes B_n=O(n/(log n)^c) for any c>0. We do not establish this hypothesis for any x.

## Preparations

Define F(m)=sum_{k=1}^m 1/w(k), with F(0)=0. Since w is regularly varying of index one, for fixed a,b>0,

    (F(floor(an))-F(floor(bn)))/A(n) -> log(a/b).                  (1)

Indeed, 1/w(k) is uniformly asymptotic to (n/w(n))/k on compact multiples of n, and a Riemann sum applies. Also, with h(u)=u/log u,

    A(n) ~ exp(h(log n)),     F(n) ~ A(n)/h'(log n) ~ A(n) log log n.  (2)

The last formula follows by comparison with the integral of exp(h(u)) and l'Hopital's rule. The nondecreasing weight allows sum-integral comparison. In particular sum 1/w(k)^2 is finite.

For fixed x put l=x-1 and r=x+1. At a departure from x, assign +1/w(L_t(r)) if the destination is r, and -1/w(L_t(l)) if it is l. Else assign zero. Its conditional mean is zero, and the pathwise sum of squared increments is bounded by 2 sum 1/w(k)^2. Therefore the resulting martingale M_n converges almost surely. Define H(m)=sum_{k=1}^{m-1}1/w(k) for m>=1. Then H(L_{t+1}(y))-H(L_t(y)) equals 1/w(L_t(y)) on an arrival at y. Thus

    H(L_n(r))-H(L_n(l))
      = H(L_s(r))-H(L_s(l)) + M_n-M_s + E_r(s,n)-E_l(s,n), (3)

where E_r and E_l are the nonnegative inverse-weight sums over arrivals at r from x+2 and at l from x-2. The estimates in (1) remain valid for H(L_n(y)), since L_n(y)=1+V_n(y) and H(L_n(y))=F(V_n(y)).

Nearest-neighbor counting gives

    |V_n(x)-V_n(l)-V_n(r)| <= B_n(x)+2.                         (4)

This follows by comparing arrivals at and departures from x and counting the arrivals at l or r from outside the triple. Therefore B_n=o(n) implies V_n(x)/n->1/2 and (V_n(l)+V_n(r))/n->1/2.

## A weighted excursion estimate

Suppose B_n=o(n/log log n). For every fixed c>0,

    sum_{t=1}^n (B_t-B_{t-1})/w(max(1,floor(c t))) = o(A(n)).    (5)

To prove this, choose epsilon>0 and T such that B_t <= epsilon t/log log t for t>=T. Partition times into dyadic blocks [2^j,2^(j+1)). By monotonicity, their contribution is at most a constant times

    epsilon sum_{j<=log_2 n} A(2^j)/log j + O_T(1).

The constant also depends on c, because w(c 2^j)/w(2^j)->c. The sum is O(A(n)). Indeed, put u=j log 2. It is bounded by a constant times the integral of exp(h(u))/log u du, plus bounded initial terms. Since h'(u)=(log u-1)/(log u)^2 ~ 1/log u, this integral is asymptotic to exp(h(u)). The comparison also uses A(2n)/A(n)->1. As epsilon is arbitrary, (5) follows. An excursion may contribute its arrival to an endpoint one time step after a visit outside, which changes the bound only by a fixed time shift.

## Endpoint balance

We show that the positive part of H(L_n(r))-H(L_n(l)) is o(A(n)); the negative part follows symmetrically. If r has no more visits than l at time n, this is immediate. Otherwise let s be the most recent time <=n at which V_s(r)<=V_s(l), taking s=0 if no such time exists. A single step changes the difference of their counts by at most one, so the initial difference at s is bounded by a deterministic constant.

For every t>s through n, r has at least as many visits as l. By (4) and B_t=o(t), V_t(r)>=ct for a fixed c>0 and all sufficiently large t. On an arrival to r from x+2 during this interval, its pre-arrival local time is at least c't for some c'>0, after ignoring finitely many times. Each such arrival follows a visit outside the triple, so (5) bounds its total inverse-weight contribution by o(A(n)), uniformly over the choice of s. In (3), discard the nonpositive term -E_l(s,n). Since M converges, its increments are uniformly bounded. Consequently

    [H(L_n(r))-H(L_n(l))]_+ = o(A(n)).

Interchanging l and r proves the absolute difference is o(A(n)). By (4), any subsequential limits a,b of V_n(l)/n and V_n(r)/n satisfy a+b=1/2. If both are positive, (1) forces a=b. If a=0 and b=1/2, monotonicity and (1), applied with arbitrary fixed positive epsilon, contradict the o(A(n)) bound. The other endpoint is symmetric. This proves the theorem for fixed x, and countability gives simultaneous validity.

## Reduction from arbitrary triples and limitations

If any fixed set S of three sites has n+1-o(n) visits, then some fixed consecutive triple does too. If S is disconnected, each isolated point receives at most B_n(S)+1 visits because each of its visits follows an outside visit except possibly the initial visit. The remaining adjacent pair therefore carries n+1-o(n) visits, and is contained in a consecutive triple.

The present theorem needs a rate on visits outside that consecutive triple, and it does not prove the existence of a concentrated triple. Even B_n=o(n) alone does not make the bound (5) follow from this argument; the dyadic sum can contain about log log n effective scales. The theorem is a conditional profile, not a proof of the original existence conjecture or of the unqualified implication B_n=o(n) => endpoint balance.

## Sources and overlap

Basdevant, Schapira and Singh, *Localization of a vertex reinforced random walk on Z with sub-linear weight*, https://doi.org/10.1007/s00440-013-0502-3, p. 79, state the three-site concentration conjecture. Shuo Qin, *Recurrence of vertex-reinforced random walk on Z*, https://arxiv.org/abs/2612.44698v1, Theorem 1.1 and the discussion on p. 4, prove recurrence for this weight and repeat the occupation conjecture. Both texts were opened and read. Their stated results do not contain the conditional profile theorem above; this limited comparison does not establish novelty against all literature.
