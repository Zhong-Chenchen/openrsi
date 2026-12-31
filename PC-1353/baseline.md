# Reconstructing the comparison

All references below were opened on 2026-12-30 Asia/Shanghai. The primary sources are indexed with SHA-256 digests in [sources.tsv](sources.tsv). This is a reproduction of plotted quantities and parameter conversions. Raw particle trajectories, the 2013 simulation code, seeds, acceptance counts, full pin lists and exact regional time-averaging implementation have yet to be recovered.

## Length, energy and time

Let $n$ be the areal density including pins, $d=4.5\,\mu\mathrm m$ the **particle diameter**, $\ell=n^{-1/2}$, $a=\ell/\sqrt\pi$ and $b=\sqrt{2/\sqrt 3}\,\ell$ the triangular nearest-neighbour distance at the same density. Lower-case $a_0$ in the thesis approximates $\ell$ through the mean Voronoi area. Its centre-field melting series gives $a_0=13.46\pm0.06\,\mu\mathrm m$ and $N=5545\pm24$. The $1158\times865\,\mu\mathrm m^2$ field would give 5528.85 particles using this average, a -0.29% discrepancy. Edge cells and averaging matter. For scale estimates this gives $d/\ell=0.334324$, $a=7.594\,\mu\mathrm m$, $b=14.464\,\mu\mathrm m$. The PRL cuts $8d,24d$ mean $2.675\ell,8.024\ell$ or $2.489b,7.467b$. The other protocol's $2a_0,14a_0$ correspond to $5.982d,41.876d$. The thesis identifies pins by a threshold on the span of each track, with $0.48\pm0.06$ percent across measurements. A particular snapshot can differ. [Thesis §§2.2, 2.5–2.6, 4.3](https://kops.uni-konstanz.de/server/api/core/bitstreams/4e77995a-4c37-4e14-976e-da0e06c966b3/content)

The journal erratum gives

$$
V(r)=\frac{\mu_0(\chi H)^2}{4\pi r^3},\qquad
\Gamma=\frac{\mu_0(\chi H)^2(\pi n)^{3/2}}{4\pi k_BT},\qquad
\beta V(r)=\Gamma(a/r)^3.
$$

