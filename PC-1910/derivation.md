# Paired gap and absolute-error comparisons

## Coverage and cohorts

For a periodic structure let $z_i$ be the species of site $i$. For each species $z$
draw a seven-dimensional Gaussian vector $v_z$ in alphabetical species order with
NumPy `default_rng(5963)` and normalize it to length one. For $b\in\{1,2\}$,
$\mu_1=1.9$ Å, $\mu_2=3.0$ Å, define

$$
  h_{ib}=\sum_{j:\,10^{-6}<r_{ij}<4\,\text{Å}}
   v_{z_j}\exp[-(r_{ij}-\mu_b)^2/(2\cdot 0.46^2)]
   \frac{\min\{1,2(4-r_{ij})\}}{3}.
$$

The sum includes periodic images within the cutoff. Concatenate $h_{i1},h_{i2}$.
Rotating, translating, or permuting identical atoms leaves this descriptor unchanged.
The distance between two sites is the Euclidean distance between their concatenated
vectors if their central species agree, and infinity otherwise. Nearest neighbours
are taken over sites in the actual $n$-crystal training prefix. The threshold $t$
is the linear 75th percentile of development-site distances to the 55,000 prefix.
The 2,500 development crystals are disjoint from both prefixes and the test set.
It is fixed across sizes in each dataset. The thresholds are 0.4801388228236252
for JARVIS and 0.3334180525505748 for Materials Project (MP).

With $N_C$ sites, $p_n(C)=N_C^{-1}\sum_i1[d_i(n)>t]$. Training prefixes are
nested, hence $p_{55000}(C)\le p_{20000}(C)$. For each reduced formula define

$$L_f=\{C:p_{20000}(C)<1/2\},\qquad
H_f=\{C:p_{55000}(C)\ge1/2\}.$$

Only formulas with both sets nonempty enter the fixed comparison. $L_f$ and $H_f$
are the same crystals at both training sizes. Test records have at least five distinct
elements and a repeated reduced formula. Training and development crystals have at
most four elements. The order is a single seed-93254 permutation, with the first
20,000 and 55,000 records as nested prefixes and the next 2,500 as development.

## Whole-crystal error

Let $y_C$ and $\hat y_{nC}$ be the reference and predicted formation energies in
eV/atom. Using $N_C\hat y_{nC}$ and $N_Cy_C$ as the corresponding totals gives the
requested whole-crystal error $a_n(C)=|\hat y_{nC}-y_C|$. This identity does not
assign energy error to individual sites. On a fixed side, the tables give the
crystal-weighted mean and number of strict successes $a_n<0.10$ eV/atom.

The equal-formula high-minus-low statistic, with $F$ supported formulas, is

$$D_n=\frac1F\sum_f\left[
 \frac1{|H_f|}\sum_{h\in H_f}a_n(h)-
 \frac1{|L_f|}\sum_{l\in L_f}a_n(l)\right].$$

The success-fraction statistic has the same expression with $a_n$ replaced by
$1[a_n<0.10]$. This estimand gives each supported formula one vote, while the
displayed side means count each crystal once. The two need not agree numerically.
Graph-versus-composition results use the same rows and calculate the difference
between the two errors for each crystal before formula averaging.

## Gap comparison

For $l\in L_f$ and $h\in H_f$ let $\Delta y_{lh}=y_h-y_l$ and
$\Delta\hat y_{n,lh}=\hat y_{nh}-\hat y_{nl}$. A predictor depending only on
reduced composition has identical predictions on both structures, so its predicted
gap is zero. The formula-weighted advantage over that constant-gap benchmark is

$$G_n=\frac1F\sum_f \frac1{|L_f||H_f|}
 \sum_{l\in L_f,h\in H_f}\left(
 |\Delta y_{lh}|-|\Delta\hat y_{n,lh}-\Delta y_{lh}|\right).$$

Positive $G_n$ means smaller mean absolute gap error than predicting zero. The code
also evaluates the actual learned composition network. Its maximum same-formula
forecast spread is $2.39\times10^{-7}$ eV/atom, from floating-point accumulation.
Thus zero is the exact ideal composition-only gap, and the learned comparison is
independently reported. The graph can beat zero while having biased absolute
predictions, and it can predict a nonzero gap without getting the ordering right.
For $\Delta y>0$, a particular gap beats zero exactly when
$0<\Delta\hat y<2\Delta y$. All pairs, including equal labels, enter the displayed
mean-gap loss. Each formula is normalized by its own number of pairs before averaging.

