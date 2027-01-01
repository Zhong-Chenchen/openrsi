# Pre-read ridge run retained for audit

The first full ridge command used the initial `scripts/oqmd_ridge.py` revision. It was run in the PC-1910 directory with one thread

```sh
OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 python3 -B scripts/oqmd_ridge.py
```

The progress stream reported the first feature checkpoint at 25.3 seconds and the final summary at 2027-01-01T05:01:31.716250Z, with total elapsed time 123.9 seconds. The source code at that time indexed `source_y[locked_test_rows]` into `y_test` immediately after building all test features and before the two ridge fits. The test values were only used after fitting to calculate errors, pair gaps and certificates. They were not used for feature construction, fitting, alpha selection or model selection.

This ordering is a protocol flaw for a no-label prediction lock. It is retained unchanged as `oqmd_ridge_preread.py`. The five result files are preserved with their original bytes under this directory. The old summary reported development MAE 0.4078735167/0.3914053167 at 20k and 0.4131422227/0.3947063443 at 55k for composition/structure, 1,367 and 256 fixed-support pairs, 1,527 structures poor at both sizes and 23 structure-ridge structures below 0.10 at both sizes. It reported 127 persistent-poor low/high certificate pairs, zero nonempty large-gap intervals and 11 pairs below 0.10 across both sizes.

The full stdout was captured by the local tool call rather than redirected to a file. `ridge-run.txt` is a zero-byte artifact from a separate failed background launch and is not presented as the run log. The JSON and CSV hashes in `SHA256SUMS` are the reproducible record of the completed pre-read run.
