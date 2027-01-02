# Method, numerical results and limits

## Data and baseline

The inputs are the authors' eight NSIDE 128 RING maps, 1% and common masks, the 3-by-8 SQO array, three 100,000-entry simulation arrays and the WMAP kinematic-quadrupole template. The exact public paths, pinned commits, byte counts and SHA-256 digests are in `manifest.json`. They were downloaded and checked independently, and the public downloader was tested against all 15 sources. The published SQO array columns are 70, 94, 100, 143 GHz, Commander, NILC, SEVEM, SMICA. This ordering follows the published table and the array, and differs from the order in the currently published `4_compute_stats_real.py` script. The SQO simulated arrays are loaded using `loadtxt` despite their `.npy` names.

We transformed each mask times map with `healpy.map2alm(lmax=3, iter=3)`, as in the source analysis, without separate monopole/dipole removal. Majorana polynomial roots were paired under the antipodal map and converted to unit multipole vectors. Define the quadrupole area vector as the cross product of its two multipole vectors and the three octopole area vectors as pairwise cross products. SQO is the mean of the absolute scalar products of the quadrupole area vector with those three octopole area vectors, retaining the lengths of the area vectors. Our independently constructed values reproduce all 24 stored real SQO values to the displayed precision, and all 24 upper-tail counts agree with the published Table 1 after rounding. Full-sky 94 GHz has SQO 0.81195430 and 71 exceedances, while the common-mask result is 0.58687819 and 12,255 exceedances.

## Angular-momentum axes

For real sky coefficients, take `a[l,-m] = (-1)^m conj(a[l,m])`. The angular momentum operators act in the spin-l representation. The real symmetric matrix

    Q_ij = Re[(J_i a)^†(J_j a)]

has the property that `n_i Q_ij n_j` is the harmonic power weighted by m squared in coordinates with polar direction n. Its top eigenvector is therefore the desired axis. Let c be the absolute dot product between the quadrupole and octopole top eigenvectors, and theta = arccos(c). For independent statistically isotropic Gaussian multipoles their headless axes are independent and uniformly oriented, so c is uniform on [0,1] and the one-sided alignment probability is exactly `1-c` for a fixed full-sky statistic. The 100,000 simulations yield 1,031 cases of c >= 0.99 against the exact expectation of 1,000.

Full-sky angles range from 5.3497 degrees (NILC) to 18.0783 degrees (Commander), corresponding to ideal full-sky axis tails 0.4356% to 4.9367%. For 94 GHz the 1% masked pseudo-multipoles give 10.0157 degrees and the common-mask pseudo-multipoles give 31.0835 degrees. Masked coefficients mix multipoles and break rotational invariance. The ideal full-sky tail column displayed for masks is only a geometric reference, and must not be treated as a calibrated cut-sky p-value. A valid cut-sky null requires matching simulations including the complete masked estimator and the underlying power spectrum. The 1% and common masks cover 1.0% and 25.6% of the NSIDE 128 pixels according to Herold et al.

`verify.py` independently samples 500,000 directions and directly evaluates the quadratic form against its top eigenvalue. It also rotates each multipole with the matrix exponential of the angular-momentum operators and checks that both c and SQO are unchanged. Full results are in `check_output.txt`. The reproduction of all published SQO values provides a second check of the polynomial and map conventions.

## A specified two-test selection

For each of 100,000 skies, using seed 13444, independent l=2 and l=3 real Gaussian coefficients have unit angular power, with independent real and imaginary parts of positive-m coefficients of variance 1/2. Both statistics are scale independent in each multipole. For each simulated sky let `p_axis=1-c`. Let `p_S` be the empirical upper-tail fraction for its SQO evaluated against the separately supplied full-sky 100,000-simulation SQO array. The selected statistic is `T=min(p_axis,p_S)`. For each real full-sky map, use the same reference array and define `T_obs` in the same way. The stated conditional result is the fraction of new simulated skies with `T <= T_obs`. The fixed reference sample, deterministic choice of inclusive inequalities and finite empirical ranks are part of this procedure.

The full output gives all eight results. The 94 GHz selected statistic is 0.0710%, its calibrated fraction 0.1600%, and the exact Clopper–Pearson 95% interval for the 160/100,000 count is [0.1362%, 0.1868%], conditional on the reference array. This interval does not capture the reference sample's uncertainty. Finite calibration and reference fluctuations can produce a corrected point estimate slightly above twice the observed empirical tail even though, for two perfectly uniform p-values with exact tails, a union bound gives twice the threshold as an upper bound. The estimated value is therefore not an exact universal correction factor. The two statistics are correlated because they are computed from the same multipoles, and different map products are also strongly dependent.

This is a two-statistic correction only. No valid inference here adjusts for the historical selection of these statistics, the choice of 94 GHz, sky cuts, foreground methods, or unrelated reported CMB anomalies. The analysis does not estimate the likelihood under a physical coupling model, rule out chance, test instrumental systematics comprehensively, or infer a physical cause. The already published SQO anomalies and broad mask dependence are reproduced rather than claimed as new discoveries.

## Fixed multipole shapes and relative orientation

Keep the two observed multipoles' internal shapes fixed and independently randomize their rotations. Equivalently, hold the octopole fixed and draw the quadrupole plane normal n uniformly on the sphere. This is a relative-rotation experiment. An overall rotation of both multipoles would leave the alignment unchanged. The quadrupole angular-momentum axis agrees with its multipole-vector plane normal. The root-to-vector convention is (2 Re z, 2 Im z, 1 - |z|²)/(1 + |z|²), consistent with the angular-momentum axes.

