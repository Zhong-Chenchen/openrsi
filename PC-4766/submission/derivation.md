# Derivation and statistical audit

## 1. What is being counted

A stream pole is an unoriented axis. For a unit axis a and a trial axis u, a hit is

    h(a,u) = 1{|a dot u| >= c},   c = 0.8.

The corresponding double cap has angular half-width arccos(0.8) = 36.86989764584401 degrees and area fraction 0.2. The literal 36.87 degree number in the paper is a slightly wider cap, so all hard-count lower bounds below remain valid by inclusion. The fixed direction is the Galactocentric axis (l,b)=(180 degrees,-60 degrees).

For a finite sample a_1,...,a_n, the fixed-direction count is K(u)=sum_i h(a_i,u). The look-elsewhere statistic is S=max_u K(u), with u an unoriented axis. No posterior membership probability is substituted for an integer hit in these definitions.

## 2. Reproducing the 2020 baseline

The source archive has 35 anchor-pair rows in streamprops-full1.tex and 28 in streamprops-full2.tex; Sagittarius is specified separately in Section 3.1 of main.tex. Thus the source has 63 two-anchor streams plus one special Sagittarius axis. The script uses the published (l_normal,b_normal) values for the central baseline and also recomputes each two-anchor pole from the listed RA, Dec and heliocentric distances.

The primary endpoint calculation uses a projected, constant-translation Galactocentric approximation with the same axis sign as Astropy's frame: after ICRS-to-Galactic rotation, the Cartesian position is

    x=-8.122+d cos(b) cos(l), y=d cos(b) sin(l), z=0.0208+d sin(b)

in kpc. The pole is the normalized cross product of the two Galactocentric endpoint vectors. The published and recomputed axes have median unoriented angular discrepancy 0.1104 degrees; the largest two discrepancies are 16.31 degrees (Corvus) and 4.40 degrees (20.0-1), while the remaining rows are within 1 degree. Both central calculations give 20 hard hits in the (180,-60) cap.

Riley and Strigari did not use 20 as their headline threshold. Section 3.5 reports 11 nearly certain members, a Monte Carlo membership-probability sum of 19.75, and then evaluates the integer binomial tail for k=19. The paper does not state a rounding rule that turns 19.75 into 19. Therefore the two distinct benchmarks are retained:

* the problem's stated k=19 fixed-axis benchmark is P[Bin(64,0.2)>=19]=0.04206626075649236;
* the central hard count from the published table is 20, whose fixed-axis tail is 0.02215357925973678.

The 2,000-draw endpoint propagation in reproduce.py uses each tabulated angular uncertainty and distance uncertainty. Its expected target count is 18.979 (seed 4766001), with 19 streams above probability 0.5. This is close to 19.75 but is not claimed as an exact recreation of their unknown Monte Carlo implementation.

## 3. Galstreams catalogue construction

The pinned archive is commit 6a304c05bea7f774390a11082ea127719e99b70a (SHA-256 of the downloaded ZIP 1a6ffc0afb0451f9d38fbc16ce16de4cbe516bca6094992946b0af2800b4243b). Its master_log.txt has 217 track rows, 141 rows with On=1, and 141 unique enabled Name values. There are no duplicate enabled rows for a given Name. For each enabled row, the matching summary ECSV endpoint pair is read and transformed to a Galactocentric pole. Sagittarius uses the explicit Law (2010) pole adopted in the 2020 paper, rather than treating its multiple wraps as one two-point great circle.

The resulting 141-axis catalogue is the primary updated sample. The code never uses an outer research directory or an absolute path; the four data files in submission/data/ are sufficient to replay it.

The fixed original direction has 32/141 hard hits, with nominal isotropic tail 0.24021760487156407. Removing the explicit disk/warp names {ACS, EBS, Monoceros, Yangtze} (EBS is absent from this release; Yangtze is removed because the master comments mark a possible ACS association) leaves 29/138, tail 0.4160730365184344. These are fixed-direction tests, before any direction search.

