# PC-14240: published-table baseline and Figure 1 audit

This is an observational audit, not a correction for selection effects and not
a reanalysis of raw HEL1OS light curves. The baseline first checks what the
authors report, then reports an exploratory association computed from their
tabulated M-class measurements. The source is Kanaujiya, Maurya & Nakariakov,
*Energy-Dependent Hard X-Ray QPP Modulation in M- and X-Class Solar Flares
Observed by Aditya-L1/HEL1OS*, arXiv:2610.39866v1, Table 1 and Figure 1.

The study includes 18 M-class events, one explicitly marked “No QPP”. At
8–11, 11–14, 14–17 and 17–20 keV, respectively, Table 1 contains 16, 16,
13 and 14 P1 measurements. P1 is the paper's label for the first detected
period, not a claim that the same physical mode has been identified in each
band. P2 is another detected periodicity. Analysis uses one P1 value per
flare in each band to avoid treating multiple components as independent
flares. The printed class is used as an ordinal M-subclass; the source does
not establish background correction for that class value.

## Findings from the published baseline

| Energy band (keV) | Table 1 P1 event count | Table P1 mean MD (%) | Table P1 median MD (%) | Fig. 1 mean MD (%) | Fig. 1 median MD (%) |
|---|---:|---:|---:|---:|---:|
| 8–11 | 16 | 4.871875 | 2.355 | 4.549444 | 2.355 |
| 11–14 | 16 | 6.763125 | 3.585 | 6.209474 | 3.585 |
| 14–17 | 13 | 8.55 | 5.08 | 7.74 | 5.08 |
| 17–20 | 14 | 13.260714 | 10.43 | 12.025294 | 10.43 |

The published conclusion calls 2.3% and 13.2% the low- and high-energy
M-class **means**. The first is not the mean of Table 1 P1, of P1+P2, or
of the Figure 1 mean panel. It is near the 2.355% median in the figure and
P1 table. The high value is approximately the Table 1 P1 mean but differs
from the figure's 12.025294%. The abstract gives 2.3% without naming its
statistic. These findings do not prove why the text or plotted samples
differ; they do mean that the claimed numerical summaries are not fully
reproduced under the available sample definitions.

The public author-source archive contains two vector plots. All 17 Table 1
P1 trajectories match one-to-one with plotted blue paths. The median plot
contains exactly those 17 paths. The mean plot contains those 17 plus three
unmatched blue paths, whose identity is unknown; its band counts are 18,
19, 16 and 17. The thick summary line in each figure is numerically the mean
or median of that panel's own paths. `audit_figure.py` independently checks
all 18 event records and all 79 P1/P2 measurement rows parsed from the PDF
against the author's TeX source, then compares the paths and marker values.
The public archive does not contain the plotting code or identify the three
unmatched paths.

The paper does not give an M-class depth–class correlation coefficient.
Hayes et al. (arXiv:2004.11775) report a different 0.67 Spearman coefficient
for QPP period versus flare duration in their GOES 1–8 Å survey. That dataset
and coefficient have not been independently reproduced here.

## New exploratory calculations

In the 16 events with 8–11 keV P1, Spearman rho for tabulated relative depth
versus printed M-subclass is **−0.55335**. A two-sided permutation test with
100,000 random permutations and seed 14240 gives p=0.02905. A flare-level
percentile bootstrap with 10,000 resamples and seed 14241 gives [−0.8601,
−0.0638]; deleting each
event in turn gives rho between −0.7113 and −0.4790. These are exploratory,
post-selection calculations, not preregistered or adjusted for the other
band/variable comparisons. Post-hoc replacing P1 by P2 where available
gives rho=−0.5295, while deleting the three largest observed depths gives
rho=−0.3961. The latter two diagnostics do not establish robustness to
unknown selection mechanisms.

Among the 13 flares with both 8–11 and 17–20 keV P1 entries, all 13 have
larger depth in the high-energy band; the two-sided sign-test probability is
0.000244 and the median high/low ratio is 4.075. This describes detection-
conditioned, paired measurements, and does not establish an intrinsic
energy dependence for all flares. The same P1 designation does not by
itself guarantee the same physical oscillation across energy bands.

The paper does not label every Table 1 oscillation by rise/peak/decay phase,
nor provide enough information to establish a same-phase subsample. It also
does not provide detection probabilities, depth uncertainties, complete
nondetections by band, durations, total flare energies or loop lengths.
The model used to identify pulsations, the varying energy-dependent
availability and unknown target population can all affect the apparent
correlation. Bootstrap and permutation calculations are conditional on the
published selected table and omit these selection and measurement effects;
the estimates must not be presented as intrinsic population relationships.

## Running the audit

The directory works without an external research snapshot. Change into this
directory first. Requires Python 3.10 or later and Poppler `pdftotext`; no
NumPy or SciPy is required. The scripts are single-process, single-threaded.
Tested with Python 3.10.12 and pdftotext 22.02.0.

```sh
# Fetch the exact pinned PDF directly and recompute (network required).
python3 analyze.py --download --write-csv .local/table1.csv --write-json results.json

# Download both the article and author's source in memory, and check the plots.
python3 audit_figure.py --download-pdf --download-source --write-json figure_audit.json

# Alternatively, use locally retained or independently downloaded copies.
python3 analyze.py --pdf .local/downloaded-2610.39866v1.pdf
python3 audit_figure.py --pdf .local/downloaded-2610.39866v1.pdf --source .local/arxiv-source
```

Both download modes succeeded when network access was permitted. Their
version-pinned SHA-256 checks fail closed on any different input. If network
is unavailable, `--pdf /path/to/2610.39866v1.pdf` and `--source
/path/to/source.tar.gz` accept local copies. The extracted CSV has one row
per observed event/band/component and a blank measurement row for the
explicit non-detection. `.local/` is git-ignored and must not be included
when redistributing results; the article carries arXiv's non-exclusive
distribution license, so neither its source nor its full table is bundled.
The checked-in JSON files contain aggregate outputs only.

The timestamped [reproduction log](REPRODUCTION_LOG.md) records the source
checks, unsuccessful attempts, data handling and interpretation boundaries.
