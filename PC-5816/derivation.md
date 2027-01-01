# Derivation and identification limits

## Reproduction of the published fit

For each object, the radius--luminosity model is

\[
y_i=\log_{10}(\tau_i/{\rm day})=\beta+\gamma x_i+\epsilon_i,
\quad x_i=\log_{10}(L_i/10^{44}{\rm erg\ s^{-1}}).
\]

The input luminosity is reconstructed from the printed flux and the distance in a flat baseline cosmology,

\[
L_i=4\pi D_L(z_i;H_0=70,\Omega_m=0.30)^2F_i.
\]

The likelihood used in src/run_analysis.py is the D'Agostini likelihood used in Eq. (3)--(5) of Cao et al. (arXiv:2412.19665),

\[
-2\ln {\cal L}=\sum_i\left[\frac{(y_i-\beta-\gamma x_i)^2}{s_i^2}+\ln(2\pi s_i^2)\right],
\qquad
s_i^2=\sigma_{\rm int}^2+\sigma_{y,i}^2+\gamma^2\sigma_{F,i}^2.
\]

The printed asymmetric lag uncertainties are propagated as \(\sigma_y=\sigma_\tau/(\tau\ln 10)\). The sign rule from the paper selects the upper error when the prediction is above the datum and the lower error otherwise. This first-order propagation keeps the rows whose lower printed error exceeds the central lag finite and is the stated error convention.

## Independent mass proxy

The match uses 28 direct stellar dispersions with one adopted aperture per identity. [Source audit](source_audit.md) gives their provenance. The [paired analysis](submission/paired_masses.md) describes the selection models for the matched sample and the missing 13 objects.

The primary quiescent calibration is the re-fit of the Kormendy--Ho quiescent sample in Table 5 row (i) of arXiv:2411.02488,

\[
\log_{10}(M_{\sigma}/M_\odot)=8.53+4.53\log_{10}(\sigma_*/200\ {\rm km\ s^{-1}}),
\]

with 0.34 dex intrinsic calibration scatter. The independent Eddington proxy is

\[
\ell_\sigma=\log_{10}(9.26L_{5100})-\log_{10}(1.26\times10^{38}M_\sigma/M_\odot).
\]

For each of the four radius--luminosity residuals, the slope is estimated in the matched sample from

\[
\Delta_j=a+b\ell_\sigma+c x_j,
\]

where \(x_j\) is the same H-alpha or 5100-A luminosity control as in that relation. The current output reports three distinct resampling experiments, each with 2000 repetitions and seed 5816: source-only identity bootstrap (objects resampled, central measurements held fixed), paired source+measurement bootstrap (one shared measurement vector per original identity, then identity resampling), and fixed-source measurement pressure test (all 28 identities retained, shared measurement vectors perturbed). The paired draw reuses the same L5100 perturbation in both the control and the Eddington proxy, the same lag draw in the residual, and the same sigma/calibration draw in the mass. The earlier fixed-source independent-noise experiment from revision 0a665ca is historical and its intervals are not current results.

The controlled coefficient is evaluated by the exact Frisch--Waugh--Lovell identity
\[ b=\frac{r_\lambda^T r_\Delta}{r_\lambda^T r_\lambda},\quad r_q=(I-P_{[1,x]})q.\]
The no-control Spearman coefficient is reported separately and does not test this controlled coefficient. The output gives the numerator/denominator terms and leave-one-object-out slopes, so dominant sources and the identifiable leave-one-out range are explicit.

## Self-correlation decomposition

The reverberation mass used in the original paper has the schematic form

\[
\ell_{\rm RM}=C+\log L_{5100}-\log\tau_{H\beta}-2\log\Delta V_{H\beta}.
\]

For any residual \(\Delta_j=y_j-\beta_j-\gamma_jx_j\), the exact measurement-covariance term is

\[
C_{\rm alg,j}=\operatorname{Cov}(y_j-\gamma_jx_j,\;
\log L_{5100}-y_{H\beta}-2\log\Delta V_{H\beta}).
\]


For each object, the validation code uses the error vector \(u=(\log F_{H\alpha},\log F_{5100},y_{H\alpha},y_{H\beta},v)\), with \(a\) for the residual and \(b=(0,1,0,-1,-2)\) for \(\ell_{\rm RM}\). The diagonal identified term is \(a^T\operatorname{diag}(\sigma_i^2)b=\sum_i a_i b_i\sigma_i^2\). For unknown cross-covariances it reports the valid bound
\[ |C-C_{\rm diag}|\le\sum_{i<j}|a_i b_j+a_j b_i|\sigma_i\sigma_j.\]
The lag scale is the mean of the upper and lower first-order propagated errors for each object, not their sum. The linewidth scale is shown parametrically at 0, 0.05 and 0.10 dex because no per-object H-beta line-width errors/covariances are released. Per-object records and 28/41 summaries are in results/validation.json. Random positive-semidefinite correlation matrices were checked against the bound; no violation occurred. These are covariance terms and bounds, not population corrections; dividing by \(\operatorname{Var}(\ell_{\rm RM})\) would require the unreleased linewidth covariance.

The host sigma proxy shares the luminosity in \(\ell_\sigma\) but does not contain the H-beta lag or a BLR line width. Its negative residual slopes therefore provide a direct check of sign persistence under a lag-independent mass proxy, while they cannot be algebraically equated to the original reverberation-mass correlations.
