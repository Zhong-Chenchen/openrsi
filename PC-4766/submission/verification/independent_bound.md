# Independent check of the orthogonal-frame bound

This is a second, independently written calculation of the bound in
`orthogonal_scan.md`. It checks the algebra, integer values, and scope; it is
not a measurement of the stellar-stream significance.

## Theorem and proof

Let `X_1,...,X_n` be independent draws from the **same arbitrary** probability
law on unoriented axes in three dimensions. Define

`S = max_u sum_i 1{|u dot X_i| >= 4/5}`,

where `u` ranges over all axes. For every integer `k`,

`Pr(S >= k) >= Pr(max(C_1,C_2,C_3) >= k)`

for `(C_1,C_2,C_3,C_4) ~ Multinomial(n; 1/5,1/5,1/5,2/5)`.
The result also applies to a larger search radius such as the paper's literal
36.87 degrees, since its set of hits contains that for `arccos(4/5) =
36.86989764584401` degrees.

For an orthonormal frame `(u_1,u_2,u_3)`, write `p_j = Pr(|u_j dot X| >=
4/5)` and `s = p_1+p_2+p_3`. The three cap pairs are disjoint because a
unit vector cannot have two squared orthogonal components at least 16/25.
When the frame is Haar-uniformly rotated, each `u_j` is uniform on the sphere,
so for each fixed axis `x`, `Pr(|u_j dot x| >= 4/5) = 1/5`. Interchanging the
integrals shows `E_R(s) = 3/5` for **any** common law, including point masses.
There is consequently at least one fixed frame with `s >= 3/5`.

For this frame the counts are multinomial. Fix `s` and replace any two of
`p_1,p_2,p_3` by their average. Let `m = k-1` and condition on the number
`t` of observations in this pair and all counts outside the pair. Conditional
on these counts, the first of the pair is `B ~ Binomial(t,q)`. Both pair
counts are at most `m` precisely when `max(0,t-m) <= B <= min(t,m)`.
If this interval is neither empty nor all of `[0,t]`, it is `[a,t-a]` for
`1 <= a <= t/2`. Differentiation gives

`d Pr(a <= B <= t-a)/dq = t*binom(t-1,a-1)*`
`[q^(a-1)(1-q)^(t-a) - q^(t-a)(1-q)^(a-1)]`.

This is nonnegative for `q <= 1/2` and nonpositive for `q >= 1/2`. Thus
equalizing a pair cannot decrease the probability that all three counts are
below `k`. Repeatedly averaging the largest and smallest probabilities
converges to the equal vector `(s/3,s/3,s/3)`; continuity gives the claim at
equality. At equality, independently thinning cap hits by `(3/5)/s` produces
the four-category law `(1/5,1/5,1/5,2/5)` and cannot increase any count.
Since the all-direction scan includes the chosen three directions, the
inequality follows. The frame may depend on the population law, but its
existence is established before, and does not depend on, the sample.

## Independent numerical verification

The script `independent_bound_check.py` uses inclusion-exclusion, not the
complement or absorbing-state recursions in the original check. For each
`m=1,2,3`, it enumerates the weighted number of five-colour sequences in
which each of `m` prescribed caps has at least `k` hits. The union numerator
is `3 A_1 - 3 A_2 + A_3`, and the common denominator is `5^n`. It verifies
every `1 <= k <= n <= 7` by literally enumerating all `5^n` labelled
sequences. For `n=64, k=19` it independently obtains

`13590532086097253128638469228872939170537421 /`
`108420217248550443400745280086994171142578125`

or `0.125350533608887`. The fixed-direction isotropic binomial benchmark is
`0.04206626075649221`. For `k=20` the corresponding global bound is
`0.06632875038970167`. Further thresholds through 32 are in
`independent_bound_output.jsonl`. A separate explicit-draw Monte Carlo at
`n=64, k=19`, with seed `47662027` and 100,000 independent repetitions,
gave 12,555 hits (0.12555, Monte Carlo standard error 0.001048).

The original paper's Section 3.5 reports 11 near-certain members, a sum of
membership probabilities of 19.75 and a binomial calculation with `k=19`;
it does **not** identify 19 as a count of certain objects or explain why 19
was used rather than 20. Its membership sum is not the hard count `S`, so the
theorem does not directly calibrate that probability-weighted statistic. The
choice between 19 and 20 cannot be inferred to be ordinary rounding. Source:
[Riley and Strigari, arXiv:2001.11564, version 2](https://arxiv.org/abs/2001.11564),
Sections 2.2 and 3.5. Its original PDF was opened and has SHA-256
`530052adcdd08d83a78145f16cc7af86b600dd95775f9f1b82e4bfbded6852f4`.

The bound must be evaluated at the actual observed maximum and actual sample
size. It is a lower bound on a scan tail, not an estimate of that tail, nor a
fixed-direction test on new data. Nonidentical survey strata, dependence from
shared progenitors, data-dependent sample selection, and posterior weights are
outside its proof. In particular `counterexample_nonidentical.py` constructs
64 fixed, independent but nonidentically distributed axes on a Fibonacci
hemisphere. Evaluating all axes and pairwise small-circle intersections finds
the all-direction maximum 16, with 2e-12 added tolerance, so the hard-count
event `S >= 19` has probability zero for this non-iid law. This finite,
floating-point computation illustrates the importance of the iid condition;
it does not characterize survey populations.

## Execution provenance

On 2027-01-01 at 13:00--13:02 UTC, using CPython 3.10.15 and only the Python
standard library, from the study root:

```sh
python -B verification/independent_bound_check.py > verification/independent_bound_output.jsonl
python -B verification/counterexample_nonidentical.py > verification/counterexample_nonidentical.jsonl
```

The retained results were generated with the same commands using `tee` to
keep their complete standard output. The only randomized check is the seeded
Monte Carlo above; the exact calculations and the non-iid axes are
deterministic. The paper's cached plain-text extraction was inspected and the
arXiv abstract was opened and identifies the revision as v2. Browser-tool reads
of the explicit v2 URLs and official problem page returned internal errors; the
original cached PDF and the separately retained official-page snapshot were
used to verify their contents.
