# Preparing the analysis matrices

Run from the `PC-2185/` directory. The primary offline entry point is `python3 -B src/review_submission.py --all-spatial` and uses only NumPy and SciPy. For an optional raw rebuild, work in a second checkout, keeping the recorded results for comparison. The raw stages used Linux, Python 3.10.15, NumPy 2.0.1, SciPy 1.14.1, pandas 2.2.3, PyArrow 18.0.0, GeoPandas 0.13.2, Shapely 2.0.6, pyproj 3.6.1, openpyxl 3.1.5, Fiona 1.8.21 and pyshp. Set the four numerical thread limits from README.md. Use fresh paths for resumable outputs. SHA-256 values in the source ledgers identify the specific vintages analyzed.

## London

Place the original three benchmark files under `.cache/london_14159/` as specified in the [baseline ledger](london_baseline.md). Additional files are listed below.

| Input | Destination |
|---|---|
| [Population workbook](https://data.london.gov.uk/download/e5mlg/123f15f8-12e5-47e1-bf58-6dd16ab859af/historical-census-tables-2011.xlsx) | `.cache/london_14159/historical-census-tables-2011.xlsx` |
| [Geographic crosswalk](https://data.london.gov.uk/download/2og0w/4435e90b-37ba-4fbc-a474-867422f39f83/2011%20_OA-LSOA-MSOA-LA.csv) | `work/d_comparison/cache/london_msoa/lookup.csv` |
| [WU02EW v2](https://s3-eu-west-1.amazonaws.com/statistics.digitalresources.jisc.ac.uk/dkan/files/FLOW/wu02ew_v2/wu02ew_v2.zip) | `work/d_comparison/age_audit/cache/wu02ew_v2.zip` |

```sh
python3 -B src/verify_london_independent.py --input-dir .cache/london_14159 --output .cache/baseline.json
python3 -B src/london_matched.py --reps 1000 --out .cache/age_matched.json
python3 -B work/d_comparison/london2021/share_lite/replay_common.py --analysis work/d_comparison/london2021/review/inputs/analysis.json
```

The age check re-reads WU02EW and verifies the released borough totals against the independent aggregation. The continuous age-matched perturbations use eight Dirichlet(1) block weights multiplied by eight, seed 218502. The 2011–2021 comparison uses discrete block multiplicities. The supplied derived `analysis.json` contains the fixed distances, zone order and block indices. The [geography and flow instructions](work/d_comparison/london2021/share_lite/README.md) specify how to rebuild the common-code matrix using the 2011 and 2021 boundaries, WU02EW and 120 [ONS chunks](work/d_comparison/london2021/share_lite/inputs/chunks.json). Use the supplied analysis file for the external analysis argument. The recorded common flow table is supplied under both the original working path `work/d_comparison/london2021/common_msoa/results/flows.json` and the portable package. Source limitations and attributions appear in the [ledger](work/d_comparison/london2021/share_lite/SOURCES.md).

## New York jobs

Follow the [download and annual model instructions](work/a_lodes/reproduction.md) to rebuild the grouped matrix archive from the [pinned Parquets](work/a_lodes/lodesmap_inputs.json) and the separate geometry file. Move the recorded `results/ny_jobs_check.json` to a reference location before the following command so the recount starts with an empty journal.

```sh
python3 -B src/check_ny_jobs.py --out results/ny_jobs_check.json
```

The recount writes the yearly 64-zone arrays in `.cache/ny_job_recount/`. A site mirror or a file vintage can change, so an external rebuild requires the specified bytes. The analysis used the processed 2002–2022 files. The offline full refit regenerates the eight-block draw sequence from the archived seed and checks each result against the original 500 draws.

## New York trips and broadband

Fetch January and April for 2019–2025 and May and June for 2023–2025 using the URLs in the [main manifest](results/tlc_input_manifest.json) and [extension](results/tlc_q2_extension_manifest.json). Store files under `.cache/yellow_tripdata_YYYY-MM.parquet`. Save the [taxi zone archive](https://d37ci6vzurychx.cloudfront.net/misc/taxi_zones.zip) as `.cache/taxi_zones.zip` and extract it under `data/geo/` so the shapefile is `data/geo/taxi_zones/taxi_zones.shp`. Keep the historical OD reference files for count checks.

```sh
python3 -B src/validate_tlc_inputs.py
python3 -B src/validate_tlc_inputs.py --manifest results/tlc_q2_extension_manifest.json --years 2023 2024 2025 --months 5 6
python3 -B src/selection_common_support.py
python3 -B src/tlc_panel.py --out results/tlc_panel.json
python3 -B src/q2_panel.py
python3 -B src/check_q2_draws.py --all --out .cache/refit_all_q2.json
```

The last command independently regenerates the date weights and refits all 500 paired replicates from the reconstructed daily tables. Its reference outputs are `results/q2_7d.json` and `results/q2_pair_7d.json`. For the original estimator in a fresh copy, move those two outputs to a reference directory first, then run

```sh
python3 -B src/q2_longitudinal.py --reps 500 --seed 2185 --out results/q2_7d.json
python3 -B src/q2_pair_bootstrap.py --reps 500 --out results/q2_pair_7d.json
```

We draw 13 circular seven-day blocks from each 91-day quarter with NumPy PCG64 seeded by [2185, year, 2, 91, 7]. The samples share dates within each year. Monthly fits use the intersection of positive endpoint margins over the first 14 months, and quarterly fits use all 20 months. The [ACS source ledger](work/b_acs/sources.md) identifies the annual B28002 rows for place 1600000US3651000. Divide column 004 by column 001. The year field preserves the 2020 gap. The data table with margins is [here](results/acs_nyc_b28002.csv).

## Collect the compact inputs

After completing the three raw stages, run `python3 -B src/export_flow_tables.py` in the rebuild copy. The program constructs `results/flow_tables.npz`. Compare numerical arrays and fitted outputs across environments, since archive metadata can affect binary hashes. The final review regenerated this archive from existing source caches, then checked a clean export. The raw acquisition stages rely on the external providers.
