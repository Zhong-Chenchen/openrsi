# Spatial mixing in two colder experimental snapshots

## A finite counterexample to the static proxy

In the author's plotted crystal at $\Gamma=109.6$, the **pooled** fraction of mobile particles marked as members of isolated dislocations is larger near pins. In the lower-left quadrant and its complement the fractions both run the other way. This is an exact count conditional on the displayed marks and the spatial convention below. The lower-left distortion was identified by the authors. The decision to use a half-by-half cut, the guard, and robustness tests is exploratory. The result addresses a confounder for a defect-based account of the MSD and leaves the dynamical cause open. [Deutschländer thesis, Appendix A.3, pp. 116–117](https://kops.uni-konstanz.de/server/api/core/bitstreams/4e77995a-4c37-4e14-976e-da0e06c966b3/content) · [PRL supplement §5, Fig. 10](https://journals.aps.org/prl/supplemental/10.1103/PhysRevLett.111.098301/supplemental_material.pdf)

In thesis Fig. A.3, the plot's horizontal and vertical axes span 1100 and 805 µm as given in the caption. Extracting the centres of the marker paths gives 4,663 particles (4,576 sixfold, 43 fivefold, 44 sevenfold), 14 crosses and 20 additional black core dots. Match each cross to its nearest particle. One core dot coincides with a pin, leaving 19 mobile marked sites. The marked fraction of pins is 14/4663, about 0.30%. The caption's 0.48% is a sample-series average. The printed plot may have other unmarked or outside pins. All distances here refer to **displayed** pins. Drop mobile centres within $2\ell=26.92\,\mu\mathrm m$ of any extremum of the particle cloud to limit boundary artefacts. Divide the nominal field at $x=550$ and $y=402.5$ µm. The near and far sets have minimum distances below 36 µm and above 108 µm, respectively. Denominators count particles, including sixfold ones. [Full counts](results/stratified.csv)

| Region in A.3 | Near, core sites / mobile sites | Far, core sites / mobile sites | Near minus far in percentage points |
|---|---:|---:|---:|
| Lower left | 4 / 159 | 4 / 83 | −2.304 |
| Remainder | 0 / 98 | 2 / 2251 | −0.0888 |
| Pooled | 4 / 257 | 6 / 2334 | +1.299 |

The lower left contains 61.87% of near sites and only 3.56% of far sites. Let $w_{rs}$ be the fraction of group $r\in\{N,F\}$ in stratum $s$, and $p_{rs}$ its marked-site fraction. Expanding the two products gives the exact identity

$$
\sum_s (w_{Ns}p_{Ns}-w_{Fs}p_{Fs})=
\sum_s\frac{w_{Ns}+w_{Fs}}2(p_{Ns}-p_{Fs})+
\sum_s(w_{Ns}-w_{Fs})\frac{p_{Ns}+p_{Fs}}2.
$$

In A.3, the within-stratum and composition terms are −0.8133 and +2.1127 percentage points. Using identical nonnegative weights summing to one in each group gives a strictly negative contrast for every choice of weights. In contrast, all non-sixfold mobile sites give 11/159 versus 4/83 and 3/98 versus 24/2251. Connected matched four-site components give 7/159 versus 0/83 and 3/98 versus 14/2251. The distinction between isolated and clustered defects changes the answer. These are site counts within one spatially correlated field. Adjacent endpoints may belong to one dislocation and may even fall in different distance bands.

## Adversarial position errors

Keep the frame, cross-to-particle assignments and marker labels fixed. Allow **each** recovered particle centre, including each marked pin, an arbitrary Euclidean displacement of at most $e$ µm. A nearest-pin distance moves by at most $2e$, by applying the triangle inequality to each candidate and taking the minimum. The edge distance also moves by at most $2e$, since the extreme coordinates move by at most $e$. A fixed quadrant boundary has coordinate uncertainty at most $e$ for the membership test. Test each inequality once with these margins tightened, once relaxed. If $c_-,c_+$ bound the numbers of certain and possible marked members, and $n_-,n_+$ refer to unmarked members, monotonicity gives

