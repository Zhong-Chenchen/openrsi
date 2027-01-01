# Independent audit log

Date: 2027-01-01, Asia/Shanghai. Working directory for the commands below is
the `PC-6299` repository root, unless otherwise stated. Python
3.10.12, standard library only. The thread limits shown below were set for
the data audit. All generated outputs are confined to this directory.

## Source reading

Read the saved local PDF and extracted text of arXiv:2601.14989v2: Sec. II A
(definitions of `r_s`, `Theta` and the unpolarized 2DEG); Sec. II B (PIMC
ensemble, periodic box, Ewald interaction and time-step checks); Fig. 2 and
Sec. III A (state/curve labels and reported size behavior). In particular:

```sh
pdftotext -f 5 -l 5 -layout \
  ../research/submission-refresh/round12/sources/2601.14989.pdf -
```

The figure prints N=14 and N=34 in the bottom-left legend, while the raw
file `2D_Fig2d.txt` contains just one N=14 PIMC curve. The two PDFs' SHA-256
values were independently checked using `sha256sum`, as reproduced in
README. Read arXiv:2607.11406 Sec. III B/D and Fig. 7 caption: the latter
identifies `r_s=30`, N=34 for PIMC and the 2D-HNC dielectric scheme. Read
both RODARE metadata JSON files and the actual tabulated figure curves.
Web-reader attempts to open the two HTML articles and RODARE record pages
returned internal/inaccessible errors; the source review above used the saved
public snapshots, not a successful live refresh.

## Input integrity and independent recalculation

```sh
env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  python3 -B quantum/fetch_inputs.py verify \
  --dir ../research/submission-refresh/round13/sources
```

Result: exit 0; both original-snapshot metadata documents verified and all
38 published data files verified against the manifest and source metadata.
Then ran:

```sh
env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  python3 -B quantum/independent/check_mapping.py \
  --input-dir ../research/submission-refresh/round13/sources \
  --manifest quantum/manifest.json --baseline quantum/baseline_metrics.csv \
  --output-dir quantum/independent
```

Result: exit 0; seven used input SHA-256 digests verified and all 39
baseline rows passed independent recalculation. The state A/B matched-q
linear difference is 0.0385516786686 with the conditional endpoint envelope
`[0.0368842231526, 0.0402180619636]`; no independence assumption was made.
The Fig. 7 PIMC and HNC title orders were separately checked and differ.

The command was run twice (once from the workspace root with corresponding
paths and once as shown); all five generated output files had identical
SHA-256 hashes on both runs:

```
b0e379a8222f96c4fed96021d88ce3e9b4e34e423585ee6c81d2000b4fbea572  matched_values.csv
5fcb3f6b066d57df93be1d3a900661d431c52d8c7c83acdfe76d7d5683bfdc43  mapping_comparisons.csv
f46d2742c9bf336aa21d00277e1a782e577488a9e8bcd1376fe24dd902db4d34  baseline_validation.csv
e31ef4fd6cb4b778abb0ae3f566b1b38ee11ba9c6724d95b181099eff3834626  curve_labels.csv
e22d147f04325af5cc3072a6d8e45854b10e6f6535677e0de68b5920eca16cc0  validation_summary.json
```

An additional in-memory Python check constructed equally spaced points on
the line `y=3*x-7` and asserted that both the linear and PCHIP routines
return that line at an exact node and at three interior locations. It passed.
These checks do not validate the PIMC simulation itself, estimate the
finite-size/interpolation error, or turn the reported bars into a joint
confidence interval. The runtime inputs above were supplied explicitly;
README provides a public-download command without the local snapshot path.
