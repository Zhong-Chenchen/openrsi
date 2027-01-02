# A second-order calculation for the inverse-weight scale

This note studies the inverse-function scale already appearing in Physics Commons #18611, whose pinned manuscript was inspected in full. Section 1 of that manuscript states the first-order logarithmic scale f(u)=u(log u)^(-log 2+o(1)); it does not state the constant in (1) or the oscillatory counterexample below. This note does not strengthen that submission's walk bound. In particular, the numerical constant below is valid for a specific weight, and cannot be extended to every weight in PC-91704 using only the given asymptotic equivalence. The other submission was awaiting review at the time of inspection.

Let q=log 2 and F(m)=sum_{k=1}^m 1/w(k), interpolated linearly for real arguments. Define R(n)=F^{-1}(F(n/2)/2). Floors and shifts of the primitive by one index have no effect on the asymptotics below.

## Canonical weight

If w(k)=k exp(-log k/loglog k) for all sufficiently large k, then

    R(n) ~ n / (4 (log n)^q).                               (1)

Indeed, t=log n, L=log t, and h(t)=t/log t give

    F(e^t)=exp(h(t))/h'(t) * (1+O(1/t)),                   (2)

where h'(t)=(L-1)/L^2. The error follows by integration by parts, since h''(t)/h'(t)^2=O(1/t), and discrete sum-integral error is bounded. Let s=log(n/R(n)). Equation (2) first gives s=O(L). Taylor expansion then yields

    log F(n)-log F(n exp(-s)) = s h'(t) + o(1/L),
    log F(n)-log F(n/2) = q h'(t) + o(1/L).

The defining equation for R therefore gives

    s = q/h'(t) + q + o(1) = q L + 2q + o(1),

which is (1).

## No universal second-order constant

There is an admissible positive nondecreasing weight w with the required asymptotic equivalence for which the ratio in (1) has liminf zero and limsup infinity. For large real t define

    w(e^t) = exp(t-h(t)) [1 + (log t)^(-1/2) sin(h(t))].

Restrict this expression to integer arguments and choose finitely many initial weights so that the full sequence is positive and nondecreasing. This is possible because the logarithmic derivative of the displayed expression with respect to t tends to 1. Its bracket tends to 1, so the required weight asymptotic holds.

For this weight, set e(t)=(log t)^(-1/2), v=h(t), and G(v)=(sin v-cos v)/2. Uniformly as t tends to infinity,

    F(e^t) = exp(h(t))/h'(t) [1 - e(t) G(v) + O(e(t)^2)]. (3)

To see this, replace the discrete sum by its integral, substitute z=h(t)-h(u), and use that h'(u)/h'(t) and e(u)/e(t) tend to 1 sufficiently quickly on bounded z intervals. The exponential kernel controls the tail, and

    integral_0^infinity exp(-z) sin(v-z) dz = G(v).

For a uniform remainder, take the lower endpoint of integration beyond exp(2), where h' is decreasing. On 0 <= z <= 3 log L the difference t-u is O(L log L), giving relative variations O(log L / t) in h' and e by their logarithmic derivatives. On the remaining range the normalized factor h'(t)/h'(u) is at most one, and the reciprocal oscillatory bracket is bounded, so the tail costs O(L^(-3)). The Taylor remainder of the reciprocal bracket on the first range is O(1/L). The bounded discrete sum-integral error is negligible after normalization. With s=log(n/R(n)), equation (3) and Taylor expansion imply

    s = q L + 2q - sqrt(L) [G(v-q)-G(v)] + O(1).           (4)

For the inversion, first (3) gives s=O(L). This makes h(t-s)=v-q+O(e(t)) after one substitution, while the change of h' is negligible. The O(e(t)^2) relative error in (3) contributes O(e(t)^2/h'(t))=O(1) to s. The difference G(v-q)-G(v) is a nonzero sinusoid because q is not a multiple of 2pi. Since h(t) tends continuously to infinity, its sign has subsequences bounded away from zero in both directions. For integer n take the nearest integer to exp(t) on each such subsequence. The phase changes by o(1), preserving both signs away from zero. Equation (4) proves the claimed liminf and limsup.

Thus even an asymptotic weight specification with ratio tending to one leaves a multiplicative exp(±c sqrt(loglog n)) variation in this inverse scale along subsequences. Any constant-factor expansion for all weights needs additional regularity or a sharper error assumption.
