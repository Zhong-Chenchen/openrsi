# Exact escape time and optimal residual at every cutoff

This completes the estimate in the [comparison note](comparison_18623.md). Use the notation of [the polynomial proof](proof.md). The result applies to its Clifford gate, the reference gate of [#18623](https://github.com/OpenRSI-Foundation/physics-commons/issues/18623), and all their uniform on-site conjugates. Write $P_L$ for projection onto length at most $L$ modulo even translations and $T$ for the period operator. For every integer $L\ge1$,
\[
 \max\{m\ge0:P_LT^mP_L\ne0\}=\lfloor L/2\rfloor,\qquad
 K_L=\lfloor L/2\rfloor+1.
\]
Here $K_L$ is the longest consecutive run of classes of length at most $L$ on one Clifford orbit. For every $|\lambda|=1$,
\[
 \min_{\|v\|=1,\ P_Lv=v}\|(T-\lambda I)v\|
   = 2\sin\frac{\pi}{2(\lfloor L/2\rfloor+2)}.
\]
This is the full-space residual. In particular the sharp leading constant is $\pi/L$ in the sense that $L$ times the minimum converges to $\pi$.

## No further return at odd length

The comparison note establishes $m\le\lfloor(L+1)/2\rfloor$ for any two visits to the cutoff $m$ periods apart. For even $L$ this suffices. Suppose $L$ is odd and equality holds with $m=(L+1)/2$. Take unshifted representatives $v=C_e s$, $w=M^{2m}v=C_e U^m s$. Each has length at most $L+1$. By the Laurent wedge identity,
\[
 2L=2(2m-1)\le\operatorname{span}(v\wedge w)
           \le (\operatorname{length}(v)-1)+(\operatorname{length}(w)-1)\le2L .
\]
Both strings must therefore have length $L+1$. At each end the wedge of the two extremal coefficient pairs must be nonzero: otherwise the highest or lowest possible exponent in the determinant product is lost.

Each of $v,w$ has at least one newly created endpoint where the X-bit is zero and the Z-bit is one. This holds even if its preimage had length less than $L$, since the even CZ layer can increase the support only by introducing such endpoints. Choose one such end of $w$. Nonvanishing of the extremal wedge forces the X-bit of $v$ at the same end to be one. But that bit propagates at maximal speed forever in that direction. Indeed $M(x,z)=( (u^{-1}+1+u)x+z,x)$ has an X-bit one exactly one site beyond such an endpoint and no further occupied site on that side. Iterating gives an X-bit one on that end of $w$, a contradiction. This excludes equality and proves the asserted upper bound for odd $L$.

## A run attaining the bound

Start with a single Z, represented by $e=(0,1)$. Set $s_j=C_e M^j e$ for all integers $j$. Then $U s_j=s_{j+2}$ on binary labels. We claim
\[
 \operatorname{length}(s_0)=1,\qquad
 \operatorname{length}(s_j)=2|j|\quad(j\ne0).
\]
With $p_n$ the recurrence in the polynomial proof, for $k\ge1$ we have $M^k e=(p_k,p_{k-1})$ and $M^{-k}e=(p_k,p_{k+1})$. The first has length $2k-1$ and endpoints with X-bit one. An odd-length interval has one outward-facing end under the even-bond matching, so $C_e$ adds one site and removes neither X endpoint. This also holds for a singleton. In the second string the interval is $[-k,k]$, the two endpoints are Z only and the sites one step inward have X-bit one. The even CZ layer cancels the Z at the inward-matched endpoint and leaves the outward-matched Z unchanged. The exposed inward site retains X. This proves the claim, including $k=1$.

Taking $m=\lfloor L/2\rfloor$ and $j=-m,-m+2,\ldots,m$ yields $m+1$ consecutive classes of length at most $L$. They are distinct since the wedge bound excludes periodicity modulo translations. This realizes the last return and longest run simultaneously. On each run, removing bond phases along the path reduces the full residual squared to the Dirichlet path Laplacian. Its minimum eigenvalue on $K$ vertices is $4\sin^2(\pi/(2(K+1)))$. The longest run gives the displayed optimum, attained by the sine eigenvector. A common site conjugation preserves length subspaces and the coefficient norm, so the residual and return identities transfer unaltered.

The finite graph check through seven sites and the explicit witness check through 513 sites are independent diagnostics. The proof above uses neither cutoff for its conclusion. No Haar-generic statement is inferred.
