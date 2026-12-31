# NYC LODESMap reproducibility and file inventory

The scripts in this directory expect the PC-2185 project layout. Run the commands below from the `PC-2185/` directory on Linux. The scripts pin their own process to one available CPU core. For the recorded run, Python was 3.10.15 with NumPy 2.0.1, SciPy 1.14.1, PyArrow 18.0.0, pandas 2.2.3, GeoPandas 0.13.2, Shapely 2.0.6, pyproj 3.6.1, openpyxl 3.1.5, Fiona 1.8.21, GDAL 3.4.1 and PROJ 9.3.0.

## Inputs

- `lodesmap_inputs.json` lists 25 static Parquet URLs with byte counts, row counts and SHA-256 values. The 21 NY residence-state files for 2002–2022 are the annual series. NY workplace-state and Illinois residence-state files for 2019 and 2022 support the pilot cross-checks. Together they contain 442,414,493 bytes. Their source is the third-party LODESMap aggregate, described in `lodesmap_pilot.md`.
- `.cache/opportunity_nyc_tracts_2020_simplified.geojson` is the separately acquired NYC geometry, 4,163,740 bytes, SHA-256 `a7c747bedc37fefc67ddeb14a68edf3c6812b71c81d31c28d0d5594c95a7ea33`. It is a processed third-party GeoJSON. The source project and the unresolved redistribution license are documented in `../../opportunity_data.md`. Its Git blob is `14056f58f701bc5dba80612e0654cae4f8d1b401` in the pinned source project.
- `lodesmap_ny_2022_home_head.txt`, `lodesmap_ny_2022_work_head.txt` and `lodesmap_il_2022_home_head.txt` retain the observed HTTP status, date, last modification time, length and ETag used by the 2022 validation script.
- The reusable model code lives in `src/verify_london_independent.py`, `src/pair_effects.py`, `src/independent_audit.py` and `src/od_gravity.py`. The pilot scripts import these project files.

Acquire the pinned geometry if it is absent, then verify the expected bytes. The LODESMap downloader verifies all saved sizes, hashes, row counts and expected columns before using or accepting a file. It leaves the original acquisition log untouched. If a server object has changed, the saved SHA-256 check fails.

```sh
mkdir -p .cache
curl -fsSL -H 'Accept: application/vnd.github.raw+json' \
  -o .cache/opportunity_nyc_tracts_2020_simplified.geojson \
  'https://api.github.com/repos/Tomasp371/nyc-affordability-atlas/git/blobs/14056f58f701bc5dba80612e0654cae4f8d1b401'
printf '%s  %s\n' \
  a7c747bedc37fefc67ddeb14a68edf3c6812b71c81d31c28d0d5594c95a7ea33 \
  .cache/opportunity_nyc_tracts_2020_simplified.geojson | sha256sum -c -

export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PROJ_NETWORK=OFF
export TMPDIR="$PWD/work/a_lodes"
python3 work/a_lodes/download_lodesmap_ny.py
```

## Model and audit commands

These commands write their outputs under `work/a_lodes/`. Preserve any original run outputs before repeating them in the same directory. `coarse_lodes_2019_2022.py` without `--jackknife` creates the pilot file required by the annual run.

```sh
python3 work/a_lodes/validate_lodesmap_2019.py
python3 work/a_lodes/validate_lodesmap_year.py --year 2022
python3 work/a_lodes/coarse_lodes_2019_2022.py
python3 work/a_lodes/coarse_lodes_2019_2022.py --jackknife
python3 work/a_lodes/annual_lodesmap_ny.py
python3 work/a_lodes/endpoint_lodesmap_jackknife.py
python3 work/a_lodes/opportunity_step_sensitivity.py
python3 work/a_lodes/opportunity_step_group7.py
python3 work/a_lodes/verify_offset_equivalence.py
python3 work/a_lodes/bootstrap_lodesmap_ny.py --replicates 500 --seed 2185 --band km
```

The original annual run took 110.5 s and peaked at 347,068 KiB RSS. The 500-replicate bootstrap took 387.8 s and peaked at 284,076 KiB RSS. Both used one CPU. Their recorded annual matrix SHA-256 is `d9248a5874f8cc680940421ebfe090ca2c55073d9d9191e2727348e8a80a51db`. Model results include floating-point estimates, so comparisons across different native library versions should use stated numerical tolerances as well as hashes.

A separate reconstruction used copied relative-path scripts and links to the existing, hash-verified raw inputs and project source. It reproduced 248 annual model quantities and all 108 spatial-deletion quantities exactly. The rebuilt matrix had the same SHA-256 as the recorded matrix. A new 10-draw bootstrap matched the first ten draws and estimates of the 500-draw run. `rebuild_verification.json` records the comparison, and `verify_rebuild.py` compares the output directories of an original and a candidate run. The bootstrap trial can be generated with `python3 work/a_lodes/bootstrap_lodesmap_ny.py --replicates 10 --seed 2185 --band km`, then checked with `python3 work/a_lodes/verify_rebuild.py ORIGINAL_OUTPUT_DIR CANDIDATE_OUTPUT_DIR`. The reconstruction used existing input links, so the local check verifies the hashes and computations without exercising a new network download.

## Generated files

The annual command rebuilds the array archive in the working directory. The public snapshot includes annual model outputs and aggregated endpoint matrices. The raw data and third-party geometry remain external inputs.
