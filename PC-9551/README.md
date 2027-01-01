# PC-9551: Origin of the paired streamwise spectra in purely elastic channel turbulence

This repository contains a reproducible partial result for Physics Commons PC-9551. It starts from the source archive of Lellep, Linkmann and Morozov, Purely elastic turbulence in pressure-driven channel flows (arXiv:2312.08091), and checks the published Fig.3, Fig.S1, Fig.S2 and Fig.S3 curves with two independent vector parsers. It then derives the low-Reynolds-number Stokes response and states exactly which channel observable can and cannot be compared with the frontogenesis theory of Rosti and Mazzino (arXiv:2611.11953).

The result is an audit and an identifiable new check, not a new DNS data set. The source archive contains figures and the SI but no channel field snapshots. All numerical values below are digitised vertices or polygon widths from those published figures and are labelled that way.

## Sharp response in the channel

The [sharp line gain and stationary projected budget](submission/channel_gain.md) give an exact stress-to-velocity bound with both walls. With material prefactor a=(1−β)/(β Wi), the midplane streamwise power E(k) satisfies E(k) ≤ a² D(k)/(3√6 k), where D is the wall-integrated deviatoric conformation power. The constant is asymptotically optimal. On the actual period-10 grid, the scaled optimal gain varies by less than a factor of 1.030 across the nine fitted modes. By comparison k² E/S_c varies by factors 2.423 and 2.450 at Wi=85 and 80 in the published means. Only the within-curve shapes are used. The theorem concerns the Stokes component. Quantifying the source DNS acceleration correction and the individual nonlinear terms requires field data.

    python3 -B scripts/channel_gain.py > results/channel_gain.json
    OPENBLAS_NUM_THREADS=1 python3 -B verification/check_gain.py

## Result

The paper reference paths in Fig.3 have slopes -4.000 for the streamwise velocity spectrum and -2.300 for the trace spectrum. A Poppler SVG path parser and an independent QDF parser agree on fourteen mean traces; the first-point y coordinates differ by at most 0.00161 PDF points. In the pre-roll-off interval 2 <= kx <= 8, the vector fits are:

- velocity, Wi = 150, 120, 100, 95, 90, 85, 80: -4.140, -4.207, -4.248, -4.205, -4.209, -4.247, -4.640;
- trace(c'), in the same Wi order: -2.183, -2.146, -2.483, -2.474, -2.543, -3.044, -3.451.

For Wi >= 90, the digitised velocity interval is [-4.248, -4.140] and the trace interval is [-2.543, -2.146] in that window. The 8 <= kx <= 40 window is already rolling off: velocity slopes are about -5.88 to -7.38 and trace slopes about -3.78 to -5.27, so it is excluded from the baseline claim.

The Fig.S2 ensemble fits over 2 <= kx <= 8 are -3.945 +/- 0.025 for velocity and -2.145 +/- 0.031 for trace. Two representative instantaneous curves give velocity -5.334 +/- 0.049 and -3.849 +/- 0.113, and trace -0.335 +/- 0.235 and -2.131 +/- 0.195. A single instantaneous realization therefore does not define the ensemble exponent, matching the published statement about intermittent small-scale breakdown.

A low-Reynolds-number Fourier projection gives, for nonzero modes in an unbounded or triply periodic domain,

~
  beta k^2 vhat_i = (1-beta)/Wi * i P_iell(k) k_j c-hat'_{ell j},
  P_iell = delta_iell - k_i k_ell/k^2.
~

For the actual channel, only x and z are periodic. The exact instantaneous Re=0 statement is a no-slip Stokes solve: beta A_S u' = (1-beta)/Wi P_NS(div c'), where P_NS is the Leray projection onto solenoidal fields with zero normal trace and A_S=-P_NS Delta has a no-slip domain. Each (kx,kz) block is a y-dependent boundary-value problem; the scalar k^2 inverse above is only its unbounded/triperiodic analogue. At nonzero Re, the projected equation also contains Re P_NS(partial_t u' + u dot grad u'), so the response is not instantaneous. If the active tensor component and its angular factor track the trace over a scaling interval, the velocity power acquires k^(-2) relative to the active stress power. This makes velocity k^(-4) broadly consistent with an active stress near k^(-2). It does not make the channel trace spectrum an active-stress spectrum. A periodic-x, no-slip-y counterexample is obtained from a divergence-free velocity u=(partial_y psi,-partial_x psi,0), with psi=y(1-y^2)^2 cos(kx), and an added traceless anisotropic stress chosen as -beta Wi/(1-beta) times (grad u + grad u^T); its divergence cancels the viscous term instantaneously while the centreline velocity is nonzero. Adding a sufficiently large isotropic positive background makes the conformation positive definite without changing its trace fluctuation. This tests only instantaneous Stokes identifiability, not constitutive evolution or a statistically stationary solution.

