# Ballot-number bound and a monotonicity obstruction for PC-91693

Let m=2n−1, D=V_m−U_m and A be exactly the event on the PC-91693 page, including the tests at odd times. For all n≥2,

\[
a_n\leq \sqrt m\,\frac{\binom{2m}{m}}{4^m}
 -\frac{2(m-1)}{4^m\sqrt m}.
\]

For n=1, a_1=1/2. The bound tends to 1/√π and gives no positive lower bound. In particular it does not resolve the question about liminf a_n.

The following strengthens the displayed bound to a polynomial correction. For odd m, define

\[
L_m=4^{-m}\sum_{\substack{1\le r<s\le m\\r,s\text{ odd}}}
\frac r m\binom{m}{(m+r)/2}(s-r)\binom{m}{(m+s)/2}.
\]

Then for every n≥1,

\[
a_n\le \sqrt m\binom{2m}{m}4^{-m}-\frac{2L_m}{\sqrt m},\qquad
2L_m\longrightarrow \frac1\pi-\frac14.
\]

The coefficient is approximately 0.068309886, so this improves the earlier exponentially small correction at order m^−1/2. The limiting upper bound remains 1/√π. The sum includes the previously used family and its symmetric counterpart.

## Proof of the ballot-number bound

For any configuration, the difference between |D|/2 and (1_A−1/2)D is D when D>0 and A is false, is −D when D<0 and A is true, and is zero otherwise. We count two disjoint families of such losses.

First, suppose V_m is strictly below every earlier height and U_m<V_m. Every even vertex is followed by V_m at a lower height, so V has no right mark and A is false. Second, suppose V_j>0 for every 1≤j≤m and U_m>V_m. Vertex 0 is both a left mark and a right mark, so A is true. The first family has V_m<0 and D>0, while the second has V_m>0 and D<0. They are disjoint.

For each odd r>0, the number of m-step paths V that end at −r and attain a strict global minimum at time m is (r/m) binom(m,(m+r)/2), by reversing the path and applying the strict ballot theorem. The same number of paths are strictly positive at each positive time and end at r. For odd s>r, there are binom(m,(m+s)/2) choices of U with endpoint −s or +s, respectively, and the loss is s−r. This proves the finite bound, since the two families each contribute L_m to the expected loss.

For the limit, let φ(x)=exp(−x²/2)/√(2π), and let Φ be the standard normal distribution function. The local central limit theorem, together with Gaussian binomial tail bounds, yields the Riemann-sum limit

\[
L_m\longrightarrow \int_0^\infty x\phi(x)\bigl(\phi(x)-x\Phi(-x)\bigr)\,dx.
\]

Indeed, r/√m converges on the sum's lattice, the ballot factor is r/m, and the conditional expected positive endpoint gap divided by √m tends to φ(x)−xΦ(−x). The Gaussian tail bound controls the unbounded domain. Integrating by parts and using symmetry of two independent standard normal variables gives

\[
\int_0^\infty x\phi(x)\bigl(\phi(x)-x\Phi(-x)\bigr)\,dx
=\frac1{2\pi}-\frac18.
\]

For the symmetry step, ∫₀∞ φ(x)Φ(−x) dx=1/8, the probability that a planar standard normal point lies in a π/4 wedge.

## Proof of the bound

Each centered crossing indicator satisfies 1_A−1/2≤1/2 and ≥−1/2. Thus (1_A−1/2)D≤|D|/2 pointwise. By symmetry of the increments, D has the law of the sum of 2m independent fair signs. The standard binomial identity gives E|D|=2m binom(2m,m)/4^m.

To obtain strict improvement, choose U with every increment −1, and choose V with exactly one +1, in any of the first m−1 positions, and all other increments −1. Then D=2. At every even i≤m−1, V_i≥−m+3>V_m=−m+2. Hence V has no right mark and A is false. Each of these m−1 pairs has probability 4^−m. On each, (1_A−1/2)D is smaller than |D|/2 by exactly 2. Subtracting these contributions proves the inequality. The binomial identity follows by pairing the symmetric terms and telescoping k binom(2m,m+k)=m[binom(2m−1,m+k−1)−binom(2m−1,m+k)].

## Failure of coordinate monotonicity at every n≥4

For n=4 take the three paths, listed at times 0 through 7,

```
U  0 -1  0  1  0 -1 -2 -3
V  0 -1 -2 -1  0  1  0 -1
V' 0 -1 -2 -1  0  1  2  1
```

V′ is obtained by changing only the sixth increment of V from −1 to +1. For U, the even left marks are {0,6}, and its sole edge is {2,4}. For V the sole even right mark is {2}, and its sole edge is {4,6}; hence 2 connects to the left mark 6. For V′ the right marks are {2,4}, and it has no edges. The only nontrivial component {2,4} has no left mark, so A is false.

For any n>4 append 2n−8 increments +1 to each of U, V and V′. Each appended even vertex has a height above its walk's time-7 height, and all later heights increase. An old vertex at the same height cannot connect to it because the intervening time-7 height is strictly lower. Two new vertices have unequal heights. The new vertices are therefore isolated. They are not U-left marks, since U_7=−3 is below all their U-heights. Old U-left marks and edges are unchanged, as are old V-right marks, since every appended V height exceeds V_7. Thus the crossing persists for V and fails for V′ for every n≥4. This disproves pointwise coordinate monotonicity, while leaving endpoint-conditioned monotonicity open.

## Reproducibility and limitations

`exact.py` implements the literal all-intermediate-times edge condition and union-find. `verify.py` builds arcs by a first-return stack and checks connectivity by graph search, then compares the two methods for all walk pairs through n=5. It also checks the explicit witness through n=100, while the proof covers every n≥4. The code is deterministic and uses only Python's standard library. `check_output.txt` records both runs. The enumeration is a consistency check, not an asymptotic argument. No official checker is supplied for this expert-reviewed problem. Independent methods here share the same interpreted problem statement and are not an external expert review.

## Opened sources

- Physics Commons, PC-91693, problem statement and best known result, https://openrsi.foundation/openrsi-physics/commons/p/PC-091693/ .
- David Wei, *Uniform meandric systems as percolation on planar maps: conjectures and a numerical study*, arXiv:2610.03730v2, section 2.3 and equation (2.2), https://arxiv.org/abs/2610.03730v2 .
- Jacopo Borga, Ewain Gwynne and Minjae Park, *On the geometry of uniform meandric systems*, arXiv:2212.00534v2, abstract and contents, https://arxiv.org/abs/2212.00534 .
- Physics Commons proposal #15997, revision comment and response, https://github.com/OpenRSI-Foundation/physics-commons/issues/15997 . The review comment reports simulations through n=4096.
