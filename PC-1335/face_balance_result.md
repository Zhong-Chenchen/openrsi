# A face-balance improvement to the angle–defect bound

For a stationary, locally finite, connected, edge-to-edge straight-line trivalent planar tessellation with bounded polygonal faces, finite intensities and the standard face–vertex mass-transport identities, let `p` be the count-typical nonhexagonal face fraction and let `b` be the corner-weighted RMS cyclic face-angle deviation from `2π/3`, in radians. For a finite periodic tessellation the same statement holds by ordinary counting. Then

\[
\boxed{\frac{b^2}{\pi^2}\ge \frac{43}{13230}p+\frac{p^2}{455625}.}
\tag{1}
\]

The correction is positive whenever `p > 0`. If every face is convex, the cyclic angle is the smaller angle between consecutive bonds, so this is also the usual bond-angle convention. Otherwise the convention must be stated explicitly. The theorem neither uses nor implies the spectral-gap or disorder assumptions. Thus it gives a stronger necessary geometric condition, and does not by itself bound the largest stealthiness or exhibit a disordered construction.

At `p=0.5` the bound is `b >= 0.126666708629` radians, while the previous local vertex bound gives `0.126645330171`. At `p=1` the respective values are `0.179164005848` and `0.179103543539`. These are necessary lower bounds and are not claimed sharp.

## Derivation

Let `N` be a face's number of sides, `s_N=(N-6)/N`, and `δ` its cyclic corner angle minus `2π/3`. Euler counting gives the face intensity half the vertex intensity and `E_face N=6`. The polygon angle-sum identity is

\[
\sum_{v\in F}\delta_{Fv}=\frac{\pi}{3}(N_F-6).
\]

Write `r_Fv = δ_Fv − π s_N/3`. Its sum around each face is zero. At a vertex with face sizes `(N1,N2,N3)` write

\[
q=\sum_i s_{N_i},\quad m=\sum_i {\bf1}_{N_i=6},\quad
P=2\sum_i \frac{{\bf1}_{N_i\ne6}}{N_i},\quad
A=\frac{1}{27}\sum_i s_{N_i}^2+\frac{q^2}{81}.
\]

Since the three sector angles sum to `2π`, their deviations sum to zero. Hence `∑_i r_i=−πq/3`. Define `t_i=r_i+πq/9`, so `∑_i t_i=0`. The exact sum-of-squares identity gives

\[
\frac{b^2}{\pi^2}=\mathbb E_v A+
\frac{\mathbb E_v\sum_i t_i^2}{3\pi^2}.
\tag{2}
\]

The face–vertex transport identities also give `E_v P=p` and `E_v q=0`. In each hexagon, `∑ t = (π/9) ∑ q` because `∑ r=0`. Cauchy–Schwarz, summed over hexagons with the stationary face–vertex transport identity, yields

\[
\frac{\mathbb E_v\sum_i t_i^2}{3\pi^2}
\ge\frac{(\mathbb E_v[mq])^2}{243\,\mathbb E_v m}
\ge\frac{(\mathbb E_v[mq])^2}{729},
\tag{3}
\]

with the left expression understood as zero when `E_v m=0`. The last step uses `m≤3`. This is the additional whole-face balance, beyond the local vertex relaxation.

Set `T=43/13230`, `D=17/19845`, `L=1/25`, and

\[
J=A-TP+Dq,\qquad S=\mathbb E_v J=\mathbb E_v A-Tp,\qquad H=-\mathbb E_v(mq).
\]

For every integer triple `N_i≥3`, the exact rational certificates are

\[
J\ge0,\qquad 2000J+(1/2-m)q-LP\ge0.\tag{4}
\]

The first certificate and its infinite-tail proof are given in `defect_bound_audit.md`. The independent exact-rational checker `hexagon_balance_check.py` exhausts the 156,849 sorted triples with `3≤N_i<100` for both inequalities. The second certificate is strictly positive on every nonhexagonal triple in this range, with smallest slack `1/875` at `(5,6,7)`.

For the infinite tail, let

\[
g(n)=\frac{s_n^2}{27}-\frac{43}{6615}\frac{{\bf1}_{n\ne6}}{n}+\frac{17s_n}{19845},
\qquad J=q^2/81+\sum_i g(N_i).
\]

For `n≠6`, `g(n)=(752n²−9051n+26460)/(19845n²)`, whereas `g(6)=0`. Elementary integer inspection of this quadratic shows `g(n)≥−1/19845` for all `n≥3`. If any `n≥100`, `g(n)≥(752−9051/100)/19845`. Also `|q|≤3`, `m≤3`, and `P≤2`. Therefore the left side of the second inequality in (4) exceeds

\[
2000\frac{752-9051/100-2}{19845}-\frac{21}{2}-\frac{2}{25}
=\frac{3696733}{66150}>0.
\]

The same bound makes `J>0` in the tail. This completes the all-integer certificate.

Taking expectations of (4) gives `S≥0` and `H≥Lp−2000S`. Combining with (2)–(3),

\[
\frac{b^2}{\pi^2}\ge Tp+S+\frac{(Lp-2000S)_+^2}{729}.
\]

For `0≤p≤1`, the final two terms are at least `L²p²/729`. Indeed, on `0≤S≤Lp/2000` their derivative is at least `1−2·2000·L/729 > 0`, and beyond that interval the expression is `S`. This proves (1), since `L²/729=1/455625`.

## Relation to prior work

Issue #14842, pinned revision `b865b9581e979fcc7c53f3480725d55b39acd2bd`, proves the weaker facewise Gauss–Bonnet bound `p≤315 b²/π²`. The local `defect_bound_audit.md` uses the three-sector condition to improve it to `p≤13230 b²/(43π²)` using a local vertex relaxation. Equation (1) strictly improves that local bound for `p>0` by enforcing face balance of the residuals. Neither this comparison nor the finite exact-rational checker settles whether the bound is optimal among globally embeddable tessellations. Issue #14842's second review requests more evidence about its multigrain samples and disorder. Finite periodic samples do not alone establish the infinite-volume requirements in the problem.
