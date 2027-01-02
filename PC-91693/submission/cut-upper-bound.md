# A logarithmic correction to the endpoint upper bound

Let \(m=2n-1\), \(B_m=\sqrt m\binom{2m}{m}4^{-m}\), and let \(a_n\) use the graph and endpoint conventions in [result.md](result.md). Put
\[
P=\int_2^3 xe^{-x^2/2}\,dx,\quad
Q=\sqrt{2/\pi}\int_0^1 x^2e^{-x^2/2}\,dx,
\quad I=\int_{1/3}^{2/3}\frac{dx}{\sqrt{x(1-x)}},
\quad \mu=\frac{(PQ)^2 I}{4\pi}.
\]
Then \(\mu>0\) and
\[
\boxed{\displaystyle \liminf_{n\to\infty}\log n\,(B_{2n-1}-a_n)
 \ge \frac{\pi\mu^2}{49}>0.}
\]
Equivalently, \(a_n\le B_{2n-1}-(\pi\mu^2/49-o(1))/\log n\). This improves the order of the earlier ballot correction, which is \(O(n^{-1/2})\). It retains the upper limit \(1/\sqrt\pi\). The coefficient is approximately \(6.97\times10^{-11}\), and has not been optimized. It is not a new lower bound for \(a_n\).

## Attribution and setup

The existing local result is the ballot-number bound in [result.md](result.md). Feng-Yuan Kuang's [proposal #18614](https://github.com/OpenRSI-Foundation/physics-commons/issues/18614), read in the 2027-01-01 local pinned snapshot, proves a logarithmic lower bound on \(a_n\). It supplies the partial-matching representation, forced cut rectangles, matching-count distributions and the first and second moments used below. The new part here chooses asymmetric matching counts and a subrectangle where the endpoint difference is positive, turning the forced zero into a loss from the elementary upper bound.

Write an increment word as parentheses, matching each minus to the most recent available plus. The unmatched indices are \(x_1<\cdots<x_k\). All unmatched minuses precede all unmatched pluses. Conditional on the matching, the number of unmatched minuses is a uniform cut \(s\in\{0,\ldots,k\}\), independent for the two walks. For a common odd unmatched index \(i\), let its ranks be \(j,h\), and write \(K=k_U+1\), \(L=k_V+1\). Proposal #18614 shows that \(s<j,t\ge h\) forces the crossing event \(A\) to be false. Also
\[
D=V_m-U_m=L-K+2(s-t).
\]

## Constructing a positive loss

Let \(N=n-1\), \(i=2a+1\), \(b=N-a\), and set \(u=\sqrt{2a}\), \(v=\sqrt{2b}\). Suppose \(a/N\in[1/3,2/3]\) and the counts in the four pieces on either side of \(i\), excluding \(i\), satisfy
\[
2u\le j-1\le3u,\quad 0\le h-1\le u,
\quad 0\le K-j-1\le v,\quad 2v\le L-h-1\le3v.
\]
These conditions concern the matchings, independently of the cuts. Consider integer cuts satisfying
\[
7j/8\le s<j,\qquad h\le t\le h+(L-h)/8.
\]
The crossing is false, and
\[
D\ge \tfrac34(j+L-h)-h-(K-j)
  \ge \tfrac12(u+v)-2.
\]
Since \(u+v\ge\sqrt{2N}\), uniformly on this window \(D/\sqrt m\ge1/2-o(1)\). The fraction of cuts in this rectangle is at least
\[
\frac{j}{8K}\frac{L-h}{8L}-o(1)\ge\frac1{196}-o(1),
\]
uniformly, because \(u/v,v/u\le\sqrt2\) and both \(j/K\) and \((L-h)/L\) are at least \(2/(2+\sqrt2)-o(1)>4/7\). Integer rounding contributes only \(o(1)\).

The pointwise loss from the trivial upper bound is
\[
|D|/2-(1_A-1/2)D,
\]
which equals \(D\) on this rectangle and is nonnegative elsewhere. Thus for every matching pair with such a common index, its conditional mean loss divided by \(\sqrt m\) is at least \(1/392-o(1)\).

## Probability of the certificate

As in #18614, let \(E_i\) mean that the common odd index \(i\) is an unmatched minus in \(U\) and an unmatched plus in \(V\), in the original uniform walks. Let \(Z\) count these indices and \(Z_*\) count those also satisfying the window and four count constraints above. The two conditioned pieces, the \(U\) prefix and \(V\) suffix, have rescaled unmatched-count density \(r(x)=xe^{-x^2/2}\). The other two pieces have density \(g(x)=\sqrt{2/\pi}x^2e^{-x^2/2}\). The four pieces are independent conditional on \(E_i\). The uniform local limit on the window and the first-moment convolution from #18614 give
\[
\mathbb E Z_*\to\mu.
\]
The same proposal establishes
\[
\mathbb E Z^2=\tfrac14+\tfrac18\sum_{d=1}^N\left(4^{-d}\binom{2d}{d}\right)^2
 \sim\frac{\log n}{8\pi}.
\]
Cauchy–Schwarz and \(Z_*^2\le Z^2\) yield
\[
\liminf (\log n)\Pr(Z_*>0)\ge 8\pi\mu^2.
\]
An occurrence of \(Z_*\) certifies the property of its matching pair, so the probability of that matching property is at least \(\Pr(Z_*>0)\). Averaging the conditional loss proves the displayed bound, with coefficient \((1/392)(8\pi\mu^2)=\pi\mu^2/49\). No independence between different occurrences is assumed.

## Verification

Run `python3 -B submission/cut_check.py` from this directory. It checks the forced-zero rectangle against the literal graph for all walk pairs through \(m=9\), and checks both exact moments of \(Z\). It also prints floating-point values of \(P,Q,\mu\) and the new constant. Positivity follows from the integrals and does not rely on floating-point arithmetic. These finite checks do not prove the asymptotic argument. This work has not received independent expert review.