The discovery-year split is deliberately held out rather than pooled silently: the earliest reference year is <=2020 for 62 names (14 target hits, tail 0.35315881806896116) and >=2021 for 79 names (18 hits, tail 0.3087002136353233). A strict information-rich sensitivity mask requiring distance, proper motion and radial-velocity flags (InfoFlags[1:4] == 111) has 55 names and 9 target hits (tail 0.7975465782468477). The flags describe available data and assumptions; they are not a claim that the other streams are unconfirmed.

For a conservative co-ancestry sensitivity, the code replaces the possible or explicit groups {GD-1,Kshir}, {Jhelum-a,Jhelum-b}, and {PS1-D,Sangarius,Scamander} by one projective spherical-mean axis per group. The non-disk early-discovery sample then has 59 axes and 12 target hits (tail 0.5258179607113487); the all-era non-disk merged sample has 134 axes and 26 hits (tail 0.602748956915145). These are sensitivity analyses, not a claim that every spatially overlapping stream has a common progenitor.

Two additional selection strata are recorded: among all 141 names, streams with an endpoint nearer than 10 kpc have 18/78 target hits (tail 0.2885413255824903), while the complement has 14/63 (0.377443951348623); streams with at least one endpoint at Galactic |b|<30 degrees have 16/55 (0.06912465255397696), while those with both endpoints at |b|>=30 degrees have 16/86 (0.6686580425401795). These stratifications expose sensitivity to the discovery geometry; they are not a fitted selection function.

The current machine catalogue has no endpoint-error posterior. reproduce.py therefore reports a labelled stress test only: 0.5 degree tangent-plane endpoint noise (or the tabulated galstreams width when larger) and independent 10% Gaussian distance noise, seed 4766002. It gives a probability sum 33.511 over the 141 names. This is not presented as a measurement model.

### 3.1. Representative choice at the original direction

Asencio, Kroupa and Thies (arXiv:2508.05733v2, §2, p. 3) keep one member of each of these groups, choosing the first entry shown in each row.

| Group | Eligible names |
|---|---|
| AAU | AAU-AliqaUma, AAU-ATLAS |
| Cetus | Cetus, Cetus-New, Cetus-Palca |
| Jhelum | Jhelum-a, Jhelum-b |

Their 91-stream study uses pole tracks, a 216-cell HEALPix grid and a VPOS target of (164.0°, −6.9°). Here we use the original (180°, −60°) direction and the two endpoint transforms in this report. We apply the existing disk mask to the 141 unique names and remove all seven listed entries from the remaining 138 to obtain 131 common axes. Adding one from each group gives 134 axes in each of 2 × 3 × 2 = 12 cases. This calculation examines the three named groups only. Other associations and survey selection remain open.

The 131 common axes supply 29 hits under each transform. Every one of the seven group members has absolute target projection below 0.36, well inside the miss region below 0.8. Across all 138 the smallest absolute distance from the threshold in dot product exceeds 0.001 in each geometry. This directly certifies the invariant hard count. The iid isotropic tail equals the integer sum of binomial(134,j) × 4^(134−j) for 29 ≤ j ≤ 134 divided by 5^134, giving 0.34988566515302877.

For the auxiliary null, condition on each absolute pole latitude b and draw independent uniform longitudes. For a northern representative, the southern cap is unreachable since its centre lies at −60° and the cap radius is less than 60°. The probability of hitting the northern cap is

    q(b) = acos(clip((0.8 − sin(b) sin(60°)) / (cos(b) cos(60°)), −1, 1)) / π.

At the pole the result is one. The coefficient sum from degree 29 upward in the product of (1−q_i+q_i t) gives the exact Poisson-binomial tail, evaluated numerically. The table rounds the endpoints to eight decimal places. The [full certificate](verification/representative_sensitivity.json) lists every choice and both unmerged controls.

| Geometry | 12 choices, minimum | 12 choices, maximum | Published choice | Three group means |
|---|---:|---:|---:|---:|
| Simplified | 0.86166574 | 0.87319097 | 0.86391453 | 0.86295693 |
| Solar-height rotation | 0.86238661 | 0.87385634 | 0.86456701 | 0.86363215 |

AAU-ATLAS with Cetus attains the minimum, and AAU-AliqaUma with Cetus-New attains the maximum. Either Jhelum choice gives the same tail since both have zero conditional hit probability. Conditioning on the sum of the other Bernoulli variables shows that increasing q_i by δ increases the tail by δ times the probability of exactly 28 other hits. This proves that the groupwise minimum and maximum probabilities realize the two endpoints.