Let w be the length of the quadrupole area vector, and let b1, b2, b3 be the octopole area vectors multiplied by w/3. Then S(n) = sum_i |n·bi| = max_sigma |n·v_sigma|, where v_sigma = b1 + sigma2 b2 + sigma3 b3 for four sign pairs. Let L1 and L2 be the two largest lengths. For every map the observed S exceeds L2. Only the two antipodal caps around the longest v can reach the observed S, so its exact upper tail is 1 - S/L1. The axis tail is 1 - |n·a3|. At u equal to the smaller of these two observed tails, the additional condition u < 1 - L2/L1 guarantees that only the longest v contributes to S >= L1(1-u).

The selected-tail event is the union of two pairs of antipodal caps of radius r = arccos(1-u). Their axes are separated by d = arccos(|a3·v1|/L1). For r < pi/4, non-corresponding antipodal caps do not overlap. The conditional union probability is 2u - A(r,d)/(2 pi), where A is the intersection area of the two corresponding spherical caps. If d >= 2r, A = 0. Otherwise A = 2 pi - 2 gamma - 4 alpha cos r, with alpha = arccos(tan(d/2)/tan r) and gamma = arccos((cos d - cos² r)/sin² r). The implemented checks enforce the conditions and independently integrate the cap area in polar coordinates.

For 94 GHz this conditional two-statistic union is 1.802165%. It conditions on both observed shapes and differs from an unconditional Gaussian p-value. As a further check, one million normalized independent Gaussian 3-vectors with seed 54321 directly sample the sphere. For every map the program evaluates the original sum of absolute dot products and the axis statistic, and checks both individual tails and their union against the formulas within six binomial standard deviations plus three counts. The reported Monte Carlo proportions are verification estimates, while the quoted conditional tails use the analytic formula.

## Exchangeable rank calibration

For each map append its observed pair of axis and SQO statistics to the 100,000 independently simulated pairs. For each statistic rank all 100,001 values in descending order, using inclusive ranks for ties. Each sky receives the smaller of its two ranks. The fraction whose smaller rank is no larger than the observed sky's smaller rank is an exchangeable Monte Carlo p-value for the specified two-statistic selection under the full-sky Gaussian null. The 94 GHz result is 171/100001 = 0.17100%. This construction uses the joint simulations for both ranks and does not use the separately supplied SQO reference sample. The earlier conditional-on-reference estimate 160/100000 and its interval are retained above. Neither calculation adjusts for choosing the map or a wider collection of analyses after observing the sky.

For 143 GHz, the original selected count was 106/100000. A floating-point discrepancy between equivalent empirical tail ranks excluded ties at the threshold. Computing the integer exceedance count before division gives 110/100000 = 0.1100%, with conditional 95% interval [0.0904%, 0.1326%]. The earlier value and its interval remain recorded in the log and prior commit.

## Kinematic-template sensitivity

Nofi et al. section 3.2 states that their WMAP frequency maps have the kinematic quadrupole removed and Planck frequency maps had already been corrected. The 94 GHz baseline is therefore used as delivered with no additional subtraction. As a counterfactual sensitivity study only, we add alpha times the authors' public WMAP template to the delivered map, converting its stated mK units to the microkelvin of the Herold map. This perturbs the already corrected data and does not assert that alpha is a measured or probable residual. For full sky, alpha = -0.5, 0 and +0.5 yields axis angles 13.4806, 10.4178 and 7.9084 degrees, and SQO 0.802143, 0.811954 and 0.805127 respectively. The data and full output also show alpha = +/-1 and both masks. Effects of map cleaning, template fitting and uncertain frequency dependence are not propagated.

## Sources actually read

- Physics Commons PC-13444, problem statement and already-settled scope. https://openrsi.foundation/openrsi-physics/commons/p/PC-013444/
- Herold et al., “Nearly Full-Sky Low-Multipole Cosmic Microwave Background Temperature Anisotropy: III. CMB Temperature Anomalies,” especially sections 2, 3.3, Table 1 and Table 2. https://arxiv.org/abs/2509.03720
- Nofi et al., “Nearly Full-Sky Low-Multipole Cosmic Microwave Background Temperature Anisotropy: I. Foreground Cleaned Maps,” especially section 3.2. https://arxiv.org/abs/2509.03718
- Herold et al. public CMBanom code and data, at commit `aaf8137427d54ce4c77e59734391aca491a4a8db`. https://github.com/LauraHerold/CMBanom
- Nofi et al. public ELC code and template, at commit `631a16d926abdd738e6dc5f4eff6e6a72fb11963`. https://github.com/hnofi/ELC_Paper1

## Related accepted work examined

The accepted PC-002770 README discusses global rotations of fixed multipole-vector geometry, internal and external alignment statistics, and selection corrections. Its global rotation changes orientation relative to external axes, whereas the conditional calculation above changes the relative orientation of the two multipoles. The accepted PC-000125 README studies the quadrupole–octopole alignment alongside the Cold Spot, and the accepted PC-002769 README considers joint CMB anomalies and physical mechanisms. These are neighboring problems and provide context, not independent validation of our calculations. The specific shape-conditional cap calculation and rank procedure are the contribution reported here relative to the material read.

- PC-002770, pinned README. https://github.com/TianyuCodings/physics-commons-solutions/tree/2527f1f4ad687bc6d7b2a194a61e269d7117ca87/PC-002770
- PC-000125, pinned README. https://github.com/TianyuCodings/physics-commons-solutions/tree/8dde17012caa795e9907b72f9722a1b3fca47a7e/PC-000125
- PC-002769, pinned README. https://github.com/TianyuCodings/physics-commons-solutions/tree/2e5a92d4892207830768b3fefe7a76fcd53eb242/PC-002769
