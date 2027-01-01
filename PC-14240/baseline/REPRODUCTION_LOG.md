# PC-14240: published baseline audit before new analysis

## 2027-01-01T12:12:35Z — source, baseline and unresolved discrepancy

The baseline precedes interpretation of any new class–depth correlation. This is
an audit of the numbers in Table 1 of Kanaujiya, Maurya & Nakariakov,
arXiv:2610.39866v1, and not a reproduction of the underlying HEL1OS light-curve
processing. No author-published class–depth correlation coefficient was found in
the paper; therefore none has been reproduced from that paper. The published
period–duration Spearman correlation 0.67 in Hayes et al. arXiv:2004.11775 is a
different GOES dataset, and we have not reproduced it.

Commands from the repository root (the commands below do not require external
data redistribution; `.local/` is ignored):

```sh
sha256sum research/submission-refresh/round11/sources/2610.39866.pdf
python3 PC-14240/baseline/analyze.py \
  --pdf research/submission-refresh/round11/sources/2610.39866.pdf \
  --write-csv PC-14240/baseline/.local/table1.csv \
  --write-json PC-14240/baseline/results.json
curl -L --fail --silent --show-error --max-time 30 \
  -o PC-14240/baseline/.local/downloaded-2610.39866v1.pdf \
  https://arxiv.org/pdf/2610.39866v1
sha256sum PC-14240/baseline/.local/downloaded-2610.39866v1.pdf
python3 PC-14240/baseline/analyze.py --download \
  --write-json PC-14240/baseline/.local/download-mode-results.json
cmp -s PC-14240/baseline/results.json PC-14240/baseline/.local/download-mode-results.json
```

The snapshot and the re-downloaded PDF both hash to
`85a67d5ba6ee2952a5052764be8e07c638a55c8c64388ee34e8f9701a36db99b`;
the two result JSONs compare equal. `--download` and `curl` initially failed
with DNS resolution inside the restricted sandbox; both succeeded on retry
with authorized network access. `pdftotext -layout -f 5 -l 6` extracts the
published table. Manual checks against PDF pages 5–6 include an entry spanning
the page boundary; the parser also verifies the expected row counts.

Under one P1 per event, Table 1 contains 18 event IDs, including one explicitly
labelled “No QPP”, with 16, 16, 13, and 14 P1 events in successive energy bands.
Our P1-only means, in percent, are 4.871875, 6.763125, 8.55, 13.260714;
the P1 medians are 2.355, 3.585, 5.08, 10.43. Including P1 and P2 as separate
components, without treating them as independent flares, gives means 4.568095,
6.284286, 7.541667, 11.703684 and medians 2.24, 3.04, 4.43, 8.43. The
manuscript reports M-class *mean* depths about 2.3% and 13.2% at 8–11 and
17–20 keV, respectively. The high-energy reported mean agrees approximately
with P1 only. The low-energy mean agrees with neither tested aggregation; it
is close to the P1 median. Thus a complete numerical reproduction of the
authors’ stated summary is **not established**. Alternative sample definitions
or an unreported analysis may explain the discrepancy; the stated text alone
does not identify its cause. Investigation of Fig. 1 and source files is in
progress; no correction has been attributed to the authors.

The author states Figure 1 displays means and medians. Initial visual
inspection placed the 8–11 keV M mean near 4.5% and median near 2.3%.
The vector-graphics audit below resolves the plotted values and reveals a
sample mismatch: visually similar P1+P2 averages are not the plotting rule.

arXiv’s abstract page labels this article under arXiv’s non-exclusive
distribution license. Accordingly no copy of the PDF or complete extracted
data is included among the files intended for redistribution. The optional
CSV and local copy of the PDF are kept in `.local/`.

## 2027-01-01T12:17:27Z — audit of both original vector figures

The author-source tarball contains the TeX and two Matplotlib figure PDFs,
but not plotting scripts or a separate data file. We verified the actual blue
paths by reading the PDF drawing commands; no OCR or hand-digitized raster was
needed. We did not infer what the unmatched trajectories represent.

```sh
curl -L --fail --silent --show-error --max-time 30 \
  -o PC-14240/baseline/.local/arxiv-source https://arxiv.org/src/2610.39866v1
sha256sum PC-14240/baseline/.local/arxiv-source
python3 PC-14240/baseline/audit_figure.py \
  --pdf research/submission-refresh/round11/sources/2610.39866.pdf \
  --source PC-14240/baseline/.local/arxiv-source \
  --write-json PC-14240/baseline/figure_audit.json
```