The frontogenesis paper's Eqs. (16)-(20) predict a different triplet: the shell-integrated square-root-conformation spectrum E_p(B) with B = C^(1/2) scales as k^(-3/2), the solenoidally active stress spectrum E_Theta scales as k^(-2), and the shell-integrated velocity spectrum E_f scales as k^(-4). Its Eq. (17) is E_f = (mu_p/(mu_f tau_p))^2 E_Theta/k^2; the square is only on the prefactor. PC-9551 Fig.3 instead uses a centre-plane, one-dimensional line spectrum of Tr c'(kx,y=0,kz) integrated over kz. Total trace, trace fluctuation, B shell spectrum and active stress shell spectrum are different observables. No channel field gradients are available to test front normals, front spacing, or the local amplitude-thickness exponent directly.

The reproducible sharpness check uses compensated Fig.S1 only. Define k10 as the first kx > 5 where a compensated curve is one decade below its median level over 1 <= kx <= 5, and define ell10 = 1/k10 as an effective spectral thickness proxy. Across Wi = 80 to 150, k10 rises from 18.849 to 31.417 for velocity and from 12.567 to 47.756 for trace. Log-log fits give k10 proportional to Wi^0.5876 for velocity and Wi^1.7401 for trace. Thresholds of 0.5, 1 and 1.5 decades give exponents 0.4485, 0.5876 and 0.6042 for velocity and 1.5542, 1.7401 and 1.3248 for trace. These are spectral cutoff proxies, not measured front spacing; their different observable dependence is itself an identifiability limit.

The Fig.S3 vector summaries at Wi=150 digitise means 6093 (full-resolution Run 1), 5990 (full-resolution Run 2), and 6211 (half-resolution Run 3) for max Tr c(y=0), with overlapping whisker intervals [5238,6948], [4870,7110], and [5465,6957]. This reproduces the paper's convergence evidence for the scalar statistic while leaving front geometry untested.

## Files

- submission/solution.md is the full written answer, derivation and limits.
- notes/derivation.md gives the projected Stokes equations, the active-stress distinction, the frontogenesis comparison and the trace counterexample.
- sources/SHA256SUMS records the source digests.
- fig_extract/ contains both vector parsers, derived tables and cross-check notes.
- results/ contains digitised points, uncertainty polygons, slope tables, sharpness tables, convergence points and hashes.
- scripts/ contains standalone extraction, fitting and replay scripts.
- verification/replay_clean/ contains an independent clean replay of the main digitisation scripts.
- log.md records timestamps, inputs, commands, environment versions, failed attempts, results and limitations.

## Reproduce

The independent numerical and symbolic checks only need Python, NumPy, SymPy and the extracted CSV tables. Run `python3 -B verification/check_response.py` and compare the output with `verification/response.json`. This rechecks all 14 Fig. 3 fit slopes, fits the three cutoffs at full precision and checks the wall example. The historical fit_cutoff_scaling.py uses three-decimal tabulated cutoffs. Its small rounding differences are retained in the original transcript.

Run from the root of this repository with Python 3.10 or later, NumPy, Poppler (pdftocairo and pdftotext), and qpdf available. The derived tables suffice for the checks above. To regenerate the digitization from the source, use the following commands from the study directory. The first step can also use a local copy of the same archive.

~~~sh
mkdir -p source_2312 fig_extract/s1 fig_extract/s2 fig_extract/s3 verification/replay_clean
curl -fL https://arxiv.org/e-print/2312.08091 -o sources/2312.08091.source
echo '273f992502d3b7f9fee5bbb6f21d7607e7900b9072a5af3bf9805297ea61d88f  sources/2312.08091.source' | sha256sum -c -
tar -xf sources/2312.08091.source -C source_2312 fig3.pdf methods_fig2.pdf methods_instantaneus_spectra.pdf fig_robust.pdf
pdftocairo -svg source_2312/fig3.pdf fig_extract/fig3.svg
qpdf --qdf --object-streams=disable source_2312/fig3.pdf fig_extract/fig3-qdf.pdf
pdftocairo -svg source_2312/methods_fig2.pdf fig_extract/s1/FigS1.svg
pdftocairo -svg source_2312/methods_instantaneus_spectra.pdf fig_extract/s2/FigS2.svg
pdftocairo -svg source_2312/fig_robust.pdf fig_extract/s3/FigS3.svg
~~~

