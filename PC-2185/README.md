# How distance decay changed in London and New York

Chen zhong · Wuhan University · Physics Commons PC-2185 · Partial result

**Distance dependence changed in both cities. Its direction depended on the period and the flows counted.** London's 2011–2021 commute allocation became more distance-dependent on the common geography. New York job allocations moved in the other direction over 2002–2022. In the same two New York taxi quarters, including trips with different field coverage reversed the estimated change. The association between January taxi distance decay and household broadband subscriptions weakened sharply after removing a linear calendar trend.

## Results

Positive changes mean steeper decay. Each row uses one geography, distance definition and selection rule for both endpoints. The last column describes paired resampling within that row.

| Flow and period | Distance | Change in separate Poisson slopes | Conditional change for fixed directed pairs | Central 95% of paired draws for the conditional change |
|---|---|---:|---:|---:|
| London commuters, 2001–2011, published baseline | 2–50 km | −0.133124 | −0.094416 | Block jackknife SE 0.034154 |
| London commuters, 2001–2011, ages 16–74 | 2–50 km | −0.133713 | −0.094958 | [−0.130689, −0.040818] |
| London commuters, 2011–2021, ages 16+, common codes | 2–50 km | +0.323672 | +0.215799 | [+0.036881, +0.309197] |
| New York City job allocations, 2002–2022 | 2–50 km | −0.095925 | −0.132127 | [−0.309554, −0.043036] |
| NYC yellow taxis, Q2 2023–Q2 2025, primary | 1–10 mi | +0.064003 | +0.081658 | [+0.066255, +0.097238] |
| Same quarters, expanded | 1–10 mi | +0.142025 | −0.079204 | [−0.105402, −0.049943] |
| Same quarters, inclusive | 1–10 mi | +0.118530 | −0.074816 | [−0.100412, −0.046821] |

The first row reproduces Qingyun Qian's accepted London measurement. The new comparisons harmonize the earlier age range, extend the temporal analysis, and test the sensitivity of the result to flow definitions. The older New York Fed study concerned a wider 27-county region in 1980 and 2000. [Problem](https://openrsi.foundation/openrsi-physics/commons/p/PC-002185/) · [PCR-14159](https://openrsi.foundation/openrsi-physics/commons/r/PCR-14159/) · [Independent baseline](london_baseline.md) · [Age-matched results](results/london_matched.json) · [Bram and McKay](https://www.newyorkfed.org/medialibrary/media/research/current_issues/ci11-10.pdf) · [Posing review](https://arxiv.org/abs/2111.08365)

## What the comparisons measure

We fit a Poisson projection of origin–destination counts with mean `exp(a_it + b_jt − γ_t log d_ij)`. A second fit conditions on each directed cell's two-period total. Its log odds for assignment to the later period are `a_i + b_j − δ log d_ij`. The conditioning removes a persistent pair effect. Zero-total cells provide no conditional information. Changes in origin and destination totals can move the separate projections and the conditional estimate in different directions. A derivation by balancing both fitted tables to common margins explains this behavior. [Derivation](margin_transport.md) · [Numerical solver](src/dual_fit.py)

**London.** We required both endpoints to be among 963 matching middle-layer area codes and aggregated them to 32 units with fixed centroid distances. The 2021 census took place during the pandemic. Home workers and workers without a fixed workplace fall outside the geographic flow counts. Matching codes can cover different polygons. The age and area rules differ between the two decades, so the rows estimate separate contrasts. For 2011–2021 we drew eight geographic blocks with replacement, using the same multiplicities at both dates and multiplying endpoint weights. We enumerated every multiplicity vector, weighted each by its multinomial count and refit both models. This eliminates simulation error for the chosen block law. The 6,435 vectors cover 16,777,216 ordered draws. [Coverage](work/d_comparison/london2021/share_lite/report.md) · [Weights and quantiles](results/london_2021_exact_bootstrap_full.json) · [Data provenance](work/d_comparison/london2021/share_lite/SOURCES.md)

**New York jobs.** We used 21 annual files of processed LODESMap JT00 jobs and 64 fixed groups of tracts. A worker can hold multiple jobs. The exact source Census vintage is uncertain. The interval uses 500 paired eight-block draws. [Source processing](https://github.com/mitchellhenke/lodes/tree/68c5db21c67c1e04d76ca64e2021ecb8b9bbed7d) · [Annual estimates](work/a_lodes/annual_lodesmap_ny.json) · [Resampling](work/a_lodes/bootstrap_2002_2022_km_500.json)

**New York trips.** We held fixed 32,138 candidate cells between non-airport taxi zones. The primary sample requires 1–4 passengers, rate code 1 and payment code 1 or 2. The expanded sample adds payment code 0 with passenger count and rate code both missing. The inclusive sample keeps every trip passing the common time and geography rules. The expanded sample alone already reverses the sign. Across 500 paired circular seven-day block draws, the inclusive-minus-primary contrast is −0.156474 [−0.177553, −0.134444]. Both signs persist in every draw. The record fields change together, which limits attribution to an individual field. The selection analysis is exploratory. [Trip records](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page) · [Paired draws](results/q2_pair_7d.json) · [Independent recount](results/q2_source_audit.json)

**Communication.** The January primary Poisson fit on the separate 14-month support uses 32,707 cells. Its correlation with the ACS B28002 household broadband share is −0.833 across 2019 and 2021–2024, then −0.092 after projecting both variables off an intercept and calendar year. These five observations give little independent support for a communications explanation. The distance-specific probability of actual interaction between two residents and individual use of video calls remain open. [ACS source ledger](work/b_acs/sources.md) · [Household counts](results/acs_nyc_b28002.csv) · [Monthly estimates](results/temporal_7d.json)

## Reproduce

From the `PC-2185/` directory, use Python 3.10, NumPy 2.0.1 and SciPy 1.14.1. Keep Python assertions enabled.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python3 -B src/review_submission.py
python3 -B src/review_submission.py --all-spatial
python3 -B src/review_checkpoint.py
```

The first command refits the main estimates, reconstructs the weighted London quantiles and checks selected spatial draws. The second refits all 6,435 London patterns and all 500 New York job draws. Both recompute the taxi contrast from the saved 500 draw-level estimates. The third checks the monthly and quarterly estimates, independent audits and additional workplace tests. The public file `results/flow_tables.npz` contains numeric arrays only. In each model the first flow axis is time, with earlier counts first. The quarterly array adds a selection axis in primary, expanded, inclusive order. Masks identify eligible cells. Distance arrays are natural logarithms in the units above. The archive contains aggregated cell counts, with zeros outside each mask. [All-spatial output](results/submission_replay.json) · [Data preparation and raw reconstruction](rebuild.md) · [Research log](log.md) · [Local verification output](check_output.txt)

This is a V6 expert-review problem. The supplied scripts implement the authors' reproducibility checks. Source-specific conditions apply to external datasets. Original text and derived results are CC BY 4.0 and original code is Apache-2.0. Adapted from data from the Office for National Statistics licensed under the Open Government Licence v.1.0. Source: Office for National Statistics licensed under the Open Government Licence v.3.0. Contains National Statistics data © Crown copyright and database right 2012 and 2015. Contains Ordnance Survey data © Crown copyright and database right 2012 and 2015.