The source archive SHA-256 is
`24fa271e81de51084b354ed774963bf8fb7f1a84cba4bc49a379342827d3a332`.
An independent parser of `events_M.tex` agrees with the PDF parser on all
18 event metadata records and all 79 P1/P2 component rows, including
period, period uncertainty, modulation depth, band and the non-detection.
The paths use M-class blue and are compared as entire multichannel
trajectories (including the availability pattern), not only as marginal
depths. All 17 Table 1 P1 trajectories match one-to-one. In the **mean**
plot three additional blue trajectories have no matching Table 1 P1 path.
Its four channel counts are 18, 19, 16, 17 and the means recomputed from
the blue paths are 4.549444, 6.209474, 7.74, 12.025294%. The displayed
blue mean markers agree to within 0.00005 percentage points, the tolerance
of vector coordinate extraction.

The **median** plot has exactly the 17 Table 1 P1 paths, no extras; its
channel counts are 16, 16, 13, 14. Its blue markers agree, at the same
precision, with Table 1 P1 medians 2.355, 3.585, 5.08, 10.43%. Hence the
two panels encode different plotted path sets, and the stated 2.3% is close
to the low-energy plotted median, rather than either plotted or tabulated
mean. The abstract mentions the 2.3% figure without naming the statistic;
the conclusions explicitly call it a mean. The provenance and identities
of the three additional mean-plot paths, the authors' intended averaging
rule, and the reason for the text/plot mismatch remain unknown.

First attempt to parse the heavy mean line matched two error-bar/legend
paths as well and correctly failed with `Expected one heavy blue summary
path, found 3`. Constraining the match to four x-aligned channel points
resolved this and produced `figure_audit.json`. The audit is reproducible
from the pinned publicly retrievable source, without redistributing it.

## 2027-01-01T12:21:37Z — exploratory calculations and validation

After the source/figure comparison, the 8–11 keV P1 event-level rho for
relative depth versus numerical M-subclass is −0.5533481998429447 (n=16).
Our seeded 100,000-replication two-sided permutation p is 0.0290497; the
seeded 10,000-replicate event-bootstrap percentile interval is
[−0.860119, −0.063751]. All bandwise calculations, the selected-pair sign
test, and component/outlier sensitivity checks are in `results.json` and
described in `README.md`. These are post-hoc, uncorrected analyses of
selected data; phase and detection efficiencies remain unknown.

An independent SciPy 1.15.3 `spearmanr` calculation on the locally generated
CSV gives rho −0.5533481998429446; the exact `binomtest(13, 13)` gives the
same paired-sign p=0.000244140625. SciPy's default asymptotic Spearman
p=0.0261811 differs from our Monte Carlo permutation p because they use
different null calculations. No inference rests on equating them. The
exported CSV includes the 79 measured components and a blank row for the
explicit non-detection. Deliberately supplying `/dev/null` in place of either
the pinned PDF or source tarball caused the corresponding checksum check to
fail, as intended. The code's final PDF/source download modes were also
tested using authorized network access.

## 2027-01-01T12:23:07Z — standalone rerun

From this `baseline/` directory, ran the following using the retained
`.local/` source copies and then the source-free network workflow:

```sh
python3 analyze.py --pdf .local/downloaded-2610.39866v1.pdf --write-json .local/standalone-results.json
python3 audit_figure.py --pdf .local/downloaded-2610.39866v1.pdf --source .local/arxiv-source --write-json .local/standalone-figure.json
python3 analyze.py --download --write-json .local/download-mode-results.json
python3 audit_figure.py --download-pdf --download-source --write-json .local/network-standalone-figure.json
cmp results.json .local/standalone-results.json
cmp results.json .local/download-mode-results.json
cmp figure_audit.json .local/standalone-figure.json
cmp figure_audit.json .local/network-standalone-figure.json
```

All commands completed with exit code 0 on authorized network access, and
all four `cmp` calls succeeded. The initial network-mode run within the
restricted sandbox failed at DNS resolution, then succeeded with authorized
network access; the offline workflow needed no network. `.local/` contains
the downloaded article, source archive, extracted source and derived table,
and is ignored via this directory's `.gitignore`. The independent workflow
therefore does not require the external research snapshot.
