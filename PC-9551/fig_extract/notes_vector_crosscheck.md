# Independent vector cross-check (2027-01-01)

This note records an independent extraction from the source archive of arXiv:2312.08091. The source archive was copied to `PC-9551/source_2312/2312.08091.source` and unpacked with `tar -xzf`; source hash is `273f992502d3b7f9fee5bbb6f21d7607e7900b9072a5af3bf9805297ea61d88f`. The three public PDFs used as read-only inputs have SHA-256 hashes:

- `2312.08091.pdf`: `2e7cffbb259bd4e9758ec22fa57ab26162ad74c9b09ecca2721e8eb3138eb992`.
- `2611.11953.pdf`: `a107ef54d55f31617bb0ab407bc2142cfdef5c32af9a1acf2b1579932d064f80`.
- `2509.03175.pdf`: `8184384a334eec8ab6f99fa7349cbea0cb1a4e427e7ec758dcadf13e96494f4a`.

Environment: `python3 (3.10.15)` 3.10.15, Poppler `pdftocairo` 22.02.0, qpdf 10.6.3. Commands used were:

```sh
pdftocairo -svg PC-9551/source_2312/fig3.pdf PC-9551/fig_extract/fig3.svg
qpdf --qdf --object-streams=disable PC-9551/source_2312/fig3.pdf PC-9551/fig_extract/fig3-qdf.pdf
python3 (3.10.15) PC-9551/fig_extract/extract_fig3.py PC-9551/fig_extract/fig3.svg --outcsv PC-9551/fig_extract/fig3_lines.csv --outbands PC-9551/fig_extract/fig3_bands.csv --summary PC-9551/fig_extract/fig3_slopes.csv
python3 (3.10.15) PC-9551/fig_extract/extract_supplement.py s1
python3 (3.10.15) PC-9551/fig_extract/extract_supplement.py s2
python3 (3.10.15) PC-9551/fig_extract/extract_qdf_lines.py
```

`extract_fig3.py` parses the SVG path vertices and calibrates data coordinates from the PDF tick paths (10^0,10^1,10^2 in x; y ticks 10^-1..10^-17 for velocity and 10^8,10^4,10^0,10^-4 for trace). The SVG line trace and its shaded polygon are kept separately. `extract_qdf_lines.py` independently parses numeric `m/l/S` path commands in the QDF text stream. It found fourteen mean traces (seven per panel); first-point y coordinates differ from SVG by at most 0.00161 PDF points (all differences are around 10^-3), so this is a vector-level cross-check rather than a raster estimate.

## Fig.3 slopes

OLS was performed in log10 coordinates on the nine plotted points in `2 <= k_x <= 8`, a visibly pre-roll-off interval. Mean velocity slopes for Wi = 150,120,100,95,90,85,80 were -4.140, -4.207, -4.248, -4.205, -4.209, -4.247, -4.640 (regression standard errors 0.03--0.07). Mean trace slopes were -2.183, -2.146, -2.483, -2.474, -2.543, -3.044, -3.451 (errors 0.004--0.061). The k_x=8--40 window is already dissipative/roll-off: velocity -5.88 to -7.38 and trace -3.78 to -5.27. These are digitised published curves; no DNS field was reconstructed.

The polygon envelopes are retained in `fig3_bands.csv` and pointwise log10 envelopes in `fig3_band_envelope.csv`. Mean log10 half-width over 2<=kx<=8 (Wi 150,120,100,95,90,85,80) is velocity [0.266, 0.618, 0.210, 0.335, 0.320, 0.071, 0.139] decades and trace [0.271, 0.805, 0.240, 0.412, 0.347, 0.090, 0.136] decades. The caption says one standard deviation; these values are geometric widths read from the rendered polygon and should not be treated as raw standard deviations.

## Fig.S1 and Fig.S2

For compensated Fig.S1, paths are stored in `s1_lines.csv`, `s1_bands.csv`, and `s1_slopes.csv`; fit slopes of the compensated ordinate over 2<=kx<=8 (Wi 150,120,100,95,90,85,80) are velocity [-0.140,-0.208,-0.248,-0.205,-0.208,-0.247,-0.640] and trace [+0.117,+0.155,-0.184,-0.173,-0.242,-0.744,-1.151]. Subtracting compensation powers (4 and 2.3) gives the corresponding raw slopes.

For Fig.S2, `s2_lines.csv` keeps the ensemble mean and both black instantaneous representatives. Fits in 2<=kx<=8 are: velocity ensemble -3.945 +/- 0.025, instantaneous -5.334 +/- 0.049 and -3.849 +/- 0.113; trace ensemble -2.145 +/- 0.031, instantaneous -0.335 +/- 0.235 and -2.131 +/- 0.195. Thus the ensemble trace is compatible with the published approximate -2.3 law in this interval, while one instantaneous realization is not; this is direct evidence for the paper's stated intermittent small-scale breakdown and a warning against fitting a single realization.

## Failures and limits

The first `extract_fig3.py` version classified lower panels by x range only and accidentally included temporal/phase-space paths; this produced absurd slopes (e.g. velocity -8 to -10) and was discarded. A first QDF parser written through a patch lost backslashes in `\d` regex tokens; it failed with no target segments, was corrected to `[0-9]` classes, and then produced the fourteen traces above. The SVG/QDF paths contain no raw simulation arrays or time series. Pixel/raster digitisation, raw stress divergence, front spacing, and confidence intervals beyond polygon geometry are not identifiable from these PDFs.
