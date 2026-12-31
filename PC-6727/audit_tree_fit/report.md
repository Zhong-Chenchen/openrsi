# Brazil AIDS count model on geographic trees

## Scope and result

For 2010 AIDS deaths, this directory fits a six-parameter, permutation-invariant discrete joint distribution that retains the zero counts. Its marginal arithmetic conditional mean is exactly $a x_i^\beta$. On the 5,565-municipality census frame, the tree model has full log likelihood −5260.42519 and BIC 10572.59589. The independent negative-binomial model has log likelihood −5317.65573 and BIC 10669.80847. The decrease of 97.21258 is an in-sample comparison, using $n=5565$ in BIC. It uses one geographic tree per layer and does not require a matrix-tree determinant.

After conditioning on the observed positive mask, the full-fit mark log likelihood is −2820.85986. Its conservative six-parameter BIC score is 5686.73284 for 1,812 positive municipalities. The conditional count-scale comparisons are given below. The refitted absolute-fit checks still show residual spatial dependence, so this is a partial result for one series rather than a resolution of the twelve-series problem.

The fixed-tree copula construction is established work. Kirshner, *Learning with Tree-Averaged Densities and Distributions* (NeurIPS 2007), equations (4)–(8) and section 5.2, explicitly describes tree-structured copulas, averages over trees, and a two-layer precipitation occurrence/amount model. The existing prototype and literature audit describe the all-tree mixture. This fit selects a single location-defined tree in each layer. [Kirshner 2007](https://proceedings.neurips.cc/paper_files/paper/2007/file/731c83db8d2ff01bdc000083fd3c3740-Paper.pdf) · [Prototype literature audit](../audit_tree_proto/literature.md)

## Data and graph

The source reconciliation is loaded by `scripts/audit_americas.py` from the pinned local public-data cache. The 5,565-row census join includes 1,812 positives, 2,560 explicit AIDS zeros, and 1,193 municipalities absent from the AIDS file. The last group is assigned zero *recorded municipal deaths* on the census frame. Municipalities sum to 12,105 deaths, and 46 additional state-only deaths are outside this municipal frame. The source, frame and independent audit are described in [baseline.md](../baseline.md) and [audit_counts/findings.md](../audit_counts/findings.md).

Coordinates are transformed to 3D Earth-centered points on a sphere of radius 6,371 km. Input rows are sorted by the municipality key before any geometry is constructed. For each layer, the symmetric graph joins each location to its $k$ nearest neighbors, with $k=8$ and then successively doubled if the graph is disconnected. A minimum spanning tree of this fixed connected graph is used. The census status graph needs $k=16$. The positive-mark graph needs $k=8$. When generating another zero mask, the mark tree is rebuilt using only the active locations. A subset of size zero or one has no mark edges. All observed municipality coordinates are distinct. This rule supplies a connected tree for every active subset, including masks whose induced subgraph would be disconnected.

## Joint law and arithmetic mean

Let $t_i=\log x_i-\overline{\log x}$, $\mu_i=\exp(c+\beta t_i)$, and $r_i=\exp(g_0+g_1t_i)$. Let $f_i$ be a negative-binomial mass with mean $\mu_i$ and size $r_i$. Set $q_i=1-f_i(0)$ and $f_i^+(y)=f_i(y)/q_i$ for $y\ge1$. The binary status $Z_i$ has mass $1-q_i$ at zero and $q_i$ at one.

For each status edge use the discrete rectangle probabilities of a Frank copula with parameter $\theta_s$. For each positive-mark edge use rectangles of a Frank copula with parameter $\theta_m$. Write $R^s_{ij}$ and $R^m_{ij}$ for each edge's joint mass divided by the product of its univariate masses. For $A=\{i:z_i=1\}$, the full joint mass is

$$
P(Z=z,Y_A=y_A)=\prod_i P(Z_i=z_i)\prod_{ij\in T_s}R^s_{ij}
\quad\times\quad
\prod_{i\in A}f_i^+(y_i)\prod_{ij\in T_A}R^m_{ij}.
$$

Each product is a normalized tree distribution. Rooting either tree makes every edge a normalized conditional probability. Every marginal of the mark layer remains $f_i^+$ for each possible $A$ containing $i$. Thus $E[Y_i\mid Z_i=1,Z_{-i},x,\mathrm{coords}]=\mu_i/q_i$ and $E[Y_i\mid x,\mathrm{coords}]=\mu_i=a x_i^\beta$, regardless of the status dependence. The active-set-dependent mark graph therefore preserves the arithmetic-mean scaling constraint.

The full-frame fit gives $(c,\beta,g_0,g_1,\theta_s,\theta_m)=(-1.025844015,1.307377033,0.469601556,0.198968539,1.184373404,1.787110952)$ with $\overline{\log x}=9.415370282$, so $a=1.61644239\times10^{-6}$. Three starts have log likelihoods within $3.7\times10^{-9}$. The saved $β=1$ refit has BIC 10977.58422, a within-family increase of 404.98833. The $β$ comparison is conditional on this model family and its search. The absolute-fit failures below limit its use as a reliable conclusion about the indicator.

## Conditional positive-count comparisons

The original four Gaussian and lognormal reference models are continuous densities, while AIDS deaths are integer counts. For a common count observation channel, `rounded_reference.py` maps a continuous draw to the nearest integer and conditions on a positive integer, then refits each family to the 1,812 positive observations. For example, an integer $k\ge1$ receives probability $P(k-0.5\le X<k+0.5\mid X\ge0.5)$. The original mean/variance parameterizations and parameter bounds are retained. Two optimizer starts agree for each reference, but no global optimum is proved. All BIC values use $n=1812$.

| Positive-mask conditional model | Log likelihood | Parameters counted | BIC |
|---|---:|---:|---:|
| Tree mark layer, parameters fitted on full frame | −2820.85986 | 6 | 5686.73284 |
| Rounded L2 | −2868.56680 | 3 | 5759.64016 |
| Rounded L | −2846.08813 | 4 | 5722.18500 |
| Rounded G1 | −3021.14508 | 3 | 6064.79673 |
| Rounded G | −3017.43453 | 4 | 6064.87780 |

Only five fitted quantities appear in the mark likelihood itself. Counting all six parameters from the full fit is a conservative convention. These are likelihood scores using the observed positive mask. The tree parameters were fitted on the full frame, and the rounded references were fitted conditionally. These rounded-reference scores are a specified observation-channel comparison, rather than the original unrounded continuous-density BICs, which were reproduced separately in `results.json`.

The person reference is a multinomial with a fixed observed total. `person_reference.py` fits it after conditioning on every selected count being positive and the sum being 12,105. It obtains log likelihood −3839.46344, $\hat\beta=1.10211001$, and BIC 7686.42906 with one free parameter. The calculation uses independent zero-truncated Poisson variables with rates $\lambda_i=\tau\,x_i^\beta/\sum_jx_j^\beta$, conditioned on their total. The arbitrary tilt $\tau$ is chosen to center the total. Fourier coefficients with 2,048 and 4,096 points agree to the shown precision. A Chernoff bound on the 2,048-point alias probability is $5.52\times10^{-79}$, and an independent enumeration of all 21 positive compositions of 8 into three counts agrees to $1.2\times10^{-15}$ in log probability.

Let $Q(y\mid Z)$ be the tree mark probability and $S=\sum_iY_i$. Then $Q(y\mid Z,S=12105)=Q(y\mid Z)/Q(S=12105\mid Z)\ge Q(y\mid Z)$. Consequently 5686.73284 is an **upper bound** for the tree's six-parameter BIC score after conditioning on that same fixed total. It is at least 1999.69623 lower than the fitted person model's conditional BIC, subject to the numerical optimizer and the BIC convention. This bound avoids treating an unconditional random-total mass as though it were already conditioned on the total.

## Recorded-row sensitivity

Using only the 4,372 municipal AIDS rows present in the source retains all 2,560 explicit zeros and all 1,812 positive observations. The independent model has BIC 10325.78079. The tree model has log likelihood −5092.37621, BIC 10235.05028, and $\hat\beta=1.24472104$, a BIC decrease of 90.73051. Its within-family $\beta=1$ BIC is 10481.62466. The full parameter vector and multistart runs are in `recorded_results.json`. Its mark layer, evaluated with six parameters, has conditional BIC 5679.78598. It also retains positive spatial residual structure across the twenty PIT randomizations recorded in that file.

## Verification and compatibility

An enumeration of all $3^4=81$ outcomes in a four-city finite-support hurdle model, rebuilding the active mark tree for every mask, sums to 1.0000000000000000 and reproduces every marginal to $1.67\times10^{-16}$. For 100 observed edges per layer, independent 60-digit Frank-CDF rectangle calculations agree with the implemented ratios within $8.89\times10^{-16}$. The status edge conditionals sum to one within $4.45\times10^{-16}$. Swapping edge endpoints changes any tested ratio by at most $1.34\times10^{-15}$. Ten independent input permutations produce identical canonical tree edges and identical log-likelihood components. Seven independently evaluated negative-binomial mass-and-mean sums, with analytical residual tails, have relative mean error at most $6.78\times10^{-15}$. Eighty-digit interval checks on 30 observed cells for each rounded continuous reference differ by at most $4.28\times10^{-13}$ in log mass. See `results.json` and `verification.json`.

For compatibility, the binary tree is rooted deterministically. After conditioning on the full status vector, the positive tree is also rooted deterministically. Each observed zero or positive count defines a conditional CDF interval. One independent uniform draw inside each interval gives a randomized joint Rosenblatt transform. At the generating parameters these transformed values are independent uniforms. Applying the normal inverse CDF permits the original skewness, kurtosis and population-rank $K_3$ statistic to be used on count residuals. The first preset randomization, seed 6727702, gives $K_3=7.7793810$ and nominal $\chi^2_3$ tail 0.05080. Over seeds 6727702–6727721, the nominal tails range from 0.01836 to 0.70106 and signed nearest-16-neighbor Moran statistics range from 0.03772 to 0.05437. These values are sensitive to discrete PIT randomization.

A parametric bootstrap generated 199 complete zero masks and positive-mark samples from the fitted joint distribution. Each simulation rebuilds its positive-node tree, refits all six free parameters, and applies a fresh randomized joint Rosenblatt transform. With add-one counting, the $K_3$ exceedance count is 4/199, giving $p=0.025$. The two-sided signed 16-neighbor Moran exceedance count is 0/199, giving $p=0.005$. For squared residuals the corresponding count is 4/199, giving $p=0.025$. The observed $K_3$, signed $I_{16}$, and squared $I_{16}$ are 7.77938, 0.04925, and 0.01067. Thus this model does not pass the 5% refitted compatibility and spatial checks for the preset randomization. These are exploratory checks after model search, rather than multiplicity-adjusted tests. The bootstrap uses one optimizer start for each simulation, with alternate starts after a convergence failure, while the observed fit used three starts. The interval-inverse sampler agrees with 300 independent high-precision CDF calculations to $7.78\times10^{-16}$. The draws and refit outcomes are in `calibration_draws.csv` and `calibration_summary.json`.

BIC uses the city count as its effective sample size despite geographic dependence. The tree is a sparse, location-chosen approximation with constant Frank dependence on its edges, and the observed data were used in model exploration. No calculation here establishes a solution for the other eleven series.

One can see the independence of the randomized scores directly. For given statuses, their traversal fixes one interval per site, whose length is the conditional probability of that status given the parent. These Cartesian boxes partition the unit cube up to boundaries. On each status box the mark traversal subdivides the active sites' intervals using the conditional positive-count probabilities given their mark parents. Since the status vector already fixes the mark tree, the final boxes again partition the cube. Each has volume equal to the joint probability of its count vector. Uniform sampling inside the selected box therefore gives a uniform point in the entire cube under the fitted law at known parameters. An empty active set requires no subdivision.

## Reproduction

From the `PC-6727` directory, use the cached public inputs and the pinned Python environment. Each command writes only under `audit_tree_fit/`.

```sh
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
PY=python3
$PY -B audit_tree_fit/fit.py > audit_tree_fit/run_output.json 2> audit_tree_fit/run_errors.log
$PY -B audit_tree_fit/rounded_reference.py > audit_tree_fit/rounded_reference_output.json 2> audit_tree_fit/rounded_reference_errors.log
$PY -B audit_tree_fit/person_reference.py > audit_tree_fit/person_reference_output.json 2> audit_tree_fit/person_reference_errors.log
$PY -B audit_tree_fit/recorded.py > audit_tree_fit/recorded_output.json 2> audit_tree_fit/recorded_errors.log
$PY -B audit_tree_fit/verify.py > audit_tree_fit/verification_output.json 2> audit_tree_fit/verification_errors.log
$PY -B audit_tree_fit/calibrate.py --count 199 --label calibration > audit_tree_fit/calibration_output.log 2> audit_tree_fit/calibration_errors.log
```

The chronological execution record, first baseline command's working-directory failure, interrupted calibration and retry are in [log.md](log.md). Numerical parameters and per-start optimizer statuses are saved alongside the reported results.
