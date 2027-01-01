# How much new elemental support can the scale change supply?

This test concerns binary presence of elements and CGCNN input channels in H-free training. It uses only the structures from the OQMD21 adaptation and the 92-feature table from the pinned JARVIS wheel. Full chemical environments, frequencies, loss gradients and the geometry seen by other layers can keep changing after every element has appeared. [Data lineage and model choices](protocol.md) · [Prespecified contrasts](feature-plan.md)

## Observations on reconstructed training sets

The 1,004,587 H-free structures contain 85 distinct elements. The two rare exceptions are Kr in 26 crystals and Xe in 65. Each of the remaining 83 elements occurs in at least 11,106 structures. The H vector has nine active columns. The counts below measure how many H-free **crystals** contain any element activating the column. Columns are zero-based. A crystal contributes at most one to each entry. [Counts and probability checks](../results/support_counts.json)

| Column | 1 | 19 | 30 | 36 | 46 | 64 | 73 | 78 | 86 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Count | 181367 | 0 | 556243 | 0 | 181367 | 178881 | 721768 | 356527 | 530895 |

The same two columns lack support in every one of the 59 reconstructed training lists. All 83 common elements occur in every list from 8,036 onward. The number of lists containing **all 85** is 2/8 at 8,036, 2/4 at 24,110, 4/4 at 80,366, 2/2 at 265,210, then 1/1 at each of the three larger sizes. These checks use the sampled lists before any incomplete batch is dropped. Every ordered list was checked against its recorded ID digest. [All alphabets and ranks](../results/feature_support.json) · [Draw policy](../scripts/splits.py)

In the historical S19 central values the increase after 80,366 is 1.64356649 − 0.41632871 = 1.22723778 eV/atom. This is 90.86% of the 8,036-to-full increase. The increase after 265,210 alone is 0.81725080 eV/atom or 60.51%. The ordered historical lists are unavailable. The next calculation quantifies sensitivity to that gap. [Graphical baseline and precision](baseline.md)

## Finite-population control for unknown order

Assume each list of size $n$ is marginally a uniform subset of the H-free population of size $N$. This also holds for fixed, distinct index lists applied to a uniformly random permutation of the population. It is a randomization assumption about row order or sampling. The actual pseudorandom seeds are fixed. For a property with $K$ supporting structures the probability of no support is

$$
 \frac{\binom{N-K}{n}}{\binom{N}{n}}=
 \frac{\binom{N-n}{K}}{\binom{N}{K}}\le (1-K/N)^n.
$$

The inequality follows by multiplying the $n$ conditional avoidance probabilities. A union bound over the listed sampling seeds and scales needs no independence between draws. For a uniformly shuffled first epoch with incomplete batches dropped use $n'=16\lfloor n/16\rfloor$ in place of $n$. The smallest $n'$ from 1% onward is 8,032. The probability that **any** of the seven shared H-active channels fails to appear in **any** of the 21 first epochs from 1% onward is below $21\cdot7(1-178881/N)^{8032}<10^{-681}$, with the first inequality read as a union upper bound. For the 83 common elements the corresponding upper bound is $21\cdot83(1-11106/N)^{8032}<10^{-35}$. Integer power comparisons verify these bounds.

For the five first epochs at 33% and above, sum the exact hypergeometric fractions for $K=26,65$ across the actual $n'$ and add $10^{-35}$. This gives a strict upper bound of **0.000694** on missing any one of the 85 elements in any of those epochs. The corresponding sum for Kr and Xe alone is approximately 0.0006934943, or 0.0006932504 using the entire lists. The calculation is conditional on the population and randomization model. It is not a p-value for a fitted learning curve. It makes a pure explanation by first exposure to a new element or shared H-active input channel implausible for the last rise. It leaves relative exposure, context, training duration and representation learning open. [Exact integer and rational checks](../scripts/support_counts.py)

## What source supervision can identify at the first affine map

Append a constant coordinate to each input, and absorb the first linear bias into $W$. Let $X$ be the $85\times93$ matrix of source rows and $h$ the augmented H column vector. Orthogonally decompose $h=s+q+r$ with $s$ in the row span of $X$, $q$ restricted to coordinates identically zero on $X$, and $r$ the remaining component in the null space. Both $Xq=0$ and $Xr=0$. An independent row basis $B$ yields $s=B^T(BB^T)^{-1}Bh$. The script checks that projection over the rationals and compares it with floating-point least squares. The exact ranks of $X$ and $[X;h^T]$ are 60 and 61. The squared lengths are

$$
 \|h\|^2=10,\quad \|s\|^2=18963258151/2450782745,\quad
 \|q\|^2=2,\quad \|r\|^2=643003809/2450782745.
$$

The nonzero entries of $q$ are ones at 19 and 36. For every desired preactivation $v$, the update

$$
 W' = W + (v-Wh)q^T/2
$$

satisfies $W'h=v$ and $W'X^T=WX^T$. Hence every H-free prediction in this alphabet is identical under the change regardless of the rest of the network. This is an exact nonidentifiability of the H preactivation from the H-free predictions. A later layer can attenuate its effect. The equation alone implies no particular H error or sign. [Rational certificate with spanning coefficients](../results/feature_support.json) · [Source](../scripts/feature_support.py)

For a differentiable source-data loss the matrix gradient is a sum of outer products of backpropagated derivatives and source rows. It annihilates both $q$ and $r$. Individual gradient columns 19 and 36 vanish. Starting with zero moments, standard AdamW updates these two columns only through decoupled weight decay, with exact-arithmetic cumulative factor $\prod_t(1-\eta_t\lambda)$. The vector $r$ involves shared columns. A coordinate-dependent preconditioner need not preserve the row span, so $W r$ can move even with raw gradients orthogonal to $r$. The bias is also exempt from weight decay in the reconstructed optimizer. The actual optimizer and preactivation effects require checkpoint tests.

## Replay

Use the dataset cache, published plots, splits and wheel described in the main README. Neither program loads target energies.

~~~sh
python scripts/feature_support.py > local/replay/feature_support.json
python scripts/support_counts.py > local/replay/support_counts.json
cmp results/feature_support.json local/replay/feature_support.json
cmp results/support_counts.json local/replay/support_counts.json
~~~