$$
\frac{c_-}{c_-+n_+}\le p\le \frac{c_+}{c_++n_-}.
$$

At $e=2$ µm the pooled near fraction is at least $4/(4+356)$, exceeding the far upper bound $6/(6+2193)$. In the lower left the near fraction is at most $5/(5+137)$, strictly below the far lower bound $4/(4+108)$. Elsewhere the near upper bound is zero while the far lower bound is $2/(2+2342)$. Thus these three signs hold simultaneously in the specified uncertainty model, without statistical independence assumptions. The 2 µm perturbation is a sensitivity test. It is not a measured error distribution. [Code](src/location_bounds.py) · [Integer counts and bounds](results/location_bounds.csv)

## Independent reading and falsification

- A separate rendered-page analysis at 504 dpi detects 4,663 connected particle marks, 14 large black crosses and 19 small black dots on mobile sites. Vector and raster centres match one-to-one, with maximum difference 0.216 µm after rounding up. Raster groups give 5/159 versus 4/83 and 0/99 versus 2/2248. One dot at about $8.036d$ in the vector reading switches near membership. The signs persist. [Pixel method](src/raster_check.py) · [Pixel counts](results/a3_pixels.json)
- Triangulate all recovered positions. In the graph induced by the **printed** non-sixfold labels, a two-vertex component with one five and one seven reproduces all 20 black dots. With geometric coordination alone, 2 of 4,117 interior labels differ. The two-region counts at the nominal guard still coincide. A four-site bound proxy requires a connected component with two sites of each sign and a perfect matching along 5–7 edges. Its Burgers neutrality is unchecked. [Source parsing](src/snapshots.py) · [Graph](src/topology.py) · [Reconstruction](src/registered.py)
- A stricter 108 µm guard protects against unseen pins beyond the plotted cloud but reduces support. Vector lower-left counts become 3/118 versus 2/63 and both remaining fractions vanish. The raster reading gives 4/118 versus 2/63. That local sign depends on a single near-threshold site. Shifting each divider to 45%, 50% or 55% and scaling the two cut radii together by 0.97, 1 or 1.03 gives strict reversal for 18 of 27 settings at the 26.92 µm guard. Moving the focal quadrant to any of the other three does not reproduce the strict reversal. [Sensitivity grid](results/strata_sensitivity.csv)
- Supplement Fig. 10 ($\Gamma=119.5$) has 4,971 sites and 16 crosses. The 14 A.3 crosses all have distinct nearest partners on normalized frames. The maximum assigned distance is 0.0182, below the smallest second choice 0.0517. An affine map fitted using crosses only gives maximum leave-one-out error $0.0070\ell$ and corrects a substantial aspect distortion. The 2ℓ-guard count based on printed colours also reverses when stratified (1/165 vs 1/91 and 0/110 vs 4/2353, against 1/275 vs 5/2444 pooled). Inferred coordination from geometry changes one far count and removes this reversal. This observation is less secure. These panels share pins and supply no independent disorder replicates. [Snapshot tables](results/snapshots.csv)
- In the preprint Fig. 4a the complete white crosses can be localized without bond-order estimates. Six of nine complete crosses match the A.3 layout by translation consensus within $0.9\ell$, followed by an isotropic scale, rotation and translation fit. Maximum leave-one-out error is $0.093\ell$ rounded up. This associates the illustrated subwindow with the same general lower-left area. It supplies no identification of the averaging field for Fig. 4d. [Registration and stratification](src/spatial_check.py)

Neither cold snapshot has the Letter's $\Gamma\simeq85.47$ or trajectories. Defect occupancy, creation rate, unbinding flux and associated displacement are four different observables. In particular, a persistent low-angle boundary can change the first without a new unbinding in the lag window. The counts demonstrate why a near/far comparison of isolated-dislocation population alone cannot identify the proposed mechanism.