For a fixed geometry let a selector choose a triple j with probabilities w_j ≥ 0 summing to one, independently of tested random directions under the corresponding null. The weights can be joint across groups. Under the longitude null they may also depend on the conditioned latitudes. For every selection the observed threshold is 29. By total probability the same selector in the null gives P(K ≥ 29) = Σ_j w_j P_j(K ≥ 29), which lies between the tabulated extrema, with equality possible at either endpoint. This is a bound on the tail of the randomized procedure. Choosing a triple after inspecting randomized hits or optimizing the tail would require calibrating that selection rule. These calculations do not model survey completeness, correlated progenitors or full distance selection.

For the last column, align each member's sign with the first member of its group and normalize the vector sum within each of the same three groups. This deterministic mean-axis check also gives 29/134 hits in both frames. The earlier 26/134 control in §3 uses GD-1/Kshir and PS1-D/Sangarius/Scamander alongside Jhelum. Its group definition accounts for the different count.

The [independent checker](verification/check_representatives.py) forms the normal from an endpoint and the endpoint difference before rotating it, evaluates the northern cap arc with atan2 and accumulates probability in a 48-digit decimal recurrence that absorbs all hits at 29. It verifies the stored certificate and a fresh calculation, including each extremal selector. Trigonometric input and projections use floating point. The probability checks use absolute tolerance 2×10⁻¹².

## 4. Exact all-direction scan

For every pair of axes a_i,a_j, the boundary of a cap intersection satisfies

    u dot a_i = s_i c, u dot a_j = s_j c, s_i,s_j in {-1,+1}.

Solving the two linear constraints in the span of a_i,a_j and adding the two normalized components along a_i cross a_j enumerates all small-circle intersection candidates. Axis directions themselves are also tested. Since the count is constant on each arrangement cell, a maximum occurs at one of these candidates or on an axis, so this is an exact finite scan up to floating-point tolerances.

The exact observed maxima are:

| sample | n | fixed count | simplified scan maximum | Astropy-geometry scan maximum | one simplified maximizing direction |
|---|---:|---:|---:|---:|---|
| 2020 published axes | 64 | 20 | 25 | 25 | (352.65 degrees, 43.90 degrees) |
| galstreams v1.2 enabled names | 141 | 32 | 46 | 47 | (303.59 degrees, 56.79 degrees) |
| earlier co-ancestry mean control | 134 | 26 | 42 | not recomputed | (112.23 degrees, 59.33 degrees) |

Several tied witnesses exist because the data contain local clusters; the displayed direction is one witness, not a selected physical direction.

A separate implementation of the same boundary equations gives the same simplified maxima 25 and 46 (its tied witnesses are different). Under the Astropy-geometry audit the current observed maximum is 47. The existing single-thread C++ simulations have n=64 threshold-25 count 223/2000 (0.1115; exact 95 percent Clopper-Pearson interval [0.0980328,0.126118]), n=141 threshold-46 count 265/2000 (0.1325; [0.117938,0.148148]) for the simplified geometry, and n=141 threshold-47 count 157/2000 (0.0785; [0.0670873,0.0911657]) for the rotated geometry, using the same isotropic scan algorithm. The n=64 scan maxima have mean 22.2355 and median 22; the n=141 scan maxima have mean 42.426 and median 42. These are calibration simulations, not a substitute for a survey selection model.

As a targeted selection sensitivity, conditional_longitude.py keeps each observed projective absolute pole latitude |b|, independently randomizes only its longitude, and uses |u dot a| so both north/south representatives are one projective axis. For the fixed original direction this gives an exact Poisson-binomial conditional mean count 35.0894, which is above the observed 32, and exact tail P(K>=32)=0.7938496114342094 under the latitude-preserving null. An independent 2,000-repetition Monte Carlo (seed 4766603) has 1,576 exceedances, 0.788, with Clopper-Pearson interval [0.769421,0.805730]. Thus the observed count is not unusually high under this particular null. Uniform longitude is an added exchangeability assumption; this does not say that latitude is irrelevant and is not a complete stream-detection selection function.

## 5.5. Astropy geometry and pole-track audit

