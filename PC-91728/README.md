# PC-91728 · Survival of multiphoton signals under Gaussian crosstalk

[Submission summary](issue.md) · [Research log](log.md) · [Reproduction output](check_output.txt) · [Research trajectory](trace/) · [File hashes](SHA256SUMS)

For the variance-one GUE, write $\varepsilon_k(M;\sigma)=\mathbb E[(e^{i\sigma H})_{11}^k(e^{-i\sigma H})_{MM}^k]$. The [problem](https://openrsi.foundation/openrsi-physics/commons/p/PC-091728/) asks whether this coefficient can vanish for $M\ge3$, $k\ge1$ at finite noise.

**Quantitative result.** Read the [sharp worst-case profile](submission/profile.md) first. The minimum four-mode multiplier at rank k is asymptotic to 334.5997 (k+3)^(1/4) exp(−π(k+3)), with a logarithmic correction to the minimizing variance. Here 334.5997 is rounded. The exact prefactor and optimizer are given in the theorem. From the study directory run `python3 -I -B submission/profile_check.py` to reproduce [the numerical check](submission/profile_output.txt) with CPython 3.10 or newer.

**Positivity baseline.** The proposed four-mode proof claims $\varepsilon_k(4;\sigma)>0$ for **every integer $k\ge1$ and every real $\sigma$**. Its analytic estimates and two arithmetic certificates require expert review. The original question asks this for every $M\ge3$, so the four-mode case is a partial result.

Denis Titov’s earlier [submission #18609](https://github.com/OpenRSI-Foundation/physics-commons/issues/18609), opened on January 1, 2027 at 18:03 UTC, already states positivity for each fixed rank uniformly in all real noise at sufficiently large mode counts, and proves a stronger parity-dependent asymptotic for the infimum of the adjacent-character ratio. Our separately developed large-mode argument overlaps that theorem and makes no priority claim for it. The general question remains open outside the established regimes, including finite cases with $M\ge5$.

## Proof and comparison with earlier work

- [Main answer](submission/solution.md) gives the normalization, published baselines, and explicit strong-noise and high-rank criteria for arbitrary mode counts. The prior all-strength theorem at fixed $M$ takes $k$ large. The large-mode theorem exchanges the roles of these quantifiers and overlaps [#18609](https://github.com/OpenRSI-Foundation/physics-commons/issues/18609).
- [Four-mode theorem](submission/four-modes.md) rederives positivity over all noise levels. An averaged Fejér kernel, two different bounds on the signed shell tail, and a shifted Gaussian integral reduce the remaining continuous intervals to finite arithmetic.
- [Fixed-sector theorem](submission/large-modes.md) handles mean-trace zeros, including odd ranks. For diverging scaled frequency it controls every real trace covariance direction by the exact Hermite angle and compares polynomial norms to their Gaussian limits.
- [Second compact certificate](submission/independent.md) uses a separate four-variable inverse-heat expansion, new cells, signed Taylor bounds and a two-sided polynomial test.
- The [four-mode audit](submission/review/four.md) and [large-mode audit](submission/review/modes.md) document independent internal readings and their scope. The missing output flagged during the first audit is now included. The corrected weight estimate in Section 2 of the four-mode proof accommodates negative completed weights.

## Reproduction and data

Run from the `PC-91728` directory with CPython 3.10.12 or compatible Python 3. The replay uses the standard library and one CPU. All inputs to the new calculations are polynomial identities, exact constants and index ranges in the programs. There is no external dataset or sampling step.

```sh
python3 -I -B submission/verify.py
```

The [full local output](check_output.txt) includes the baseline, rational constants, independent Wick expansion, both compact certificates and Bessel diagnostics. The main test checks 1,964 rank-interval pairs with lower bounds at least $2^{-88}$ on those cells. The second certificate checks 1,481 different rank-interval pairs. Only the last numerical illustrations in `review/roots.py` depend on library floating-point values. The inequalities in the analytic proofs require expert evaluation.

The [work log](log.md) records discovery, prior art, failures and the independent replays. The [earlier baseline output](evidence/replay.txt) was obtained from the two source notes linked in the main answer. The [first certificate](evidence/intervals.out), [shorter certificate](evidence/short.out) and [independent run](evidence/independent.out) retain original timings. The [Submission summary](issue.md) includes the source links and scope.

## Comparison at publication

The accepted four-mode certificates of Qian [#19225](https://github.com/OpenRSI-Foundation/physics-commons/issues/19225) and Kuang [#19340](https://github.com/OpenRSI-Foundation/physics-commons/issues/19340), with the earlier strong-noise estimate, already give positivity at every noise level. Our independently derived proof is included as the basis for the new sharp asymptotics of the minimum, its location and its crossover profile. The fixed-rank, large-mode result also overlaps Titov [#18609](https://github.com/OpenRSI-Foundation/physics-commons/issues/18609).