Use the reported dimensionless couplings directly. At $b$ this gives $\beta V(b)=0.14473419\,\Gamma$. Horn et al. truncate and shift the dimensionless potential at $r_c=10a=5.641896\ell$ by subtracting $\Gamma/1000$ for pairs below cutoff, with zero energy above. The erratum corrects the common factor omitted in the original expression. [PRL and supplement](https://journals.aps.org/prl/abstract/10.1103/PhysRevLett.111.098301) · [Erratum](https://journals.aps.org/prl/pdf/10.1103/PhysRevLett.111.259901) · [PRE §§II–III](https://d-nb.info/1095485873/34)

With the reported short-time $D=0.0295\,\mu\mathrm m^2/\mathrm s$, $\tau_B=(d/2)^2/D=171.610$ s, within 1% of the rounded 170 s (PRE) and 172 s (EPJ). The 2.7 h observation equals $56.64\tau_B$ (PRL quotes approximately 50), 10,000 s gives $58.27\tau_B$ (thesis quotes approximately 60). The graph ordinate is MSD divided by $(d/2)^2=5.0625\,\mu\mathrm m^2$. A free 2D Brownian particle accumulates $4D\tau_B=d^2$. Matching the dilute PRE calibration of 36 sweeps per $\tau_B$ therefore requires a free root mean squared jump $d/6$ per attempted move. This fixes one moment of a jump distribution.

The 2013 simulations use a square periodic cell of $N=16000$, 80 pins at 0.5%, at least 15 independent disorder configurations, a full freezing and melting cycle, up to $5\times10^5$ equilibration sweeps per setting and $10^5$ acquisition sweeps (PRE). PRE §III sequentially inserts random centres with minimum distance $a$ then selects pinned particles at random. With $n=1/(\pi a^2)$, this procedure gives hard-disk coverage $n\pi(a/2)^2=0.25$ (25%). The text also prints 0.25%, which would require minimum separation $0.1a$. Both specifications cannot hold simultaneously. The dipolar particles in production are point particles. The insertion exclusion radius applies to initialization. [Preprint p. 2](https://arxiv.org/pdf/1305.3787) · [PRE p. 3](https://d-nb.info/1095485873/34)

## What was plotted

Each row compares the two regions for one setting only. Region I is near a pin, region II farther than the far threshold from **every** pin. Intermediate particles are omitted. PRE §V expressly includes pins for its bond-order statistic. PC-1353 asks for mobile-particle MSD. The PRL caption does not fully specify how membership is updated. In §5.3 of the companion EPJ article the authors assign free particles to groups at the first step and retain the assignment, and discuss a possible reversal under reassignment, citing the Letter as ref. 77. The thesis likewise uses initial groups. These different thermodynamic settings, cuts and possible estimators confound a direct mechanistic comparison. [EPJ Special Topics §§5.2–5.3, Figs. 11–13](https://kops.uni-konstanz.de/server/api/core/bitstreams/b23ca6ed-1761-4d48-9a9b-458d44c51330/content) · [Thesis pp. 82–84](https://kops.uni-konstanz.de/entities/publication/f51bc5a8-5cfc-466d-b8b2-1d06457fa2ea)

| Figure, phase | $\Gamma^{-1}$ | lag in $\tau_B$ | near | far | ratio | reading sensitivity |
|---|---:|---:|---:|---:|---:|---:|
| PRL 4d, solid | 0.0117 | 10 | 1.690 | 1.535 | 1.101 | 1.083–1.119 |
| PRL 4d, solid | 0.0117 | 16 | 1.959 | 1.696 | 1.155 | 1.135–1.176 |
| PRL 4d, solid | 0.0117 | 24 | 2.221 | 1.765 | 1.258 | 1.235–1.281 |
| PRL 4d, hexatic | 0.0143 | 16 | 3.055 | 3.455 | 0.884 | 0.868–0.900 |
| PRL 4d, fluid | 0.0154 | 16 | 4.373 | 5.350 | 0.817 | 0.800–0.834 |
| Supplement 1d, solid MC | 0.01429 | 16 | obscured | 2.618 | unresolved | 0.951–1.048 |
| Supplement 1d, solid MC | 0.01429 | 64 | 4.352 | 4.127 | 1.054 | 1.009–1.108 |
| Supplement 1d, solid MC | 0.01429 | 256 | 10.214 | 8.379 | 1.219 | 1.158–1.283 |
| Supplement 1d, solid MC | 0.01429 | 1024 | 33.054 | 24.197 | 1.366 | 1.287–1.445 |
| Thesis 4.9d, solid | 1/109.6 | 10 | 1.170 | 1.438 | 0.813 | 0.792–0.838 |
| Thesis 4.9c, fluid | 1/51.5 | 10 | 5.280 | 6.203 | 0.851 | 0.827–0.878 |

The two diagrams called solid in PRL Fig. 4 and supplement Fig. 1 use $\Gamma\simeq85.47$ and $69.98$, respectively. The close numerical similarity of the latter to the **experimental hexatic** $\Gamma\simeq69.93$ is essential when comparing curves. The PRL text places a crossover near 0.0144. Three example temperatures alone do not locate it. The supplementary movies cover $\Gamma^{-1}=0.01447$ and $0.0146$ and show window-averaged Voronoi order with pins marked, with neither raw identifiers nor solid trajectories. [PRL Fig. 4](https://kops.uni-konstanz.de/server/api/core/bitstreams/8aff4fc3-47ef-4422-8095-905e2c52a1d2/content) · [Supplement §§1–3, 5](https://journals.aps.org/prl/supplemental/10.1103/PhysRevLett.111.098301/supplemental_material.pdf)

## Reading and cross-checking

[read_msd.py](src/read_msd.py) uses the native plot rasters, tests axis ticks, takes the median ink row across five adjacent columns, and converts on log axes. At each chosen column it checks the expected number of curves. For separated traces the sensitivity limits span the observed ink plus two vertical pixels on each side. They allow opposing errors between curves. Where the far stroke overwrites the near stroke the near centre is left blank and the span uses both colours assuming overprinting within their joint envelope. No extrapolation through labels. The thesis reading uses vector segments interpolated in the plotted log coordinates, ±1 horizontal and ±5 vertical drawing units, with a seven-unit stroke. All intervals quantify graphical resolution only. Time origins, correlations, track counts, between-sample variance and sampling confidence intervals cannot be reconstructed from this procedure.

[check_msd.py](src/check_msd.py) extracts the lower-resolution published version using single-column intensity-weighted centres. All 36 ratios fall in the preprint reading ranges with maximum relative deviation 0.187%. It also follows the line and cubic Bézier paths of EPJ Fig. 12. The panel order differs from the thesis, and the printed couplings are 52 and 108. All 16 ratios fall within the thesis ranges, maximum relative deviation 0.431%. These close encodings provide numerical checks, not independent experimental repeats. [Full table](results/msd.csv) · [Paired checks](results/msd_encoding_check.csv)

EPJ Fig. 13 uses the fraction of all non-sixfold particles in a subsystem. Its digitized values near $\Gamma=87.46$ are about 0.0490 and 0.0481, using the EPJ cuts. In PRE Fig. 11, each isolated adjacent 5–7 dislocation instead contributes **two** particles, a bound pair **four** and a single disclination **one**, normalized by all $N$ including pins. Higher clusters are excluded. At $\Gamma\simeq85$ the respective 0.5% simulation guide vertices are 0.00160, 0.00641 and 0.000046. [baseline.py](src/baseline.py) retains the internal vertices, excluding clipped line endpoints. One drawing tolerance of ±0.1 point gives roughly ±0.00046 in EPJ fraction and ±0.000021 in PRE fraction. The last digits in the CSV support reproducibility. An instantaneous isolated component can still be close to another dislocation with opposite Burgers vector. Neither a change in population nor an isolated component is itself an unbinding event. [PRE §§V–VI](https://d-nb.info/1095485873/34)
