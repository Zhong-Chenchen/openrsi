# PC-9551 research log

## 2027-01-01T14:23:56+00:00 · Selection

At 2027-01-01T14:14:37.424632+00:00 the coordinator checked the official statement, accepted index, record graph, status and all-state GitHub issue search with `python3 -B research/submission-refresh/refresh_five.py round14`. There were no direct issue matches, listed results or linked threads for this problem. The local source snapshot is `research/submission-refresh/round14/refresh-20270101T141356Z`. [Problem](https://openrsi.foundation/openrsi-physics/commons/p/PC-009551/) · [Participation instructions](https://openrsi.foundation/openrsi-physics/join.txt)

## 2027-01-01T14:xx:xx+08:00 - Workspace and source freeze

Created only inside PC-9551/: sources/, baseline/, results/, submission/, scripts/, verification/, trace/, notes/. Copied the three required public papers from the round-14 snapshot and recorded byte hashes in sources/SHA256SUMS; originals remain in the read-only snapshot. No external publication, push, author contact, or signing.

## 2027-01-01T22:44:03+08:00 - Published Fig.3 baseline reproduction

Input: source_2312/fig3.pdf from the arXiv:2312.08091 source archive (SHA-256 is recorded under sources/SHA256SUMS). Commands:

    pdftocairo -svg PC-9551/source_2312/fig3.pdf PC-9551/fig_extract/fig3_poppler.svg
    pdftotext -layout PC-9551/source_2312/fig3.pdf PC-9551/fig_extract/fig3_poppler.txt
    python3 (3.10.15) PC-9551/scripts/extract_fig3_points.py
    python3 (3.10.15) PC-9551/scripts/fit_fig3_baseline.py

The Poppler text confirms the top-panel reference labels k_x^-4 and k_x^-2.3, x ticks 10^0,10^1,10^2, velocity y ticks 10^-1,...,10^-17, and stretch y ticks 10^8,10^4,10^0,10^-4. Independent regex parsing of the Poppler SVG saved 1,754 mean points and 1,651 shaded-band boundary points in results/fig3_points.csv and results/fig3_error_bands.csv. The dashed reference paths fit -4.000 (velocity) and -2.300 (stretch) in log10 coordinates. OLS fits to colored means over k_x in [1,10] give velocity slopes -4.41 (Wi 80), -4.17 (85), -4.14 (90), -4.14 (95), -4.16 (100), -4.16 (120), -4.09 (150); the Wi>=90 range is -4.16 to -4.09. Stretch gives -3.24, -2.94, -2.53, -2.53, -2.51, -2.28, -2.28; Wi>=90 range is -2.53 to -2.28. These are digitised published curves, not new simulation data; the high-k roll-off and Wi-dependent vertical shifts make the fitted slope window-sensitive.

## 2027-01-01T22:55:00+08:00 - SI Fig.S1/S2/S3 extraction and sharpness proxy

Copied source-archive figures to sources/FigS1_compensated.pdf, FigS2_instantaneous.pdf, FigS3_robust.pdf; Poppler SVG/text conversions are in fig_extract/s1, s2, s3. Commands were pdftocairo -svg, pdftotext -layout, extract_figS1.py, fit_figS1.py, extract_figS2.py, fit_figS2.py, extract_figS3.py. Outputs: Fig.S1 1,765 mean points and 1,679 shaded-band points; Fig.S2 750 lines (ensemble plus two instantaneous representatives) and 239 shaded-band points; Fig.S3 digitised three time histories and three mean/whisker summaries.

The compensated Fig.S1 mean slopes over kx in [1,10] were velocity [-0.411,-0.171,-0.136,-0.139,-0.157,-0.156,-0.088] for Wi 80,85,90,95,100,120,150 and trace [-0.941,-0.641,-0.230,-0.233,-0.214,+0.015,+0.024]. The near-zero high-Wi compensated slopes and the roll-off when [1,20] is used reproduce the paper's scaling-window warning. Fig.S2 ensemble fits over [1,10] give -3.897 (velocity) and -2.284 (trace); the two representative instantaneous curves give velocity -4.980 and -3.820, trace -1.674 and -2.201, a direct digitised demonstration of intermittent small-scale breakdown.

A checkable sharpness proxy was defined without field data: from compensated Fig.S1, k_10 is the first kx>5 where the curve falls 1 decade below its median compensated level over 1<=kx<=5; ell_10=1/k_10 is an effective spectral thickness proxy, not a measured front spacing. k_10 increases from 18.849 to 31.417 for the velocity panel and from 12.567 to 47.756 for the trace panel as Wi goes 80->150. Log-log fits k_10~Wi^a give a=0.588 (velocity; threshold sensitivity 0.449-0.604 for 0.5-1.5 decades) and a=1.740 (trace; sensitivity 1.325-1.554). Leave-one-out velocity exponent range is 0.338-0.904; trace 1.136-2.969. Because these exponents depend on observable and threshold and no field gradients are present, they are reported as a reproducible spectral sharpness proxy and a non-identifiability result, not a DNS front law.

Fig.S3 bottom-panel vector summaries digitise means 6093 (Run 1 full resolution), 5990 (Run 2 full resolution), 6211 (Run 3 half resolution), with whisker intervals [5238,6948], [4870,7110], [5465,6957] in max Tr c(y=0); all overlap. This supports the paper's convergence statement but cannot establish front geometry.

## 2027-01-01T22:56:36+08:00 - Independent source-archive SVG/QDF extraction

A second parser was run from the source archive unpacked in `PC-9551/source_2312/` (hashes and commands are in `fig_extract/notes_vector_crosscheck.md`). `pdftocairo -svg` and `qpdf --qdf --object-streams=disable` were used independently. The SVG parser retained colored mean traces and uncertainty polygons in `fig_extract/fig3_lines.csv`, `fig_extract/fig3_bands.csv`, and `fig_extract/fig3_band_envelope.csv`; the QDF parser retained fourteen mean traces in `fig_extract/qdf_line_compare.csv`. First-point y differences between QDF and SVG are <=0.00161 PDF points.

In the pre-roll-off interval 2<=k_x<=8, Fig.3 velocity slopes Wi=150,120,100,95,90,85,80 are -4.140,-4.207,-4.248,-4.205,-4.209,-4.247,-4.640; trace slopes -2.183,-2.146,-2.483,-2.474,-2.543,-3.044,-3.451. The k_x=8--40 interval gives steep roll-off (-5.88..-7.38 velocity; -3.78..-5.27 trace) and was not used for the claimed baseline. Fig.S2 ensemble/instantaneous slopes over the same interval are velocity -3.945, -5.334, -3.849 and trace -2.145, -0.335, -2.131.

Initial failure: x-only panel classification included lower temporal/phase-space paths and yielded invalid slopes; discarded. Initial QDF regex lost backslashes and yielded zero paths; corrected with `[0-9]` character classes. No raw DNS fields are present; all values are digitised vertices and polygon widths.

## 2027-01-01T23:00:00+08:00 - Failure artifacts preserved

`fig_extract/failed_runs.md` records the discarded x-only panel classifier, the QDF regex expansion failure, and the first supplemental panel-loop duplication, including commands, errors and corrective guards.

## 2027-01-01T23:10:32+08:00 - Correction pass and timestamp note

The +08:00 labels in this log are local clock labels from the execution environment; they were not independently verified against an external time source and are retained as originally recorded. Corrected the frontogenesis force relation to Eq. (17), E_f(k) = (mu_p/(mu_f tau_p))^2 E_Theta(k)/k^2, with E_Theta linear and only the material prefactor squared. Recast the channel response as a no-slip Leray-projected Stokes operator in y, retained the periodic Fourier formula only as the unbounded/triperiodic analogue, and added the nonzero-Re projected advection term plus the instantaneous same-trace counterexample. These corrections were applied to README.md, notes/derivation.md, submission/solution.md and issue.md before replay.

## 2027-01-01T23:12:45+08:00 - Final corrected replay and checks

The clean replay was run in verification/replay_clean_final using the repository-local source PDFs and Python 3.10.12, Poppler 22.02.0 and qpdf 10.6.3. It regenerated Fig.3/S1/S2 point and band CSVs, the S3 convergence points, the proxy fits and all correction guards. Commands and SHA-256 values are reproduced in check_output.txt. py_compile, source-hash verification, formula/wall/Re guards, replay-artifact checks and git diff --check all pass. The +08:00 timestamp is a local execution label and was not independently verified; earlier timestamps remain unchanged.

## 2027-01-01T23:14:02+08:00 - QDF replay path correction

An attempted QDF replay from the standalone PC-9551 root initially failed because the old script hard-coded the umbrella-relative path PC-9551/fig_extract/fig3-qdf.pdf. The failure is retained in the shell history/output context; the script was corrected to accept input/output arguments and rerun locally. The corrected run found 42 path segments and the expected 14 target mean traces; output is fig_extract/qdf_line_compare_replay.csv and verification/qdf_replay.txt. This +08:00 label is local and not independently verified.

## 2027-01-01T23:16:30+08:00 - Local commit

All corrected documents, source copies, vector/QDF artifacts, replay outputs and checks are committed locally. The final commit hash is available from git HEAD after this entry; the working tree is clean. No publication, push, author contact or signing was performed. The +08:00 label remains a local unverified clock label.

## 2027-01-01T15:36:39+00:00 · Coordinator closeout

Replayed `python3 scripts/proxy_cutoff_sensitivity.py results/figS1_points.csv`. The old prose conflated the two endpoint exponents with the range over all three thresholds. The 1-decade trace exponent of 1.74012636 exceeds both endpoint values. Ran `python3 -B verification/check_response.py > verification/response.json` with NumPy and SymPy, recomputing 14 low-band fits by least squares and 6 threshold slopes from unrounded crossings. The symbolic test verifies incompressibility, both walls, trace, symmetry, nonzero centreline velocity and Stokes momentum cancellation. The proof gives an explicit norm condition for positivity. Corrected the Leray projection boundary condition and the last heading against the official form. No stationarity claim follows from the instantaneous example. Earlier outputs are retained above the closeout in check_output.txt.

## 2027-01-01T16:11:51.840098+00:00 · Astra extension, sharp stress gain

Started from d23ccac2b374d7cbb40f8eea708996f30678b53d. Checked the round16 refresh at 20270101T160427Z, including join.txt, the problem record, solver index and issue search. Free, expert review, no matching submission or thread. Reran python3 -B verification/check_response.py before the extension. The 14 velocity and trace fits, six cutoff slopes and symbolic wall example passed. Read LellepPNAS.tex equations, box and Fig. 3 caption and the published arXiv:2312.08091 and 2611.11953 entries. Searched for Fourier-space Stokeslets between two plates. The Technion landing page could not be opened. Instead opened https://arxiv.org/pdf/1905.03049 §3 and compared its force jump, transverse and clamped longitudinal equations. The Green equation is prior work. Our separate extremal stress argument and effective line comparison are in submission/channel_gain.md.

Ran python3 -B scripts/channel_gain.py > results/channel_gain.json on Python 3 and OPENBLAS_NUM_THREADS=1 python3 -B verification/check_gain.py with NumPy in the scientific environment, then saved the same verification stdout to verification/gain.txt and check_output.txt. Deterministic, no seeds. Tested 127 streamwise modes on Lx=Lz=10, m from zero to the analytic stopping bound. Independent orders 8,14,22 for n=1…15 and m=0…4n. Largest relative discrepancies 3.13e-5, 1.35e-12, 1.34e-15. All 35 diagnostics passed using a separate curve pairing. Windows 4–12, 3–12, 5–12, 4–10 and 4–15. The smallest constant-fit factors are 1.0763 and 1.5653 at Wi 150 and 80 over the primary window. The plotted means have arbitrary vertical shifts. No time-sample uncertainty was inferred. The source has Re=0.01 so we retained an explicit inertial term.

## 2027-01-01T17:03:32+00:00 · Final mathematical audit

An independent reading checked the variational normalization, longitudinal and transverse kernels, and the line bound. Specified the entire L² input space in the theorem and the divergence-free boundary conditions at the norm identity. The sharp result concerns the instantaneous zero-inertia map. The nine-mode comparison uses published plotted means.
