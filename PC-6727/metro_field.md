# A spatial probability model for 2013 US metropolitan GDP

For 381 US metropolitan areas the fitted conditional arithmetic mean in millions of dollars is $0.0113543\, x^{1.114773}$. The estimated mean ratio when population doubles is 2.16561. The innovation version of the 2016 compatibility statistic has $K_3=2.92044$, nominal $p=0.40406$, refitted $p=0.2675$. The earlier finite-mixture model failed this calibration. This is a partial result for one of the twelve series, conditional on the design, the model family and the diagnostics used.

## Observation frame

[metro_2013.csv](evidence/metro_2013.csv) is the decoded US table from [the pinned PC-6728 archive](https://github.com/Schuture/physics-commons-solutions/tree/23dae078713656537c663ef0c25ef108db0b8428/swarm/PC-006728). The [input manifest](evidence/inputs.json) gives the API URL and SHA-256. It is a third-party table with its original provenance. The columns are the source metropolitan name, population in residents, GDP in millions of current USD, and latitude and longitude in degrees. The coordinates are proxies. All 381 GDP values are positive, minimum 1,875, sum 15,079,920. Total population is 270,277,514. No zero filter enters this fit. The [crosswalk audit](scripts/audit_americas.py) and [source reconciliation](baseline.md) match these observations against both author snapshots. The [2016 article](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC4968456/fullTextXML) and the [author's October code](https://github.com/edugalt/scaling/tree/6118c7f68e4794697304f7276b80e3e40dc2623c) define the reference calculations.

## Spatial filter

Condition throughout on all populations and coordinates. Put $t_i=\log x_i-\overline{\log x}$. Use Euclidean chords on a sphere of radius 6371 km. Let $A$ be the directed nearest-neighbor adjacency plus its transpose, $D_A$ its diagonal degree matrix and $H=D_A^{-1/2} A D_A^{-1/2}$. Mutual links have weight two. All nearest neighbors are unique on this sample. With $u_{ij}=\sqrt{3}d_{ij}/R$, let

$$
K^0_{ij}=(1+u_{ij})e^{-u_{ij}},\qquad
K_{ij}=\frac{K^0_{ij}}{\sqrt{\|K^0_{i:}\|_2\|K^0_{j:}\|_2}},\qquad
M=I+\lambda H+\rho K .
$$

The radial Fourier transform of $(1+ar)e^{-ar}$ in three dimensions is $32\pi a^3/(a^2+\omega^2)^3$. Its positivity and the diagonal congruence give $K\succeq0$. The edge inequality $2|z_i z_j|\le z_i^2+z_j^2$ gives $\|H\|_2\le1$. Thus $\lambda_{\min}(M)\ge1-\lambda>0$ for $0\le\lambda\le0.85$ and $0\le\rho\le5$. [Fourier derivation](audit_gdp/derivation.md)

Let $f,g,h$ be $(\mathrm{lat}-38)/10$, $(\mathrm{lon}+95)/20$, and $\log(d_{i,(8)}/200)$ respectively, each clipped to $[-1.5,1.5]$. The distance is to the eighth other city in km. Use

$$
D_i=(1,t_i,f_i,g_i,h_i,h_i^2,f_i^2,g_i^2,f_i g_i),\quad
s_i=\tfrac12\operatorname{expit}(D_i\theta),\quad
d_i^*=s_i/\|M_{i:}\|_2,\quad B=\operatorname{diag}(d^*)M .
$$

The coordinate and spacing terms control dispersion. They enter the mean correction below. The construction gives an invertible map with row norms below $1/2$. Reordering cities by a permutation $P$ transforms $B$ to $PBP^\top$ and permutes the recovered shocks. This removes the arbitrary conditioning order that affected earlier calculations.

## Distribution, mean and density

Write $r=\pi/\sqrt3$, $a_q=1+q/r$, $b_q=1-q/r$ and $|q|\le0.8$. Draw independent $W_j\sim\operatorname{Beta}(a_q,b_q)$ and set $U_j=\operatorname{logit}(W_j)/r$. For $|v|<r$ define

$$
C(v)=-\log\!\left(\frac{\sin(\pi v/r)}{\pi v/r}\right),\qquad C(0)=0.
$$

Integrating the beta density gives $E\exp(vU)=\mathrm B(a_q+v/r,b_q-v/r)/\mathrm B(a_q,b_q)$ when $|q+v|<r$. The gamma reflection identity reduces its logarithm to $C(q+v)-C(q)$. In particular,

$$
\psi_i=\sum_j[C(q+B_{ij})-C(q)],\qquad
\log Y_i=c+\beta t_i-\psi_i+(BU)_i.
$$

Independence cancels the sum in the first exponential moment exactly. Hence $E[Y_i\mid x,\mathrm{locations}]=e^{c+\beta t_i}=\alpha x_i^\beta$ with $\alpha=\exp(c-\beta\overline{\log x})$. Both first and second moments exist since $|q|+2\max|B_{ij}|<1.8<r$. Dependence comes from shared shocks, with $\operatorname{Cov}(\log Y)=C''(q)BB^\top$.

For $u=B^{-1}(\log y-c-\beta t+\psi)$ the negative log likelihood is

$$
\sum_i\log y_i+\log\det B-\sum_i\log f_q(u_i),\qquad
f_q(u)=\frac{r\exp(qu-C(q))}{(e^{ru/2}+e^{-ru/2})^2}.
$$

The code uses a Cholesky solve on $M$ and a diagonal rescaling. The determinant and the data Jacobian both enter every score. There are 14 free parameters at fixed range. The slope is in $[0.01,3]$, the scale intercept in $[-4,2]$ and the other eight scale coefficients in $[-2,2]$. The intercept $c$ is unrestricted. L-BFGS-B uses an analytic gradient and three starts, with $(q,\rho)=(0,0.6),(0.35,1.3),(-0.1,0.2)$, ordinary log regression for the slope and intercept plus 0.04 on the latter, $\lambda=0.14$ and scale intercept 0.12 with zero slopes. Full bounds, stopping conditions, simulation and saved fitted parameters are in [the estimator](scripts/metro_field.py) and [fit.csv](results/metro_field/logistic_500/fit.csv). The three observed objective values agree within $2.0\times10^{-9}$. This is a numerical multistart result.

## Likelihood comparisons and compatibility

Use $\mathrm{BIC}=2\,\mathrm{NLL}+k\log(381)$, retaining the original city-count convention under dependence. At the working range of 500 km the fit has $c=9.637851$, $\beta=1.114773$, $q=0.770014$, $\lambda=0.147762$, $\rho=0.636536$, NLL 3560.779191 and BIC **7204.757574**. The best continuous reference is L2 at 7328.629283, followed by L at 7331.906940, G at 7443.727699 and G1 at 7639.372614. The improvement over L2 is **123.871709**. Retaining all nine scale terms but re-estimating with independent shocks at the city level ($B$ diagonal) gives BIC 7270.955659, with only the nearest-neighbor filter 7237.765939, and with only the regional filter 7209.703459. [Reference fits](results/baseline/fits.csv) · [Spatial ablations](results/metro_field/logistic_500/ablations.csv)

For a correlated, non-Gaussian response the independent normal pivots are

$$
z_i=\Phi^{-1}\!\left(I_{\operatorname{expit}(r u_i)}(a_q,b_q)\right).
$$

For known parameters these are independent standard normals by inversion and the probability integral transform. Use the paper's skewness, kurtosis and size-rank test on these city-indexed innovations. This is an extension of its residual definition to the joint law. With $r_s$ the Spearman correlation of population with $z$, the released convention is $K_3=Z_\mathrm{skew}^2+Z_\mathrm{kurt}^2+[(n-3)/1.06]\arctan^2(r_s)$. The extra checks are Anderson–Darling, KS, $|\operatorname{corr}_{rank}(x,z^2)|$, maximum absolute pivot, Pearson and Neyman sums of squared level errors divided by fitted and observed levels respectively, and $|I_k+1/(n-1)|$ for signed and squared pivots with $k=1,4,8,16$. Here $I_k=v^\top W_k v/(v^\top v)$ for centered values $v$ and a row-average over the $k$ closest other cities. The absolute deviation makes either direction of Moran dependence count.

Each of 399 simulated vectors uses the fitted law at the fixed design. Refit all coefficients from the generating parameters, then recompute each diagnostic. The right-tail probability is $(1+\#\{T^*\ge T\})/400$. For $K_3$, 106 replicates reach the observed statistic, giving **0.2675**. The other 14 checks give 0.275 to 0.9875, including signed and squared $I_{16}$ at 0.4875 and 0.6225. These are individual tests using the same draws. They assess the fixed candidate after exploratory search. [All tests](results/metro_field/logistic_500/tests_6727403.csv) · [Refits](results/metro_field/logistic_500/draws_6727403.csv)

## Does the mean scale linearly?

| Fixed range, km | Free β | Free BIC | BIC at β=1 | Fixed minus free |
|---:|---:|---:|---:|---:|
| 250 | 1.122759 | 7206.798 | 7258.969 | 52.171 |
| 500 | 1.114773 | 7204.758 | 7338.113 | 133.356 |
| 900 | 1.104491 | 7206.767 | 7311.588 | 104.821 |

At 500 km the basic 95% bootstrap interval for $\beta$ is [1.087905, 1.138477] from the 399 free-model refits. Separately simulate 199 responses under the constrained ML fit and refit both hypotheses to each response. The observed likelihood ratio statistic $2(\ell_{\rm free}-\ell_{\rm null})=139.298718$ exceeds all simulated values (maximum 7.639613), giving an add-one $p=0.005$. The result supports exclusion of $\beta=1$ within this fitted family. The Monte Carlo resolution is 0.005. The range is treated as a design choice in each row. Only the 500 km candidate received this calibration. [Null simulations](results/metro_field/logistic_500/null_refits.csv) · [LR check](results/metro_field/logistic_500/null_test.json)

The constrained fit reached $q=0.8$, and 208/399 free-model bootstrap fits reached that bound. The basic interval and the plug-in null calibration can be affected by the boundary. Relaxing the tilt limit to 1.25 guarantees the first moment throughout the larger family. It gives $\hat q_{\rm null}=0.85261$, null BIC 7337.949542 and free $\hat\beta=1.114773$. Spatial designs, shock laws and scales were explored on this same cross section. These probabilities and the stated BIC penalties condition on the selected specification. [Wider tilt sensitivity](results/metro_field/logistic_500/first_moment.csv) · [Candidate history](log.md)

## Integer person model

Keep units of one million USD per token. Using the positive, equal-total tables in [witnesses.csv](audit_gdp/witnesses.csv), the factorial bounds in [the audit](audit_gdp/derivation.md) give $\log P_\beta(y)\le-369834$ for every real exponent in the person model. Indeed for either witness $w$, $\log[P_\beta(y)/P_\beta(w)]$ is affine in $\beta$ with slope $\sum_i(y_i-w_i)\log x_i$. The two witnesses bound opposite half-lines at 1.12. Their probabilities are each at most one, even conditional on a common total and positivity. [Rational endpoint calculation](audit_gdp/count_bound.py)

For a common counting measure round each continuous $Y_i$ to its adjacent integers with probabilities that preserve its conditional expectation. The mass at the observed integer vector $y$ integrates the density against $\prod_i(1-|v_i-y_i|)_+$, a kernel of integral one here. On its support let $a_i=-\log(1-1/y_i)$. The log-coordinate perturbation is bounded componentwise by $a_i$. Since $|\partial_u\log f_q|\le r+|q|$ and $\sigma_{\min}(B)\ge (1-\lambda)\min_i d_i^*$, the loss in log density is at most

$$
\sum_i a_i+\frac{(r+|q|)\sqrt n\,\|a\|_2}{(1-\lambda)\min_i d_i^*}.
$$

At the observed feasible parameters this evaluates to 2.459520 in floating point. Thus the rounded-law BIC is at most about **7209.677** versus the person-model lower bound **739668**. Conditioning the rounded law on a total or positivity event containing $y$ only raises its mass at $y$. The arithmetic-mean identity concerns the generative law before any such conditioning. The certificate compares integer masses. The four Gaussian and lognormal comparisons above use continuous densities in the same units.

## Independent reproduction

The [offline verifier](audit_gdp/metro_verify.py) recomputes all six free and constrained fits' scores from their coefficients using haversine chord distances, dense LU, beta integrals, and SciPy's combined normality statistic. It regenerates 399 vectors and evaluates each saved fit at its own simulated data, counts all 15 diagnostic tails, checks the 199 LR identities and tail count, re-derives the closed-form L2 score, tests row permutation and checks the person witnesses. Maximum discrepancies in refit NLL and $K_3$ are $8.79\times10^{-8}$ and $2.21\times10^{-7}$. [Complete review output](check_output.txt) · [Run commands](README.md)
