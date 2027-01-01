# Inputs, field definitions and commands

From the PC-1909 root run `python -B verification/advance-replay/replay.py` to execute the 10 offline commands in a temporary copy. It checks the saved log digests and 17 selected file hashes before and after the run. Exact figure bytes and floating-point serialization depend on the recorded environment. [Full stdout and stderr](../advance-replay/standalone.log) · [Command and hash inventory](../advance-replay/manifest.json)

Run at the PC-1909 root. Python 3.10, NumPy 2.0.1, SciPy 1.14.1, orjson 3.10.11 and Matplotlib 3.8.4 were used. Set `OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1` and `OMP_NUM_THREADS=1`. The raw archive stays under ignored `sources/raw`. Primary code uses standard Python JSON. The second implementation accepts orjson or standard Python.

## Quick offline replay

```sh
python -B verification/paired/recheck.py
python -B verification/paired/summarize.py
python -B verification/paired/transport.py
python -B verification/paired/check_transport.py
python -B verification/paired/milestones.py --design
python -B verification/paired/milestones.py
python -B verification/paired/audit.py
python -B verification/paired/figure.py
```

These commands compare the independently extracted tables, regenerate the summaries and the optimal control assignment, test the cyclic assignment code exhaustively on small synthetic cases, verify the outcome arithmetic and render the figure. The design step uses the bundled, SHA-256 checked [P summary](Li15Si4_02_p_summary.txt) from the [public archive](https://storage.googleapis.com/gresearch/crystal-relaxations/Li15Si4_02_p/summary.txt) for initial volumes. Use a disposable copy if retaining file modification times matters. The full raw-data procedure below regenerates the underlying extractions.

## Data provenance and complete replay

The [Cheon et al. public archive](https://arxiv.org/abs/2012.02920) supplies the summary fields and frames. Follow the [five-batch instructions](../li15_budget/coordination_README.md) to obtain the following two summary inputs. Their SHA-256 values and published counts are in [source_baseline.txt](../li15_budget/source_baseline.txt). The initial 46 objects come from the [23-pair manifest](../trajectory_followup/selection.csv). Additional files use the exact GCS paths in [inventory.csv](inventory.csv) restricted to both arms for paired starts and B only for other usable B starts. The 1,513 new objects total 8,378,549,917 bytes. All checked URLs, generations, lengths, GCS checksums, download attempts and SHA-256 hashes are recorded in [acquisition.jsonl](acquisition.jsonl), [prefetch.jsonl](prefetch.jsonl) and the [original events](../trajectory_followup/fetch_events.jsonl). Prefetch accelerated one run and can be omitted on replay.

```sh
mkdir -p sources/raw
curl -fsSL https://storage.googleapis.com/gresearch/crystal-relaxations/Li15Si4_02/summary.txt -o sources/raw/Li15Si4_02_summary.txt
curl -fsSL https://storage.googleapis.com/gresearch/crystal-relaxations/Li15Si4_02_p/summary.txt -o sources/raw/Li15Si4_02_p_summary.txt
python -B verification/trajectory_followup/fetch.py
python -B verification/paired/acquire.py --fetch --workers 4
python -B verification/paired/align.py --phase original --workers 2
python -B verification/paired/align.py --phase recoveries --workers 2
python -B verification/paired/align.py --phase full --workers 2
python -B verification/paired/recheck.py --raw --workers 3
python -B verification/paired/summarize.py
python -B verification/paired/transport.py --raw --workers 2
python -B verification/paired/check_transport.py --raw --workers 2
python -B verification/paired/milestones.py --design
python -B verification/paired/milestones.py --raw
python -B verification/paired/audit.py
python -B verification/paired/figure.py
```

Record retrieval appends timestamped events. The downloader verifies complete objects and resumes partial downloads. Re-run it on a transient missing-object error. `align.py` caches each measurement in `sources/raw/paired-cache` with input and code digests. A fresh clone starts with an empty cache. The retrieval log is evidence of what was obtained, while numerical data should be compared per row with floating tolerance. The timestamp and network-attempt histories naturally vary.

## Reading the tables

- `inventory.csv` covers every B identifier. `paired` means both statuses allow full trajectory comparisons, `policy` means B alone is usable, and `prior` marks the earlier sample. `p` is B.
- `full.csv` contains file hashes, reported path lengths, alarms, initial agreement, first movement and first mismatch summaries. `early` uses updates 1 to 50 on complete windows. `whole` uses common support, `last` its final update and `end` the two terminal frames. `equal` and `twice` index A at t and 2t. `after1000` compares B frame 1,000 to its own terminal frame and `cap1000` compares A termination to B frame 1,000. Distances are Å, force RMS uses eV/Å, and the absolute energy difference uses eV/atom. The cell norm is relative and volume uses the absolute natural-log ratio. Missing numeric fields indicate an inapplicable or unavailable measurement. A blank detection means no qualifying window.
- `independent.csv` recomputes the central fields from raw trajectories and adds the two-block flag. `original.csv`, `recoveries.csv` and `partial.csv` preserve development stages. `transitions.csv` includes all window denominators, strata and unfavorable outcomes. `replay.csv` and `payouts.csv` record every action and its accumulated cost.
- `transport.csv` has two queries per paired start. Each `lb` is the smallest lower bound over A, `ub` the best explicit unshifted, index-matched correspondence. The two optima can occur at different frames. `aligned` fixes A at the nominal double step for the shared query or its terminal frame for the terminal query. Energy and volume minima are separate comparisons. `transport-groups.csv` contains the three threshold sweeps.
- `matches.csv` records the optimal control assignment and ratios. `milestones.csv` uses zero-based update numbers, while alarm times are one-based frame counts. `firsts.csv` reports the earliest observed qualifying milestone. `milestone-summary.csv` counts pairs with comparable observations.
- The raw SiO2 validation data, proxy definitions and separate checks are in the [trajectory package](../trajectory_followup/README.md). No proprietary DFT engine is needed for the archive calculations.
