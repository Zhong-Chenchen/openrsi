# A conditional test of a global-reuse explanation of Zipf scaling

**Claim: partial result.** This work does not establish the origin of Zipf's law. It tests one fully specified global reuse process after matching every observed word count and first-use time. It also evaluates two complementary, explicitly specified conditional alternatives. The inputs and reproducible numerical outputs are described in [data.md](data.md) and the root README. No official checker exists for PC-7794.

## 1. Question and relation to previous work

The problem asks which mechanisms can explain the approximately inverse rank–frequency curve and requests tests beyond that curve. Rank distributions, word burstiness, concentration of vocabulary by topic, and models of memory are all long-established. Piantadosi (2014) reviews the problem and the limitations of rank fits: https://doi.org/10.3758/s13423-014-0585-6. Serrano et al. (2009) model burstiness and topical organization: https://doi.org/10.1371/journal.pone.0005372. Madsen et al. (2005) use a Dirichlet compound multinomial for word burstiness: https://mlanthology.org/icml/2005/madsen2005icml-modeling/. Cattuto et al. (2006) give a Simon variant with an explicit memory kernel: https://arxiv.org/abs/cond-mat/0608672. Bellina and Servedio (2026) report an optimization/cognitive-constraint model and co-occurrence analyses in five languages: https://www.sciencedirect.com/science/article/pii/S0960077926014116. These results are theirs, not ours. The 2024 review cited by the problem is https://arxiv.org/html/2407.19874v1.

The contribution documented here is a reproducible **conditional** Simon test and its application to a particular fiction-to-non-fiction holdout, plus an order test that preserves all within-block content. The underlying algebra is derived below; no mathematical priority is claimed. The heterogeneous block-count model is an adaptation of an established Dirichlet–multinomial idea, not the exact 2005 model or the Serrano et al. model. The experiments do not implement or compare the 2026 optimization model or the 2006 memory-kernel model.

## 2. Baseline and analysis units

There are five training fiction works, four test fiction works by different authors, and two test non-fiction collections, all obtained from Project Gutenberg. Their sizes, exact hashes, source links, split, and word definition are in [data.md](data.md). Each work or collection is a unit; words within a work are dependent. We first fit `log(count)` against `log(rank)` for ranks 100 through 1000, unweighted least squares. This descriptive reproduction of a conventional Zipf baseline gives exponents 0.9423–1.2312 and R² 0.9928–0.9993 across the 11 works. It is not a goodness-of-fit test or evidence of an exact power law. Separately, for each work of length N and V distinct types we simulate one global Simon process, setting its innovation probability to `(V-1)/(N-1)`; its results and seeds are in `results/baseline.csv`. This calibration matches vocabulary size only in expectation.

## 3. A frequency- and first-use-conditioned Simon null

Let the observed sequence be `x_1,…,x_N`, type w have final count `n_w`, and first occur at `f_w`. Set `F={f_w}` and assume the first token introduces a type. At t≥2, Simon's process introduces a new type with probability α and otherwise copies a uniformly chosen previous token, so the probability of reusing type w is `(1-α)n_w(t-1)/(t-1)`. Word identities assigned at innovation can be regarded as fixed by the conditioning below; any separate identity distribution must depend only on the fixed innovation event/identity, not on the intervening sequence.

For a labeled sequence with V types,

\[
P(x)=C_F\,\alpha^{V-1}(1-\alpha)^{N-V}
\frac{\prod_w (n_w-1)!}{\prod_{t\notin F}(t-1)},
\]

where `C_F` collects identity-assignment probabilities that are constant under the stated conditioning. The product in the denominator ranges over repeat positions (the first position is always in F). For each word, the numerators at successive repeats are 1,2,…,n_w−1, giving the factorial. Thus **conditional on all labeled counts `n_w` and all labeled first-use positions `f_w`, every feasible sequence has the same probability**. The same conclusion holds for a deterministic, time-varying innovation schedule, since the factors at innovation and repeat times are then fixed. It does not extend automatically to innovations chosen using the detailed intervening word history, type-specific reuse propensities, finite-memory kernels, topical context, or other non-Simon processes. An i.i.d. word process also has a uniform conditional law under these same constraints, but is a different unconditional model.

Conditioning on counts alone is insufficient for Simon. For α=2/5, `AAB` and `ABA` have the same labeled counts but probabilities 6/25 and 3/25: a late innovation changes the repeat denominator. The independent checker verifies this counterexample exactly.

### Exact sampler, without burn-in or MCMC

Freeze the observed first-use sites. Process types in decreasing first-use time. For type w, uniformly select `n_w−1` currently unused repeat sites strictly after `f_w`. Its eligible-slot count is