~~~sh
mkdir -p verification/replay_clean
pdftocairo -svg source_2312/fig3.pdf verification/replay_clean/fig3.svg
pdftotext -layout source_2312/fig3.pdf verification/replay_clean/fig3.txt
python3 scripts/extract_fig3_points.py verification/replay_clean/fig3.svg verification/replay_clean/fig3_points.csv verification/replay_clean/fig3_bands.csv
python3 scripts/fit_fig3_baseline.py verification/replay_clean/fig3_points.csv
python3 scripts/extract_figS1.py fig_extract/s1/FigS1.svg verification/replay_clean/s1_points.csv verification/replay_clean/s1_bands.csv
python3 scripts/fit_figS1.py verification/replay_clean/s1_points.csv
python3 scripts/extract_figS2.py fig_extract/s2/FigS2.svg verification/replay_clean/s2_points.csv verification/replay_clean/s2_bands.csv
python3 scripts/fit_figS2.py verification/replay_clean/s2_points.csv
python3 scripts/proxy_cutoff.py verification/replay_clean/s1_points.csv > verification/replay_clean/proxy_cutoff.txt
python3 scripts/proxy_cutoff_sensitivity.py verification/replay_clean/s1_points.csv > verification/replay_clean/proxy_cutoff_sensitivity.txt
python3 scripts/fit_cutoff_scaling.py verification/replay_clean/proxy_cutoff.txt
python3 scripts/extract_figS3.py fig_extract/s3/FigS3.svg verification/replay_clean/figS3_timeseries_points.csv
~~~

The independent primary parser is run with:

~~~sh
python3 fig_extract/extract_fig3.py fig_extract/fig3.svg --outcsv results/fig3_vector_lines.csv --outbands results/fig3_vector_bands.csv --summary results/fig3_vector_slopes.csv
python3 fig_extract/extract_qdf_lines.py
python3 fig_extract/extract_supplement.py s1
python3 fig_extract/extract_supplement.py s2
~~~

The QDF and SVG first-point comparison is in fig_extract/qdf_line_compare.csv. The primary results table is results/core_results.csv and the exact byte hashes of the copied public inputs are in sources/SHA256SUMS.

## Source and interpretation limits

The opened PC page classifies the problem as free and partially resolved, with expert review and no checking program. The source paper defines c = <c(y)>_{x,z,t} + c' and uses Tr c' in the nonzero-kx line spectrum. At kx > 0, subtracting the laminar/mean profile changes no Fourier coefficient, but the zero mode and total-trace observables remain distinct. The 2611.11953 front test requires B gradients, strain eigenvectors, active stress and Lagrangian histories; none are in the channel source archive. Accordingly, this repository reports a spectral consistency check, a cutoff proxy and a clear non-identifiability boundary rather than a frontogenesis proof in a channel.

## Opened sources

- Official problem: https://openrsi.foundation/openrsi-physics/commons/p/PC-009551/
- Participation instructions: https://openrsi.foundation/openrsi-physics/join.txt
- Lellep, Linkmann and Morozov, Purely elastic turbulence in pressure-driven channel flows: https://arxiv.org/abs/2312.08091
- Rosti and Mazzino, Elastic frontogenesis sets the spectra of smooth elastic turbulence: https://arxiv.org/abs/2611.11953
- Lellep, Linkmann and Morozov, Narwhals and their blessings: exact coherent structures of elastic turbulence in channel flows: https://arxiv.org/abs/2509.03175

All listed sources were opened as local text/PDF copies from the recorded round-14 requests before use. No unpublished fields, cache files or external results are required.

## Reproduction record

The [work log](log.md) preserves the order of the experiments, including earlier attempts. Historical research paths and commit IDs refer to the local development archive. The commands above apply to this version. Run `sha256sum -c SHA256SUMS` before regenerating files.
