# PC-2185 research log

This is a condensed, redacted record of the research, including the unsuccessful routes that affected the analysis. Times are UTC. The underlying work used Codex with GPT-6.3 Astra (persistent) and GPT-6.1 Terra (ultra), including independent analysis sessions. The transcript of the final checks is in [check_output.txt](check_output.txt). The complete local working files include additional drafts, failed runs and partial tool-event exports.

## 2026-12-29 16:23–17:50 · Scope and pilot

Reviewed the problem, the urban gravity literature and the NYC taxi schema. A histogram of trip lengths mixes distance dependence and the number of available destinations. We switched to directed origin–destination counts with separate origin and destination effects. Direct requests for Census LODES files timed out. An attempted 2015 taxi download ended partway and we excluded it. A timestamp filter in the January pilot had initially used the following January as its upper bound. We corrected the bound to 1 February and repeated the summaries. An initial bootstrap summary had transposed axes and failed. After correcting the matrix product we ran a 29-draw pilot. The final results below use new fixed-support panels and 500 draws.

## 2026-12-30 03:31–04:52 · Baseline

Read the London comparison in #14159 and the related #14168. Matched the upstream file digests, ran the earlier verifier and independently constructed all five sets of fits and their deletions. The direct geometry URL timed out and the repository API supplied the identical geometry. At 2–50 km, Δγ was −0.133124 for separate doubly constrained models and −0.094416 for the conditional pair model. We checked 205 full or deletion samples. The age definitions differed. [Detailed baseline](london_baseline.md)

```sh
python3 -B src/verify_london_independent.py --input-dir .cache/london_14159 --output results/london_independent.json
```

## 2026-12-30 06:27–07:38 · Controls, composition and dates

April estimates changed direction across inclusion rules under the pair model. We enlarged the window to all of Q2 for 2023–2025. We held the support fixed across three filters, kept zero cells and shared the resampled dates between filters. A numerical bracket in a historical April control failed after the first monthly check. The retry and the initial traceback are linked in [the monthly analysis](temporal.md). For the quarterly analysis we recounted 33,771,806 raw records across the nine months. The 500 circular seven-day draws gave positive changes in the primary sample and negative changes in the two wider samples every time. Four replicates needed the limiting treatment of separated cells. The independent daily reconstruction and fits agreed to within 4.3 × 10⁻¹¹. See [source audit](results/q2_source_audit.json) and [draw audit](results/q2_draws_check.json).

```sh
python3 -B src/temporal_bootstrap.py --reps 500 --block 7 --seed 2185 --out results/temporal_7d.json
python3 -B src/q2_longitudinal.py --reps 500 --seed 2185 --out results/q2_7d.json
python3 -B src/q2_pair_bootstrap.py --reps 500 --out results/q2_pair_7d.json
python3 -B src/check_q2_draws.py --all --out results/q2_draws_check.json
```

Reviewed NYC ACS one-year B28002 household counts, skipping the 2020 gap. Regressing each series on time before computing correlation reduced the January association from −0.833 to −0.092. The five linked years provide limited variation beyond the trend. [Source ledger](work/b_acs/sources.md)

## 2026-12-30 06:40–07:55 · Job flows and age harmonization

The processed JT00 archive supplied 21 documented years. We stopped at 2022 because the 2023 file lineage was unclear and the 2024 request returned 404. The initial annual run stopped on unmatched 2002 jobs. We retained a constant set of 2,325 tract geometries and tabulated the omitted counts. In a secondary 96-group fit for 2010, a root solver failed. A Newton fit and iterative proportional fitting agreed within 9 × 10⁻¹². The main 64-group job comparison gave −0.132127 over 2002–2022 for the conditional pair model. An independent recount processed 52,317,512 rows. [Annual data and checks](work/a_lodes/reproduction.md)

```sh
python3 work/a_lodes/annual_lodesmap_ny.py
python3 work/a_lodes/bootstrap_lodesmap_ny.py --replicates 500 --seed 2185 --band km
python3 -B src/check_ny_jobs.py --out results/ny_jobs_check.json
python3 -B src/job_spatial.py --reps 1000 --seed 218502 --out results/job_spatial.json
python3 -B src/london_matched.py --reps 1000 --out results/london_matched.json
```

In London the age cut excluded 7,438 cross-zone 2011 workers aged 75+. The matched conditional change was −0.094958. The separate workplace-sharing outcome was sensitive to merging the City and Westminster. That outcome depends on workplace boundaries and provides a different measure of interaction.

## 2026-12-30 10:32–12:35 · London extension

Reconstructed 2011 and 2021 common-code flows. Fixed a 32-zone distance matrix and matched 963 smaller-area codes. The 2021 endpoint covers pandemic conditions. A 500-draw spatial run motivated exact evaluation of the chosen eight-block distribution. A 25-pattern pilot preceded the full enumeration. The 6,435 patterns represent 16,777,216 ordered draws. The pair estimate was +0.215799, with central range [+0.036881, +0.309197]. The independent review led to a correction for tied values in quantile mass brackets. The four reported quantile values held. [Source reconstruction](work/d_comparison/london2021/share_lite/README.md)

```sh
python3 -B src/london_2021_exact_bootstrap.py --journal results/london_2021_exact_bootstrap.jsonl --summary results/london_2021_exact_bootstrap_full.json
```

## 2026-12-31 12:54–13:13 · Final review

Rechecked the official problem page, PCR-14159, all-state GitHub search and the issue discussions. Some separate records endpoints returned 404 and bulk downloads timed out. The problem page and the accepted result agreed on the prior measurement. Rebuilt compact aggregate inputs from the checked local data using `python3 -B src/export_flow_tables.py`. We then executed every offline README command in a clean directory, refitting all London patterns and 500 New York job draws. All three commands exited 0. The taxi refit used the aggregate panels for the point estimates and the recorded draw estimates for the paired percentiles. The earlier raw recount used the complete records. [Transcript](check_output.txt) · [Raw reconstruction procedures](rebuild.md)