\[
m_w=\#\{t>f_w:t\notin F\}-\sum_{v:f_v>f_w}(n_v-1).
\]

Every already allocated type v has `f_v>f_w`, so all of its repeat sites lie in w's eligible suffix. Therefore `m_w` depends only on the fixed first uses and counts, not the actual previously selected sites. Each feasible final sequence consequently has the same product probability `∏_w 1/binom(m_w,n_w−1)`. The procedure samples the exact conditional law, not an approximation to it. A Fenwick tree selects free suffix positions uniformly in `scripts/diagnostics.py`; all counts and first-use positions are validated separately. The test does not need a fitted α because conditioning removes it.

### Statistic and Monte Carlo test

Split a sequence into B=20 consecutive token blocks with nearly equal lengths `L_b`. Retain `W` word types whose final counts are between 10 and 100 inclusive. If `c_wb` is type w's count in block b, compute

\[
Q=\frac1W\sum_{w=1}^{W}
\frac{\sum_b c_{wb}(c_{wb}-1)}{n_w(n_w-1)}.
\]

It is the average, across selected types, of the fraction of ordered distinct occurrence pairs in the same block. It is not dominated by only the most frequent tokens. Each conditional simulated sequence has **exactly the same count for each identified word**, the same discovery time of each word, the same corpus length, and therefore the identical rank curve. Larger Q indicates concentration into fewer blocks. For each held-out work we make 499 independently seeded conditional draws. The one-sided Monte Carlo test uses `(1 + number of draws with Q_draw ≥ Q_observed)/500`; the 2.5%–97.5% columns below are simulation quantiles, not confidence intervals for a population of books.

## 4. A frequency-conditioned heterogeneous-rate alternative

To compare an explicitly specified alternative rather than only shuffling, let `q_b=L_b/N`. For each selected word with fixed final count n, independently draw block probabilities `θ_w ~ Dirichlet(κ q_1,…,κ q_B)` and then draw `c_w ~ Multinomial(n,θ_w)`. This produces the exact per-word count distribution

\[
P_\kappa(c_w\mid n)=\frac{n!}{\prod_b c_{wb}!}
\frac{\Gamma(\kappa)}{\Gamma(\kappa+n)}
\prod_b\frac{\Gamma(\kappa q_b+c_{wb})}{\Gamma(\kappa q_b)}.
\]

Its expected Q is `sum(q_b²)+(1−sum(q_b²))/(κ+1)`. In a count-conditioned uniform-position null the exact per-word distribution is the multivariate hypergeometric `prod_b binom(L_b,c_wb)/binom(N,n)`, and its expected Q is `sum_b L_b(L_b−1)/(N(N−1))`. The score in the table is the average, over selected types, of the log-probability under the Dirichlet–multinomial minus that under the hypergeometric. It is in nats per selected type. Estimate a single κ by maximizing the equally weighted mean of the **five training-book mean per-word log scores**; the result is κ=33.695973275. Then freeze κ for all six test works.

This is a **composite marginal occupancy model**: each word retains its actual total n, but independently generated words need not collectively fill the actual block capacities. It does not condition on first-use times and is not a full-text likelihood. Its score cannot be interpreted as a Bayes factor against the first-use-conditioned Simon process, and the words cannot be counted as independent replicates. The Q comparison is a shared observable of the two specified mechanisms, not a claim that the heterogeneous model generates the Zipf curve or identifies its cause.

## 5. Results on the six held-out works

`Q_Simon` is the conditional Monte Carlo mean; each row has 499 samples. `Q_DM` is the prediction of the single frozen training parameter. `Δscore` compares the heterogeneous and uniform-position per-word occupancy marginals. `Z_order` and `logLR_order` use the separate whole-block test defined in Section 6.

| Test work (Gutenberg ID) | Selected W | Q observed | Q Simon mean [2.5%, 97.5%] | Q DM | Δscore | Z order | logLR order |
|---|---:|---:|---:|---:|---:|---:|---:|
| *A Tale of Two Cities* (98) | 1,158 | 0.10416 | 0.05287 [0.05171, 0.05388] | 0.07738 | 2.497 | 4.39 | 3.876 |
| *Dorian Gray* (174) | 758 | 0.08187 | 0.05275 [0.05142, 0.05406] | 0.07738 | 1.029 | 6.25 | 5.735 |
| *The Time Machine* (35) | 358 | 0.09600 | 0.05391 [0.05185, 0.05623] | 0.07738 | 1.927 | 5.35 | 4.792 |
| *Alice* (11) | 352 | 0.10524 | 0.05539 [0.05311, 0.05764] | 0.07738 | 2.336 | 7.03 | 6.405 |
| *The Federalist Papers* (18) | 1,683 | 0.09377 | 0.05134 [0.05041, 0.05229] | 0.07738 | 2.408 | 7.61 | 7.070 |
| Inaugural addresses (4938) | 1,379 | 0.09568 | 0.05604 [0.05490, 0.05717] | 0.07738 | 2.265 | 6.79 | 6.269 |

