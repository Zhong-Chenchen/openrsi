# A parity bound on the angle cost of nonhexagonal faces

Let $p$ be the face-count fraction of nonhexagons and $b$ the RMS deviation of cyclic vertex sectors from $2\pi/3$, in radians. Then

$$
 \boxed{\displaystyle\frac{b^2}{\pi^2}\ \ge\ \frac{199}{60690}\,p.} \tag{1}
$$

This applies to a straight-edge, edge-to-edge trivalent planar tessellation with bounded simple polygonal faces, either periodic with a finite quotient or stationary and locally finite with positive finite intensities and the face–vertex mass-transport identities below. The proof first takes the actual interior sectors. The same constant holds for the three smaller angles between pairs of bonds even at reflex vertices, as proved below. The result uses no restriction on lengths or face areas. It constrains the geometry of candidate networks. The attainable spectral gap for positive angle tolerance is still open.

The facewise estimate in Theorem 1 of [the pinned solution to #14842](https://github.com/TianyuCodings/physics-commons-solutions/blob/b865b9581e979fcc7c53f3480725d55b39acd2bd/PC-001335/submission/SOLUTION.md) implies $p\le315 b^2/\pi^2$. The coefficient here is $60690/199=304.974874\ldots$, a 3.18258% reduction of the uncapped right side. At half nonhexagons the lower bound rises from $7.17137^\circ$ to $7.28829^\circ$. This comparison concerns the estimate using $p$ alone. A bound using the full face histogram may exceed either estimate.

## Counting and completing the square

Write $E_v$ and $E_f$ for averages at a typical vertex and a count-typical face. For each integrable corner mark $a$ assume the incidence identity
$$
 E_v\sum_{F\ni v}a_{Fv}=\frac{\lambda_f}{\lambda_v}E_f\sum_{v\in F}a_{Fv}.
$$
This is finite double counting on a torus. Applying it to the constant 1 and to the interior angle gives $3=(\lambda_f/\lambda_v)E_f n$ and $2=(\lambda_f/\lambda_v)E_f(n-2)$. Thus $\lambda_f/\lambda_v=1/2$ and $E_f n=6$.

At a vertex with incident face sizes $n_i\ge3$ and angles $\alpha_i$ set
$$
 z_i=51(\alpha_i-2\pi/3)/\pi,\qquad
 s_n=(n-6)/n,\qquad \sigma_n=\operatorname{sgn}(n-6),\qquad d=\sum_i\sigma_{n_i}.
$$
The vertex sum of the $z_i$ is zero. On every $n$-gon the sum of its $z$ values is $17(n-6)$. In particular
$$
 E_v\sum_i z_i\sigma_{n_i}=17E_v\sum_i s_{n_i}\sigma_{n_i},\quad
 E_v\sum_i s_{n_i}=0,\quad
 2E_v\sum_i \frac{\mathbf1_{n_i\ne6}}{n_i}=p .
$$

Use $z_i^*=3\sigma_{n_i}-d$ and $e_i=z_i-z_i^*$. Expanding $z_i^2=e_i^2+2z_i z_i^*-(z_i^*)^2$ and averaging gives

$$
 2601\, b^2/\pi^2-\tfrac{17}{2}p
 =E_v\left[\Delta_v+\tfrac13\sum_i e_i^2\right],\qquad
 \Delta_v=d(d-1)+\sum_i h(n_i), \tag{2}
$$
where
$$
 h(n)=
 \begin{cases}41(5-n)/n&3\le n\le5,\\
 0&n=6,\\
 29(n-7)/n&n\ge7.
 \end{cases}
$$

Indeed the projection contributes $d^2$ and the per-corner term, after subtracting the zero-mean $3s_n$, is
$$
 34\sigma_ns_n-3\sigma_n^2-3s_n-17\mathbf1_{n\ne6}/n
 =-\sigma_n+h(n).
$$
Both $h$ and $d(d-1)$ are nonnegative since $d$ is an integer. This alone gives $p/306$. We now quantify the extra cost forced by odd faces.

## Why an odd face pays a residual

Call a vertex tight if $\Delta_v=0$. It must have $d=0$ or $1$ and every incident size must be in $\{5,6,7\}$. The four tight triples are $(5,6,7),(5,7,7),(6,6,6),(6,6,7)$. All other vertices have $\Delta_v\ge2$ because the least positive value of $d(d-1)$ is 2, and for face sizes outside this set $h\ge\min(41/4,29/8)>2$.

Consider a nonhexagonal face all of whose vertices are tight. Its size is 5 or 7. At each of its corners count the hexagonal neighbors across the two incident edges of that face. For types $567,577,667$ this count is $1,0,2$ respectively, hence congruent to $1-d$ modulo two. Around the face each edge with a hexagonal neighbor is counted twice. The face has odd size, so $\sum_{v\in F}d_v$ is odd. Now
$$
 \sum_{v\in F}e_{Fv} =
 \begin{cases}
 \sum_{v\in F}d_v-2 & n=5,\\
 \sum_{v\in F}d_v-4 & n=7.
 \end{cases}
$$
Its magnitude is at least one. Cauchy–Schwarz gives $\sum_{v\in F}e_{Fv}^2\ge1/n$.

For every other nonhexagon, charge $1/n$ to each of its nontight vertices. The total charge at such a vertex is at most $3/3=1$, covered by $3\Delta_v\ge6$. This local accounting needs no choice of distinguished vertex. Combining the two cases by incidence transport gives
$$
 E_v[3\Delta_v+\sum_i e_i^2]\ \ge\ \tfrac12 E_f[\mathbf1_{n\ne6}/n].
$$
For integers $n\ne6$, $(n-5)(n-7)\ge0$ gives $1/n\ge(12-n)/35$. Since $E_f n=6$, the right side is at least $3p/35$. Thus the right side of (2) is at least $p/35$. Dividing by $2601$ gives $(17/2+1/35)/2601=199/60690$, as claimed.

## The same bound for smaller pairwise angles

At each reflex vertex exactly one cyclic sector exceeds $\pi$. Write it as $\pi+\pi t/51$ with $0<t<51$. Its $z$ value is $17+t$, whereas taking the smaller angle between those bonds gives $17-t$. Hence the sum of the three squared $z$ values decreases by $68t$. All counting and completion steps in (2) still use the actual cyclic angles. For the smaller-angle version subtract $68t$ from the local reserve $3\Delta_v+\sum_i e_i^2$ before performing the face charges.

For any triple $z_i^*=2\sigma_i-\sigma_j-\sigma_k\le4$. Thus the reflex corner has $e_i\ge13+t$, and the other two errors sum to $-e_i$. Consequently
$$
 \sum_i e_i^2-68t\ \ge\ \tfrac32(13+t)^2-68t
 =\tfrac32(t-29/3)^2+340/3 .
$$
Even after the change of convention a reflex vertex can therefore pay the full incident charge of at most one. Charge each nonhexagon touching any reflex or nontight vertex to all such vertices. The other nonhexagons have only tight, nonreflex vertices, where the preceding parity argument applies unchanged. This proves (1) for either RMS convention with the same constant.

## Reproduction

The proof covers all integer sizes. [Exact arithmetic checks](parity_check.py) independently evaluate the two local expressions over the 156,849 sorted triples with entries from 3 through 99, enumerate all cyclic neighbor words of tight 5- and 7-gons with a marked starting edge (11 and 57 words), and compare the constants. The tail estimate above applies to every $n\ge8$. [Output](parity_check.txt)

A second implementation [traces faces in angular order](replay14842/face_identity.py) and measures both sides of (2) on 31 stored periodic examples and the seven corrected examples. It also checks the per-face angle sum and residual lower bound, reconstructs face areas and computes shared-edge orientational marks using vertex means. [Measured values](replay14842/face_identity.jsonl) · [Acquisition and parameters](replay14842/README.md)

The [exploratory optimization](angle_dual_search.py) searched vertex triples through size 13 and pointed to the rational coefficients $-1/17,1/17,-1/867$ and the preliminary bound $1/306$. The parity argument improves that number and is independent of numerical optimization. [Search output](angle_dual_search.txt) · [Earlier face-balance argument](face_balance_result.md)
