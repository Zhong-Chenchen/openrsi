# PC-91648: square certificates, three rows of any length and boundary-strip comparisons

Chen Zhong | Wuhan University

## Claims and scope

For independent mean-one exponential vertex weights on $\{0,\ldots,n\}^2$, let $p(\gamma)$ be the probability that the unique maximum-weight up-right path is $\gamma$, and $c=E^nN^n$. The computations and exact integer certificates here establish the following, subject to ordinary expert review of the proofs and programs.

1. For every $1\le n\le17$, $p(\gamma)<p(c)$ for every path except $c$ and its reflected corner $N^nE^n$, which have equal probability. This is a finite computer-assisted result, not a proof for all $n$.
2. For every rectangle $\{0,\ldots,m\}\times\{0,\ldots,n\}$ with $m\ge2$, $n\ge1$, and $1\le s\le n$,
   $$p(E^{m-1}N^sEN^{n-s})<p(E^mN^n).\tag{1}$$
   The same comparison holds for its coordinate-reflected and endpoint-reversed images. The complete injection, including all exterior competitors and a strictness argument, is in [strip.md](strip.md). This is an infinite family of comparisons, not a comparison against arbitrary paths.
3. For the two-column rectangle $m=1$, every path has the form $N^sEN^{n-s}$, and its exact probability is $q_s q_{n-s}$ where $q_j=\binom{2j}{j}/4^j$. Consequently the two corner paths are the unique maximizers for $n\ge1$, with no noncorner paths when $n=1$. A self-contained derivation is in [two-column.md](two-column.md).
4. On $\{0,\ldots,n\}\times\{0,1,2\}$, for **every** $n\ge1$, the two corners are the unique individual maximizers. Their common probability is $3\sqrt3/(2\pi n)+O(n^{-3/2})$. See [the exact formula and proof](three-row-theorem.md) and its [independent audit](three-row-audit.md).

The $n\le8$ cases and the comparison obtained by a **single flip** of a square's corner were previously submitted by Denis Titov in [Physics Commons #16739](https://github.com/OpenRSI-Foundation/physics-commons/issues/16739); its 2026-12-31 decision comment says accepted, AI-checked. Our finite range adds $n=9,\ldots,17$ to that stated result, and (1) treats all strip heights $s$, including cases beyond that single-flip comparison. The two-column formula is the classical discrete arcsine law, independently derived here for exponential increments; we make no priority claim for it. [McKeown–Nakajima](https://arxiv.org/abs/2608.11378v2), Theorems 1–2 and Corollary 2, establish different asymptotic comparisons, not the all-$n$ inequality. Their Theorem 3 concerns small-parameter Bernoulli weights, rather than the present exponential law.

## 1. Exponential growth and a marked vertex

Write $V=\{0,\ldots,n\}^2$ and let $T(v)$ be the maximum weight over all paths from $(0,0)$ to $v$. Then
$$T(v)=W_v+\max_{u\prec v}T(u),\tag{2}$$
where the maximum is over existing west and south predecessors, and the origin starts at $T(0,0)=W_{0,0}$. Formula (2) gives the same law as independent exponential clocks: a clock starts for a vertex once its existing predecessors have all completed. At each completion the occupied set $I$ is an order ideal, and the enabled set $F(I)$ consists of unoccupied vertices whose predecessors are in $I$. By the memoryless property, conditional on the observed growth history the next completed vertex is uniform on $F(I)$. With continuous weights, all relevant ties have probability zero.

When $z\in F(I)$ completes, each of its east or north successors becomes enabled precisely when $z$ is its last-completed predecessor. In that case the maximum path to the successor has the maximum path to $z$ as its prefix. If a successor is not newly enabled when $z$ completes, then a path using $z$ immediately before that successor cannot be its maximizing path. A marked growth process follows one such prefix: until its mark $z$ completes it remains at $z$; when it does, it can advance to any newly enabled east/north successor. It succeeds if it eventually reaches $(n,n)$.

This gives an exact recursion for an arbitrary deterministic path: at its marked step retain only the newly enabled successor prescribed by the path. The code [growth.py](../growth.py) computes all such probabilities with rational arithmetic. The independently written [independent_check.py](../independent_check.py) instead sums growth histories **forward** for each fixed path, requiring its other predecessor to have completed before each designated edge. It verifies every path probability through $n=5$, and the exact adaptive recursions below through $n=7$.

## 2. Adaptive upper bound for every noncorner path

For a marked state $(I,z)$, let $U(I,z)$ be the best success probability if the direction may be chosen adaptively after observing the growth so far. For $z+E$ and $z+N$ let $U_E,U_N$ denote the corresponding continuation values if that vertex is newly enabled by completing $z$, and zero otherwise. For $v\in F(I)$ put $I_v=I\cup\{v\}$. Then
$$
U(I,z)=\frac{\displaystyle\sum_{v\in F(I)\setminus\{z\}}U(I_v,z)
 +\max(U_E,U_N)}{|F(I)|}.\tag{3}
$$
The maximum is outside the future randomness but inside the average over the current completion. Any fixed path is one admissible policy, so its success probability is at most this adaptive bound.