For each held-out work, zero of the 499 exact Simon draws reaches the observed Q, so the computed upper-tail p is 1/500=0.002. The conservative Bonferroni bound across these six specified tests is 0.012 for each. This is evidence against the stated global reuse mechanism on these texts, conditional on the observed frequencies and first-use positions; it is not evidence against all reinforcement models. The frozen DM prediction is closer in absolute Q error in all six cases and improves the marginal log score against uniform positions, but still underpredicts Q. By frequency band the empirical Q values are consistently larger for counts 10–20 than 51–100; a single κ does not capture all heterogeneity. Full band values and all 11 works are in `results/diagnostics.json` and `results/diagnostics_output.txt`.

## 6. Ordering beyond both global counts and block composition

Define

\[
S=\frac{B}{W}\sum_w\frac{\sum_{b=1}^{B-1}c_{wb}c_{w,b+1}}{n_w(n_w-1)}.
\]

Condition on the **entire multiset of observed blocks**, including all their token sequences. A uniform random permutation of these blocks preserves the whole text's word counts, every block's length and word counts, all within-block co-occurrences, and each type's empirical dispersion across blocks. It changes block ordering and cross-boundary adjacencies. Under this conditional exchangeable-block model,

\[
\mu=E[S_\pi]=\frac1W\sum_w
\frac{n_w^2-\sum_b c_{wb}^2}{n_w(n_w-1)}.
\]

The script samples 10,000 uniform block permutations, estimates σ with their sample standard deviation, and reports `Z_order=(S_observed−μ)/σ` and the corrected upper-tail permutation p `(1+#(S_perm≥S_obs))/10001`. For all six test works the reported p is 1/10001 and Z ranges 4.39–7.61. The corrected p is a randomized conditional test result, not a guaranteed upper bound on the unknown exhaustive tail probability.

To quantify a specific ordering alternative, define, conditional on the same block multiset, `Z(π)=(S(π)−μ)/σ` and `P_1(π) ∝ exp(Z(π))` relative to uniform permutations. Its parameter β=1 is fixed, not fit on the test order. `logLR_order = Z(observed)−log(mean_perm exp(Z(perm)))` estimates the conditional log-likelihood ratio, not a likelihood for a complete text. It is positive by 3.876–7.070 nats in all six held-out works; a second independently seeded 10,000-permutation bank verifies the normalization. Symmetric Dirichlet block heterogeneity alone is exchangeable with respect to equal-size block labels and makes no ordered-adjacency preference; this diagnostic addresses a feature beyond that marginal model. It does not distinguish memory from ordered topical structure or prove anything about communicative optimization.

## 7. Analytic check, sensitivity and limits

[The reverse-sweep moment calculation](moments.md) gives an independent analytic test of the same primary statistic. It accounts for the exact competition between types for free repeat positions and evaluates a one-sided tail bound separately from the randomization tests.

An independent character scanner and arithmetic reproduce every token count, block count, rank fit, Q and reported log score. The code separately enumerates a six-sequence toy case, checks its Simon probabilities using exact rational arithmetic, tests the Fenwick sampler over 40,000 draws, and compares its Q distribution with an independently implemented set-based sampler on a 500-token Alice prefix. Every full-size sampled sequence in the independent check retains the counts and first-use times. The second block-order randomization bank uses a distinct RNG and explicit block-pair sums. See `check_output.txt` and `results/independent_output.txt` for complete output.

Post-pilot sensitivity at B=10 and B=40 is fully recorded in `results/sensitivity_output.txt` and `results/sensitivity_null_samples.npz`. All six held-out Q values exceed all 99 conditional Simon draws at each block size; the order statistic is positive in all twelve cases. The B=10 order Monte Carlo p-values range from 0.0001 to 0.0071; the B=40 values are 0.0001. These are follow-up sensitivity checks, not independent replication studies.

All source texts are historical English from one distributor. The two non-fiction works pool authors and documents, and the splitting does not isolate genre, audience, period, topic or communicative intent. Gutenberg front matter and headings remain. The fixed vocabulary threshold and tokenizer omit many rare and common words. The small number of works precludes strong population generalization, and selection/research choices were not externally preregistered. The evidence rules out only the specified conditionally global model, not preferential attachment with local memory or evolving topics. A stronger answer would fit the actual competing cognitive, efficiency, morphological and memory mechanisms to matched data, predict other independently collected languages, modalities and controlled communicative conditions, and test independent holdout corpora.
