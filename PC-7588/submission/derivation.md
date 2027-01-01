# Derivation and scope

## Intercept, sample, and fixed-covariance fit

Set \(c=299792.458\) km/s and \(\Omega_m=0.3153\) in flat ΛCDM. For each
light-curve row use the heliocentric prefactor and integration redshift
\[
 d_L(z,z_{\rm hel})=(1+z_{\rm hel})\int_0^z
  \frac{du}{[\Omega_m(1+u)^3+1-\Omega_m]^{1/2}},\qquad
 y_i=m^{\rm corr}_{B,i}-5\log_{10}d_L.
\]
The dimensionless luminosity distance uses no H0 calibration. Take the 73
calibrator rows matched to 35 Table D1 hosts and the 277 release rows flagged
USED_IN_SH0ES_HF=1. Retain the release covariance ordering and use its
symmetric average \((C+C^T)/2\); the original triangles differ by at most
\(3\times10^{-8}\). All same-SN repeated survey light curves remain as
rows with their published covariance. 2005df and 2005df_ANU are a likely
remeasurement of the same physical event and are not independent host draws.
The table's 43 calibrator CIDs correspond to 37 Cepheid-distance values; the
matched 35 hosts have 41 CIDs including the two 2005df labels. The two distant
unmatched CIDs are excluded from both sides of every matched-sample comparison.

For a row of a matched calibrator host, the Manticore or C15 central value is
applied once to its release zCMB as
\(1+z=(1+z_{\rm CMB})/(1+v_h/c)\). Each Hubble-flow row stays at its
released zHD; zHEL always sets the prefactor. Let \(X_i=(1,1)\) for a
calibrator and \((1,0)\) for a flow row, and \(P=C^{-1}\). Then
\[
 \hat\beta=(X^TPX)^{-1}X^TPy,\qquad
 \widehat\Delta=\hat\beta_2,\qquad
 s_\Delta^2=[(X^TPX)^{-1}]_{22}.
\]
The joint fit includes calibrator/flow cross-covariance. Neither a CMB H0
prior nor a host omission chosen to make Δ vanish enters this estimator.
The numerical standard error is conditional on the chosen redshifts and C.

## All deletion sets

For a deletion set \(D\), remove every light-curve row belonging to those
hosts, retain every Hubble-flow row, and take the corresponding principal
covariance submatrix. Form \(Z=[X,y_1,\ldots,y_6]\),
\(P=C^{-1}\), and \(G=Z^TPZ\) on the 350-row baseline. The retained-sample
normal matrix is computed without assuming that the retained precision is a
principal submatrix:
\[
 G_{-D}=G-(PZ)_D^T(P_{DD})^{-1}(PZ)_D.
\]
This is the Schur-complement identity
\(C_{RR}^{-1}=P_{RR}-P_{RD}P_{DD}^{-1}P_{DR}\). The first two rows/columns
of \(G_{-D}\) give the fit normal matrix, its remaining columns give the
normal-equation right sides, and its inverse gives the **recalculated** SE.
The algorithm visits all \({35\choose1}=35\), \({35\choose2}=595\), and
\({35\choose3}=6545\) host sets. Six redshift scenarios share the same
matrix update. Seventeen distinct extrema/named sets were also recomputed by
a fresh Cholesky factorization and QR fit of the retained covariance; the
largest absolute difference across contrasts and SEs was \(7.22\times10^{-14}\).

\(|\hat\Delta_D|<2s_D\) is merely a descriptive threshold applied after
refitting each subset. No inferential probability is assigned to the number
of sets satisfying it; the deletions are overlapping, not independent trials,
and the original three hosts were identified because of their influence.

## Velocity uncertainties and dependence on selection

Table D1 gives marginal 16th/50th/84th velocity summaries, not an independent
velocity likelihood. In Stiskalek et al. both Manticore and C15 summaries were
computed under their SN-magnitude selection model. That branch uses the
bias-corrected SN apparent magnitudes and their covariance in a likelihood,
with the brightest SN per host where there are several. Thus its velocity
posterior already depends on overlapping SN data as well as Cepheid data.
The Manticore results also use external-flow sampling and 80 field
realizations; C15's reported width does not include the same field
reconstruction uncertainty. We do not treat the D1 host distance posterior as
a new datum.

The separate cut/pressure calculation is explicit, not an asserted full
Bayesian analysis. For each host draw \(g_h=\sqrt\rho G+\sqrt{1-\rho}G_h\),
where the standard normals are independent, and transform its sign using
the tabulated lower or upper one-sigma width around the tabulated median. A
host's draw is shared by all its SN rows. It explores \(\rho=0,0.25,0.5\)
in this latent Gaussian copula. A second set adds a host-shared Gaussian
residual with a common dispersion drawn from a nonnegative normal distribution
with mean 172.5 and standard deviation 27.3 km/s, clipped at zero; a no-residual set is also
shown. Each draw is passed through the exact redshift composition and the
fixed GLS contrast, then an independent Gaussian with the fixed-covariance
GLS SE is added. The code reports the positive-redshift truncation rate and
uses 20,000 accepted draws per case, seed 7588. It also compares individual
SN-row CMB redshifts with a single Table-D1 redshift shared by each host.
These grids were selected for sensitivity analysis during this study and were
not set in advance or calibrated from an independent measurement of ρ.