The primary endpoint calculation uses the constant-translation geometry shown above as a transparent approximation. A separate audit follows the public Astropy Galactocentric geometry and the pinned galstreams source. Both available local Python environments lack astropy, so this is an independent implementation of the documented frame, not an in-environment Astropy call. galstreams/config.py contains an older explicit 8.1 kpc / 27 pc frame, but Track6D.get_pole_tracks() first calls galactocentric_frame_defaults.set('latest') and then uses Galactocentric(). The latest geometry is therefore taken as R=8.122 kpc, z_sun=0.0208 kpc, roll=0, with x directed from the projected Sun toward the Galactic centre.

With theta=asin(z_sun/R), the rotated endpoint is

    x=cos(theta)d gx+sin(theta)d gz-R cos(theta),
    y=d gy,
    z=-sin(theta)d gx+cos(theta)d gz+R sin(theta).

Across all 64 baseline axes, the simplified and rotated axes differ by median 0.106509 degrees and maximum 16.343824 degrees (Corvus); only Corvus and 20.0-1 exceed 1 degree. Both geometries give fixed count 20 and scan maximum 25. Across all 141 current axes, the median difference is 0.092710 degrees and maximum 0.637530 degrees (NGC1261a); no axis exceeds 1 degree. The fixed count remains 32, while the exact current scan maximum changes from 46 under the simplified geometry to 47 under the rotated geometry. Sensitivity checks give current fixed/scan values 32/47 for R=8.1 kpc,z=27 pc and 33/47 for R=8.5 kpc,z=0.

Sagittarius remains the fixed Law (2010) pole (273.8,-14.5) from Riley and Strigari Section 3.1; it is not reconstructed from two endpoints. The original pinned ECSV track files provide a further check: comparing each summary heliocentric pole with the cross-product pole from adjacent track points around the track midpoint gives median 0.133120 degrees, maximum 42.749213 degrees and 14 of 141 tracks above 5 degrees. Endpoint-derived axes are therefore a reproducible approximation to the pole-track construction, not exact pole-track values. Full anomalies and commands are in verification/astropy_coordinate_audit.md and .json.

## 6. Distribution-free hard-count lower bound

Let X_i be independent axes with one common arbitrary law. Take a uniformly rotated orthogonal frame u_1,u_2,u_3. The three double caps are disjoint because two squared orthogonal components cannot both exceed 16/25. Averaging over the random frame gives E[p_1+p_2+p_3]=3/5 for every common law, so some fixed frame has sum s>=3/5. For a fixed s, condition on the total number entering a pair of cells. The first pair count is binomial, and the probability that both pair counts stay below k is maximized when the pair probabilities are equal (differentiate the centered binomial interval). Repeated pair equalization minimizes the upper-tail event when the three cap probabilities are equal. Finally, independently thin the three cap categories by (3/5)/s; thinning can only reduce a maximum count, and the equalized categories become (1/5,1/5,1/5,2/5).

Consequently, for the actual scan statistic, P(S>=k) >= P(max(C_1,C_2,C_3)>=k), where (C_1,C_2,C_3,C_4) is Multinomial(n;1/5,1/5,1/5,2/5).

For n=64, exact integer inclusion-exclusion gives the lower bound 0.125350533608887 at k=19 and 0.06632875038970167 at k=20. A 100,000-draw simulation (seed 47662027) gives 0.12555 +/- 0.00105 for k=19. The proof does not calibrate a weighted membership sum, non-identical survey strata, shared progenitors, or a data-dependent choice of sample. The deterministic non-iid Fibonacci-hemisphere counterexample in verification/counterexample_nonidentical.py has scan maximum 16, so the common-law assumption is necessary.

## 7. Interpretation

The fixed-direction isotropic tail is 0.24022 for 32/141 enabled names and 0.34989 for 29/134 after the disk cut and each of the 12 representative selections. The 64 published central axes have 20 fixed-direction hits and a maximum of 25. The lower bounds for thresholds 19 and 20 concern those integer thresholds. The observed maximum requires calibration at 25, giving an isotropic simulation tail of 223/2000. The current 141-name maximum is 46 or 47 depending on the frame. Population-level inference still requires modelling the survey and the choice of sample.
