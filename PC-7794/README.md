# PC-7794: frequency- and discovery-conditioned tests of lexical clustering

This is a **partial result**, not a solution of the causal origin of Zipf's law. It tests a precise version of the global Simon reuse mechanism against 11 public-domain English works. On six author/genre-held-out texts, each with every word count and first-appearance time exactly conditioned on, the observed within-block concentration exceeds all 499 exact conditional Simon simulations (Monte Carlo upper-tail p = 0.002 each). A separately fitted heterogeneous-rate model predicts concentration closer to the data in all six. Shuffling entire observed blocks also shows unusually high continuity of adjacent blocks while preserving every block's vocabulary and co-occurrences. None of these observations establishes that communicative optimization, cognitive constraints, or any one alternative caused Zipf scaling.

An [analytic recurrence](submission/moments.md) also gives the conditional mean and variance of concentration. The six observed statistics lie 38.77 to 90.86 conditional standard deviations above their means. The largest one-sided variance bound evaluates to 0.000665. A separate rational enumeration checks 3,410 small cases.

The **review entry point** is [submission/solution.md](submission/solution.md), with the probability derivations, exact algorithm, all hold-out results, score definitions, scope and limitations. [submission/data.md](submission/data.md) describes texts, checksums, preprocessing and splits. The research log is [log.md](log.md); [check_output.txt](check_output.txt) gives the independent checker output. Full quantitative outputs, including individual word/block counts and Monte Carlo samples, are in [results/](results/). Earlier pilot and pre-correction results are retained there.

## Reproduce

Run in this directory with Python 3.10, NumPy 2.0.1, SciPy 1.14.1 and Numba 0.61.0. Raw source texts are deliberately not committed; `scripts/fetch.py` performs read-only downloads of the URLs listed in [data/manifest.json](data/manifest.json) and refuses bytes that differ from its pinned SHA-256. If an upstream e-book has changed, obtain the exact archived bytes with the recorded hash before running. The URLs and their public-domain-in-the-USA catalog descriptions are in the data note. No accounts or credentials are used.

```sh
export OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2 NUMBA_NUM_THREADS=2
python scripts/fetch.py
python scripts/baseline.py
python scripts/diagnostics.py
python scripts/sensitivity.py
python scripts/independent_check.py
python scripts/conditional_moments.py
python scripts/check_moments.py
```

`baseline.py` performs a descriptive rank 100–1000 fit and a Simon simulation before the diagnostics. `diagnostics.py` uses five fiction works to fit one parameter and evaluates four other fiction works and two non-fiction collections. It writes all per-word counts, scores and the randomization samples. `sensitivity.py` changes the number of blocks to 10 and 40 after the primary analysis. `independent_check.py` independently tokenizes the source text, recomputes every block count and statistic, checks the counts and first-use times in one full-size conditional sample per work, exhaustively enumerates a small Simon example, compares a separate set-based sampler, and uses a second independent permutation bank. Seed values and sample sizes are in code, the log and output files. For a non-destructive replay set `PC7794_OUTPUT` to a separate directory when running the baseline, diagnostics and sensitivity scripts.

## Prior work and scope

Piantadosi's review describes the unresolved mechanism and limitations of rank-only fits: https://doi.org/10.3758/s13423-014-0585-6. Word burstiness and context-dependent distributions are established results, not claimed as new here: Serrano, Flammini and Menczer (2009), https://doi.org/10.1371/journal.pone.0005372; Madsen, Kauchak and Elkan (2005), https://mlanthology.org/icml/2005/madsen2005icml-modeling/. Cattuto, Loreto and Servedio (2006) describe an existing memory-dependent Simon variant: https://arxiv.org/abs/cond-mat/0608672. Bellina and Servedio (2026) study an efficiency/cognitive-constraint account and co-occurrence structure: https://www.sciencedirect.com/science/article/pii/S0960077926014116. The present conditional test does **not** simulate or falsify that model or the memory-dependent variant. Claimed contributions are the documented conditional calculation and its particular open-corpus cross-check, with no claim of priority for burstiness, Dirichlet models or memory.