The paired cross-size statistic is $G_{55000}-G_{20000}$ computed for the same
formula, rows, and label gaps. The zero-gap term cancels exactly, so this is the
equal-formula mean reduction in graph gap error. A positive value describes this
finite comparison. Models at the two sizes were separately fitted from scratch, so
the difference includes optimization and initialization effects in addition to the
larger prefix. The reported three-seed ensemble averages predictions before errors
are taken. Individual seed outcomes are saved as sensitivity checks.

The same calculation for unordered pairs entirely within $H_f$ requires at least
two such rows and uses only those formulas. It examines whether resolution persists
among poorly covered structures. This support is much smaller than the cross-bin
support, and its many pairs share formulas and structures.

## Large-gap certificate

For same-formula rows with reference values y₁,y₂ the best possible constant in worst absolute error is the midpoint, with cost h = |y₁−y₂|/2 by the triangle inequality. This includes constants chosen with full knowledge of the answers and constants fitted separately at each training size. If E is the largest of the graph errors over both rows and the requested fits, then every tolerance in (E,h] gives strict graph hits and rules out any formula constant. When E ≥ h this interval is empty.

At the 50% boundary, all three 5+ panels have zero such persistent ensemble hits at both 0.10 and 0.05 eV/atom. Two M5 pairs have nonempty intervals across all three seeds at both sizes, with common intersection approximately (0.12470842, 0.14674214]. The [full frontier](evidence/audit/large-gap-frontier.csv) gives unrounded endpoints. If the two reference values can each vary by at most ε, holding the predictions fixed, E increases by at most ε and h decreases by at most ε. Thus (E+ε,h−ε] is safe for every such perturbation. Each endpoint is necessary for a uniform guarantee, by shifting a worst fitted label away from its prediction or shifting both labels toward the midpoint.

For any boundary b, nearest distances weakly decrease with the size of the training prefix. A pair lies on opposite sides at both sizes exactly when the lower member has p20 < b and the upper member has p55 ≥ b. The quarter-bin extension applies this criterion at every interior quarter boundary. Its 75% boundary has two different witnesses for all three original seeds at 0.10 and 0.05. [Results, selection and perturbation bounds](evidence/audit/quarter-pairs.md) · [Four-element control](evidence/audit/certificate-summary.md)

For each fixed pair and fresh seed s, take the maximum absolute error over the two structures and two sizes. Count s once if that maximum is strictly below the pair's fixed tolerance. For the ensemble, average the six predictions separately for each structure and size before calculating the four absolute errors. A seed can miss even when the ensemble succeeds. The counts are 5/6 and 1/6, with ensemble maxima 0.069586 and 0.073668. The same labels, split and support were used for all runs. [Seed-level results](evidence/audit/fresh-seeds.md)

## Uncertainty and provenance

The paired tables use 10,000 percentile bootstrap draws of entire formulas with
replacement, seed 19101231. The same formula's crystal and pair means enter each draw
together. For a change, the size difference is formed before resampling. Bounds in
`summary.csv` for individual seeds are intentionally left empty. Leave-one-formula-out
extrema are also stored. These descriptive intervals condition on the selected
formulas, fixed data splits and fitted models. Five-formula intervals are especially
unstable, the analyses were selected after earlier results were observed, and several
metrics were examined. They do not certify a population-level significance claim.

U5 recomputes JARVIS formation targets as the published relaxed per-atom energy minus
the element-fraction-weighted published unary references, both for fitting and testing.
Native J5 uses the archived formation target and is a separate sensitivity analysis.
Within an exact reduced formula, the U5 unary term cancels in a gap. The released
energies are rounded and input calculations can differ in numerical settings. MP's
published eV/atom targets are used within MP alone. Its snapshot does not expose all
per-calculation settings. Neither label convention establishes site-level DFT errors.

The MP and JARVIS databases can share materials and related calculations. A sensitivity
removes MP test formulas also present in the full JARVIS 5+ test list, leaving 46 fixed
MP formulas and 76 cross-bin pairs. It retains the existing MP training data, so it
does not prove independence of the sources. Full source identifiers, hashes and the
label extraction check are documented in the README.
