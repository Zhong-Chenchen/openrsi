# A conditional occupation profile for PC-91704

Let w be any positive nondecreasing sequence on the positive integers with

    w(k) ~ k exp(-log k / log log k).

Let X be the nearest-neighbor VRRW of PC-91704, V_n(y) = sum_{t=0}^n 1_{X_t=y}, and put

    A(n) = n / w(n),       F(m) = sum_{k=1}^m 1/w(k),       F(0) = 0.

## Theorem

Almost surely, simultaneously for every x in Z, the following implication holds. If

    B_n(x) = sum_{t=0}^n 1_{X_t not in {x-1,x,x+1}} = o(n)
    and F(B_n(x)+1) = o(A(n)),

then

    V_n(x-1)/(n+1) -> 1/4,
    V_n(x)/(n+1)   -> 1/2,
    V_n(x+1)/(n+1) -> 1/4.

In particular, the second hypothesis holds if B_n(x) = O(n^(1-d)) for some d>0. It also holds under the weaker bound B_n(x) = O(n exp(-c log log n log log log n)) for some c>1. This is a conditional result. Neither the existence of such x nor the stated sparse-excursion estimate is established here. In particular, o(n) alone is not known here to imply the second hypothesis.

## Deterministic weight estimates

Set t=log n and h(t)=t/log t. Since w(k) has the asserted asymptotic, integral comparison and l'Hopital's rule give

    F(n) ~ exp(h(t)) / h'(t)
         = exp(log n/log log n) (log log n)^2/(log log n-1).

For l'Hopital, h'(t)=(log t-1)/(log t)^2 > 0 eventually and h''(t)/h'(t)^2 -> 0. Also A(n) ~ exp(h(t)) -> infinity. The same asymptotics hold for floors of real arguments. For any fixed a,b>0,

    [F(floor(an))-F(floor(bn))] / A(n) -> log(a/b).       (1)

Indeed, w is regularly varying with index one, uniformly on every fixed compact subinterval of (0,infinity), so the sum over k between bn and an is a Riemann sum for 1/s. In particular for any d in (0,1),

    F(floor(n^(1-d))+1) / A(n) -> 0,                       (2)

because h((1-d)t)-h(t) is asymptotic to -d t/log t and the extra factor 1/h'((1-d)t) is only logarithmic in t. More precisely, for fixed c>1 and m(n)=floor(n exp(-c log log n log log log n)), the mean value theorem yields h(log m(n))-h(log n) = -c log log log n + o(1). Thus F(m(n)+1)/A(n) ~ (log log n)^(1-c) -> 0. A constant factor in m(n) changes h(log m(n)) by o(1), so the same bound covers the big-O condition. Finally sum_k 1/w(k)^2 < infinity, since w(k) >= k^(3/4) eventually.

## Martingale and proof

Fix x and write l=x-1 and r=x+1. At time t with X_t=x, define

    D_(t+1) = 1_{X_(t+1)=r}/w(L_t(r))
              - 1_{X_(t+1)=l}/w(L_t(l)),

and let D_(t+1)=0 otherwise. The conditional expectation of D_(t+1) is zero by the transition rule. Its total squared increments are bounded pathwise by 2 sum_k 1/w(k)^2, because at each neighbor its local time advances after each arrival. Therefore M_n=sum_{t<n}D_(t+1) is L2 bounded and converges almost surely.

Every arrival at l or r comes from x or from the respective outer site x-2 or x+2. Thus

    F(V_n(r))-F(V_n(l)) = M_n + E_n + C_x,                  (3)

where C_x=F(V_0(r))-F(V_0(l)), and E_n is the signed sum of inverse weights attached to arrivals at l or r from the outer sites. All terms are nonnegative before applying their signs. By monotonicity of w, the sum of any q distinct terms 1/w(k), k>=1, is at most F(q). The number of outer arrivals up to n is at most B_n(x), hence

    |E_n| <= 2 F(B_n(x)).                                   (4)

On the event of the theorem, (3), (4) and M_n/A(n)->0 show

    [F(V_n(r))-F(V_n(l))]/A(n) -> 0.                        (5)

Nearest-neighbor path counting gives

    |V_n(x) - V_n(l) - V_n(r)| <= B_n(x)+2.             (6)

Indeed, the discrepancy between the number of arrivals to x and the number of departures from x is at most one, and all departures from x enter l or r. The visits to l or r that do not immediately follow a departure from x are at most the visits outside the triple plus the initial visit. Equations (6) and B_n(x)=o(n) show V_n(x)/n -> 1/2 and (V_n(l)+V_n(r))/n -> 1/2.

Take any subsequence along which V_n(l)/n -> a and V_n(r)/n -> b. Then a+b=1/2. If a,b>0, (1) and (5), using monotonicity to handle the varying arguments, imply log(b/a)=0. If a=0, then b=1/2; for any fixed 0<epsilon<1/2, eventually V_n(l)<=epsilon n and V_n(r)>=(1/2-epsilon)n. By (1), the liminf of the left side of (5) is at least log((1/2-epsilon)/epsilon), a contradiction. The case b=0 is symmetric. Thus every subsequential limit is (a,b)=(1/4,1/4), proving the theorem. There are countably many x, so the martingale convergence event can be chosen simultaneously for all x. The two explicit sparsity bounds follow from the weight estimates above.

## Why the original problem remains open here

The hypothesis B_n=o(n) gives no deterministic control of F(B_n)/A(n). For example, B_n=floor(n/log n) is o(n), yet F(B_n)/A(n) grows on the order of log log n, rather than tending to zero. Indeed h(log(n/log n))-h(log n) -> -1, while 1/h'(log(n/log n)) is asymptotic to log log n. This only blocks the displayed estimate; it is not a counterexample to the stochastic occupation conjecture.

For background, Basdevant, Schapira and Singh, *Localization of a vertex reinforced random walk on Z with sub-linear weight*, https://doi.org/10.1007/s00440-013-0502-3, state the three-site occupation conjecture after Proposition 1.5. Qin, *Recurrence of vertex-reinforced random walk on Z*, https://arxiv.org/abs/2612.44698v1, Theorem 1.1, establishes recurrence under a condition met by every weight above. The local copies of both sources were read. No literature novelty claim is made for the conditional theorem.

## Reduction to consecutive triples

For any nearest-neighbor path, if a fixed three-element set S has V_n(S)=n+1-o(n), then some fixed consecutive triple also has occupation n+1-o(n). If S is disconnected, it contains an isolated point z. Each visit to z, apart from at most the initial visit, follows a visit outside S, so V_n(z)<=B_n(S)+1=o(n). If S has no adjacent pair, the same argument applies to all three points, contradicting V_n(S)=n+1-o(n). Thus S contains an adjacent pair, and its occupation is n+1-o(n). Any consecutive triple containing that pair has the asserted property. This is a deterministic reduction and does not establish the existence of S.