This is not a full joint posterior: the D1 summaries already depend on their
selection and SN-likelihood assumptions; their host-host covariance and
non-Gaussian shape are unavailable. Moreover, the released covariance may
contain velocity-related variance and covariance. We leave it unchanged and
explicitly do **not** claim that adding the above velocity uncertainty avoids
all double counting. Naively subtracting the squared m_b_corr_err_VPEC plotting
column from the released full-covariance diagonal yields negative diagonal
entries for 61 of the 73 matched calibrator rows (minimum −2.2062 mag²); that
column is not an established additive component of this matrix. No unsupported
subtraction is performed. A definitive fit needs the released covariance
decomposition and the field-level joint posterior.

## Deterministic velocity-box bound

The script `scripts/velocity_box_worst_case.py` uses the same 350-row sample,
full released covariance and GLS coefficient row as the main fit. Holding the
Hubble-flow rows fixed, the contrast is a sum of host terms
\(\Delta=\Delta_{\rm HF}+\sum_h f_h(v_h)\), because every calibrator row is
assigned to one physical host. Each host term is evaluated at the central
velocity and at the two asymmetric Table D1 endpoints. An analytic derivative
of each row contribution is evaluated on 1001 points per physical interval,
with the positive-redshift domain enforced. A continuous interval certificate
uses \(z/E(z)\le I(z)\le z\) on 64 velocity subintervals and propagates
positive and negative row coefficients with reversed bounds. All hosts,
including the four mixed-sign coefficient hosts N3147, N5584, N5728 and N7250,
have a strictly positive certified derivative throughout their intervals.
For N4424 both 2012cg rows have positive weights (0.000422808 and
0.008578083). Their individual magnitudes increase all the way up to the
first positive-redshift boundary, including the last 10⁻⁶ km/s beyond the
numerical enclosure. At least one diverges there as −5 log₁₀ z, so the
contrast has supremum +∞ on the admissible open domain. The tabulated upper
velocity vector for this case specifies the original box corner, outside that
domain. The endpoint extrema elsewhere follow by selecting the smaller or larger
endpoint independently for each host. A 101-point value grid provides an
additional coverage audit. No Monte Carlo sampling or host-host covariance is
used.

At the published interval scale the all-host lower bound is −0.026485758 mag,
while the upper endpoint is unbounded because the N4424 high endpoint gives a
non-positive corrected redshift for the 2012cg rows. The lower bound crosses
zero at a common scale λ=0.809919676. The three-host leave-out lower bound is
−0.056442363 mag at λ=1 and crosses zero at λ=0.480182945. The reported
critical witnesses are the endpoint velocity maps in
`results/velocity_box_worst_case.json`; direct GLS refits give residuals below
9×10⁻¹⁵ mag at both critical scales. These are deterministic sensitivity
bounds based on marginal D1 intervals. They are not a posterior interval and
do not identify the actual velocity covariance or selection mechanism.

## Selection prior pressure, separately

For an independent **illustrative** redshift-prior stress, not combined with
D1, assume a low-redshift uniform-volume approximation \(p(z)\propto z^2\),
\(cz_{\rm obs}\sim N(cz,172.5^2)\), and
\(S(z)=\Phi[(m_{\rm lim}-m(z))/\sigma_m]\). We use the external illustrative
\(H_0=73\) km/s/Mpc and \(M_B=-19.253\), not values fitted to reduce the
calibrator/flow difference. The selected prior, conditional on the observed
redshift alone, is normalized separately for each host:
\[
 p(z\mid z_{\rm obs},S=1)=
 \frac{z^2N(cz_{\rm obs};cz,172.5^2)S(z)}
 {\int_0^\infty u^2N(cz_{\rm obs};cu,172.5^2)S(u)\,du}.
\]
The script integrates the luminosity-distance shift for 35 host redshifts,
then uses the fixed joint-GLS host weights; the integration spans eight
Gaussian standard deviations on either side, truncated at zero. The grid
\(m_{\rm lim}=13.8,14.0,14.2\), \(\sigma_m=0.10,0.15,0.20\) is a
stress class around the paper's illustrative 14-mag selection; it is not an
independent reconstruction of the actual host-targeting process. The no-cut
case is shown separately. This calculation does not include the observed SN
magnitude likelihood or the event-by-event brightest-SN selection in multi-SN
hosts; it is not a selected-data likelihood and should not be subtracted from
the D1-conditioned result. The actual unknown selection and correlation
prevent a scientifically calibrated interval for the physical intercept.
