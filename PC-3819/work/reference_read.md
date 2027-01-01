# Reference-paper reading record

This file records the required direct reads before modelling. The pinned PDFs and extracted text were opened from a caller-supplied local cache; URLs and SHA-256 request records are in that snapshot's requests.jsonl.

## 2412.19665

Title in the opened PDF/text: Standardizing reverberation-mapped H-alpha and H-beta active galactic nuclei using radius-luminosity relations involving monochromatic and broad H-alpha luminosities. The abstract/text states a homogeneous 41-AGN sample with both H-alpha and H-beta lags, 0.00415 <= z <= 0.474; the final sample is 41 after one object lacks L5100 (text lines 183-191 and 425-430). Lags are rest-frame and redshifts are corrected for peculiar velocities. The data section says luminosities printed in Table I are reference values from H0=72, Omega_m=0.3, but the analysis uses measured fluxes and recomputes luminosity distances (text lines 197-207 and 419-424).

The opened methodology (text lines 425-511) defines log10(tau/day) = beta + gamma log10(L/10^44 erg s^-1), L=4 pi D_L^2 F, and the Gaussian log likelihood with sigma_tot^2 = sigma_int^2 + sigma_logtau^2 + gamma^2 sigma_logF^2. It explicitly uses the upper lag error if the prediction is above the observation and the lower error otherwise, fixes H0=70 and Omega_b=0.05 for RM-only fits, and simultaneously fits cosmology and R-L parameters. This is the same error/cosmology convention implemented in the 2512 baseline audit. The source emphasizes that the homogeneous sample has weaker, broadly consistent cosmological constraints than the heterogeneous 118 H-beta compilation.

## 2305.08179

Title in the opened PDF/text: Cosmological implications of X-ray detected reverberation-mapped quasars. The opened paper uses 58 X-ray detected Mg-II RM QSOs (21-source quality subsample), rest-frame Mg-II lags and luminosity ranges given in its Table 1 (text lines 267-280). It computes luminosity distances from fluxes and simultaneously fits the R-L and X-ray/UV relation parameters across flat/nonflat Lambda-CDM, XCDM and phi-CDM, rather than freezing a reference-cosmology luminosity. Its Eq. (1)-(3) distance convention and Eq. (4)-(7) R-L distance construction are visible in the extracted text around lines 282-335.

The paper's central relevant caution is that luminosity-distance offsets between R-L and X-ray/UV indicators can be biased by wavelength-dependent extinction. It derives the offset and extinction terms in Eqs. (8)-(10) (text lines 379-430) and reports the observed offset distributions and asymmetric uncertainties in Tables 2-4/results. This supports treating a paired indicator offset as a measured diagnostic with propagation uncertainty, not as direct evidence for cosmological acceleration.

## Scope for PC-3819

Neither reference supplies a row-level crosswalk between the 118-source 2112.00052 table and the 113-source Average Scheme table in 2512.13345. The present baseline parser therefore matches only exact source names/redshifts when a later crosswalk is built; near-redshift guesses are prohibited. The 2412.19665 and 2305.08179 methodology reads are retained as context for rest-frame lag handling, flux-based luminosity recomputation, asymmetry, and offset interpretation, not as additional PC-3819 data.
