# A necessary exterior-visit rate

Write V_n(y) for the number of visits to y through time n, and let B_n(x) count visits outside {x-1,x,x+1}. Put F(0)=0 and F(m)=sum_{k=1}^m 1/w(k). All logarithms are natural.

## Proposition

For every positive nondecreasing weight w for which sum_k 1/w(k)^2 is finite, almost surely, simultaneously for every x in Z, there exists a finite random constant C_x such that, for all n,

    2 F(ceil(B_n(x)/2)) >= F(V_n(x)) - C_x.                 (1)

For the weight in PC-91704, on the event liminf V_n(x)/n > 0, this implies for every epsilon > 0 that

    B_n(x) >= n / (log n)^(log 2 + epsilon)                 (2)

eventually. In particular, (2) holds on B_n(x)=o(n). Consequently, for c>log 2 the event B_n(x)=O(n/(log n)^c) has probability zero. This observation limits the interpretation of the sufficient condition in submission/proof.md. It does not decide whether B_n(x)=o(n) is possible, and it does not prove endpoint balance under that hypothesis.

## Proof

Fix x and let y=x-1 or x+1. Write z=2y-x for the neighbor of y outside the triple. At each departure from y, add 1/w(L_t(z)) if the step goes to z and subtract 1/w(L_t(x)) if it goes to x. The conditional expectation is zero. The sum of squared increments is at most 2 sum_k 1/w(k)^2 pathwise, since each used inverse weight advances the destination's local time by one. Hence this martingale M^y converges almost surely and its running supremum is finite.

Let O_n^y and I_n^y be the nonnegative weighted sums of departures from y to z and from y to x. Thus O_n^y-I_n^y=M_n^y. Each arrival at x after time zero comes from one of its two neighbors, and its weight is precisely the increment of F(V_n(x)). Therefore

    I_n^(x-1) + I_n^(x+1) = F(V_n(x))-F(V_0(x)).

Arrivals at x-2 and x+2 coming from the two endpoints contribute O_n^(x-1)+O_n^(x+1) to the corresponding F increments. There may also be arrivals from farther outside, so

    F(V_n(x-2))+F(V_n(x+2))
      >= F(V_n(x))-F(V_0(x))+M_n^(x-1)+M_n^(x+1).

Since w is nondecreasing, F is concave on the integers. Also V_n(x-2)+V_n(x+2) <= B_n(x). Hence the left side is at most 2F(ceil(B_n(x)/2)). Taking a finite random bound for the martingales proves (1). Countability gives simultaneous validity for x in Z.

For the given weight, with A(n)=n/w(n) and h(t)=t/log t, integral comparison gives

    F(n) ~ exp(h(log n)) / h'(log n).

For every fixed c and a>0, the mean value theorem gives

    F(floor(a n/(log n)^c)) / F(n) -> exp(-c),
    F(floor(a n)) / F(n) -> 1.                              (3)

Indeed h(log n-c log log n+O(1))-h(log n) -> -c and the ratio of the corresponding h' terms tends to one. Assume liminf V_n(x)/n>0 and choose a deterministic a>0 that is eventually a lower bound for V_n(x)/n. By (3) and F(n)->infinity, (1) implies liminf F(ceil(B_n(x)/2))/F(n) >= 1/2. Given epsilon>0, if B_n(x)<n/(log n)^(log 2+epsilon) at arbitrarily many n, monotonicity and (3) force the corresponding upper limit to be at most exp(-log 2-epsilon)<1/2, a contradiction. This proves (2). The choice of a may depend on the sample path, with a countable choice sufficient for the almost-sure event.

Finally, if B_n(x)=o(n), nearest-neighbor counting shows V_n(x)/n->1/2. For example, departures from x all reach the two adjacent sites, and their remaining arrivals are bounded in number by B_n(x)+1. The number of departures and arrivals at x differ by at most one. Combining this with the total n+1 gives the stated limit.

## Scope of source comparison

Physics Commons submission #18611, posted 2027-01-01, states the stronger unconditional bound (2-o(1)) W^{-1}(W(n/2)/2) for the leakage even from the best time-dependent triple, and notes the same exponent log 2+o(1). Our bound (1) and its consequence (2) overlap with that earlier submission and are retained here as an independent calculation, not a new result. The submission was marked needs-review at the time of inspection.

The local copy of Qin, arXiv:2612.44698v1, Section 4.1, introduces the same inverse-weight primitive W=F and applies conditional cancellation and concavity to expected stopped local times in Lemma 4.1. Its stated estimate bounds expected local time by 3 w(N) W of a neighboring expected local time. The pathwise exterior bound (1) and exponent (2) do not appear in that lemma or in the stated main theorems. This is a limited source comparison, not a claim of novelty against the full literature. BSS p. 79 states the three-site conjecture and describes earlier site martingales.