Let $C(I,z)$ be the exact success probability of the continuation that takes east steps until the last column and then north steps. Its recurrence is (3) with the maximum replaced by the required east continuation if $z_x<n$, otherwise the north continuation. Let $D(I,z)$ be an adaptive upper bound for continuations which have not yet deviated from this corner rule but must deviate at least once; the initial step from the origin is constrained to be east. On completion of $z$, use
$$
\begin{cases}
D_E,&z=(0,0),\\
\max(D_E,U_N),&z_x<n,\ z\ne(0,0),\\
0,&z_x=n,
\end{cases}\tag{4}
$$
and average with unchanged $D(I_v,z)$ for other completed frontier vertices. A missing continuation is zero. At the state with only the target left, $U=C=1$ and $D=0$. Formula (4) is needed only on live states whose marked prefix still agrees with the corner; the arbitrary-state implementation also evaluates harmless unreachable entries. Every noncorner deterministic path beginning east is covered by $D(\varnothing,(0,0))$. Coordinate reflection handles those beginning north, and preserves the probability of the corner.

Equations (3)–(4) are exact finite recursions; no Monte Carlo estimates are involved. In [certify.cpp](../certify.cpp) and [layered.cpp](../layered.cpp), an integer represents a multiple of $1/Q$. At every average the corner sum is divided with rounding **down**, and both adaptive sums with rounding **up**. Maxima preserve upper bounds. Induction over remaining vertices thus gives
$$
\frac{C_{\rm lo}}Q\le p(c),\qquad
p(\gamma)\le\frac{D_{\rm hi}}Q\quad(\gamma\text{ noncorner}).\tag{5}
$$
Here $D_{\rm hi}/Q$ bounds each individual path probability, **not** the sum over noncorner paths. All intermediate sums use 64-bit unsigned integers; at most $18$ values no larger than $2^{31}$ are summed by the layered code. The original $Q=2^{55}$ implementation handles $n\le14$, using at most $15\cdot 2^{55}<2^{59}$ before division.

## 3. Certificate output and verification

The following are the $Q=2^{31}$ values from the layered implementation. A positive difference is the entire finite proof obligation in (5). All outputs, including state counts, adaptive upper values and resource statistics, are in [check_output.txt](../check_output.txt) and [results/](../results/).

| $n$ | Corner lower | Noncorner upper | Gap |
|---:|---:|---:|---:|
| 1 | 1073741824 | 0 | 1073741824 |
| 2 | 514501290 | 335544320 | 178956970 |
| 3 | 261132341 | 192809490 | 68322851 |
| 4 | 137402346 | 102261361 | 35140985 |
| 5 | 74028291 | 55210442 | 18817849 |
| 6 | 40544918 | 30032657 | 10512261 |
| 7 | 22472660 | 16481828 | 5990832 |
| 8 | 12567748 | 9130320 | 3437428 |
| 9 | 7076979 | 5105369 | 1971610 |
| 10 | 4006640 | 2884794 | 1121846 |
| 11 | 2278120 | 1638634 | 639486 |
| 12 | 1299790 | 935222 | 364568 |
| 13 | 743683 | 535771 | 207912 |
| 14 | 426478 | 307912 | 118566 |
| 15 | 245029 | 177409 | 67620 |
| 16 | 140992 | 102421 | 38571 |
| 17 | 81225 | 59232 | 21993 |

At $n=17$ the lower bound for the corner is $81225/2^{31}$ and the upper bound for each noncorner path is $59232/2^{31}$. The run considers 9,075,135,300 shapes and 81,676,217,700 marked states over all area layers; it is a dynamic program, not an enumeration of geodesics or samples. The coordinator's recorded $n\le17$ run used ten threads and peaked at 9,972,088 KiB RSS (about 9.51 GiB), exceeding the original 6 GB session limit; it was not rerun in this audit. Its ten output columns through $n=16$ agree with the earlier layered runs. The structurally different original implementation was rerun at $Q=2^{55}$ through $n=14$ and agreed with the stored output; at $Q=2^{31}$ it agrees in all eight common columns with the layered implementation through $n=14$. We separately reran the current layered source through $n=12$ and checked exact rationals through $n=7$. We have **not** independently recomputed the $n=15,16,17$ root bounds with another implementation.

The bit encoding and adjacent-layer storage, including the live-boundary qualification and resource limits, are explained in [layers.md](layers.md). Independently, [independent_encoding.py](../independent_encoding.py) checks the bit-to-diagram transitions exhaustively through $n=6$ and on 5,000 seeded samples at each $7\le n\le14$. [independent_layers.py](../independent_layers.py) counts marked and unmarked layer sizes by a separate generating-function dynamic program and reproduces the $n=14,15,16,17$ maxima. It uses negligible memory compared with the full certificate.

The strip map was checked by two independently written programs. [strip_check.py](../strip_check.py) tests 511 exact symbolic Jacobians and 312 seeded full rectangles with every path compared. [independent_strip.py](../independent_strip.py) recomputes those 511 determinants using integer Bareiss elimination and exhausts all $3^9=19,683$ three-valued environments on the $3\times3$ vertex board, including entries from outside the strip. These are checks of the proof and code, not a replacement for the arbitrary-size injection proof.

## 4. Rectangles

The [rectangular extension](rectangles.md) certifies all positive side pairs with both sides at most 17 and independently checks the three-row inequalities through length 4,096. The embedded square results reproduce the full table above. For three rows with both an initial and a final horizontal run, the upper bound uses a separate prefix survival factor and the strip theorem for the remaining suffix. An interlacing integral and exact rational bounds then prove the three-row comparison for all lengths.

## 5. Remaining gap

The problem asks for all $n$ and every deterministic path. Neither the finite certificates nor (1) prove that statement for $n\ge18$, even if further finite runs pass. In particular, (1) cannot be applied to an arbitrary earlier departure, wider excursion, or concatenation of strip excursions without controlling competitors entering through the exposed boundary. Extending (3)–(4) uniformly, or finding a different global injection, remains open here. See [README.md](../README.md) for reproduction and [log.md](../log.md) for attempts, timing and limitations.
