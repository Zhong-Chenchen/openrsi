# What changes when a pin moves off its lattice site?

## Experimental target and the matched simulation

The [digitized experimental curve](results/msd.csv) at $\Gamma=1/0.0117$ and lag $16\tau_B$ has near and far MSDs 1.95887 and 1.69582, a ratio of 1.15512. The published isolated-defect counts, bond-order measurements and mobility figures motivate a trajectory test. The published figure readings are the experimental baseline. The particle-level calculations below use our reduced-box Metropolis trajectories. [Protocol and sources](baseline.md) · [Original Letter](https://arxiv.org/abs/1305.3787) · [Defect study](https://d-nb.info/1095485873/34) · [Further mobility study](https://cpl.iphy.ac.cn/fileCPL/journal/article/cpl/html/2021/0256-307X/0256-307X-2021-38-10-106101.html)

For each map, write $E=M_N-M_F$ for the mobile near-minus-far mean squared displacement in units of squared particle radii $(d/2)^2$. Near and far use the distance to the closest pin at the origin, less than $8d$ or greater than $24d$. The primary comparison is $D=E_O-E_L$ for random offsite pins $O$ and their assigned lattice controls $L$. Both placements use the same seven anchored identities, initial mobile sites and proposal streams. All 15 map pairs have equal weight. The 95% intervals below are Student intervals over the 15 paired values, with 14 degrees of freedom. Time windows on a given map are dependent. [Design, preparation and sampling](series.md)

The cold primary estimate uses all 240 integer origins from 1 to 240 Brownian times. It gives $E_O=-0.02626$ [−0.07944, 0.02693], $E_L=-0.21128$ [−0.23530, −0.18726] and $D=0.18502$ [0.12856, 0.24148], positive on all 15 maps. The offsite placement alleviates near-pin suppression relative to the lattice control. Its own near–far interval includes zero. This limits the inference about the positive excess in the experiment.

![Near versus far with matched identities and the four kinetic controls](results/paired-trajectory/contrasts.png)

## Does exchanging group membership explain the effect?

For paths $P,Q\in\{O,L\}$, let $F(P,Q)$ denote the near-minus-far contrast of squared displacements from path $P$ grouped by the mobile identities selected on path $Q$ at the corresponding origins. Reversing the order in which paths and labels are changed gives two exact additive decompositions. Average them to obtain

$$
D_{\rm path}=\tfrac12[F(O,L)-F(L,L)+F(O,O)-F(L,O)],
$$

$$
D_{\rm label}=\tfrac12[F(L,O)-F(L,L)+F(O,O)-F(O,L)].
$$

Their sum is $D$. The cold path contribution is **0.19769** [0.14065, 0.25473] and the label contribution **−0.01267** [−0.01636, −0.00898]. On this definition the label change offsets some of the increase. This is an algebraic decomposition of paired paths that diverge after equilibration. [Maps and crossed assignments](results/paired-trajectory/maps.csv) · [Analysis code](src/paired_trajectory.py)

As a second check, keep the initial mobile identities satisfying the corresponding band criterion under **both** pin placements. These fixed groups give $D=0.20313$ [0.14455, 0.26170]. For the displacement $u$ of an identity let $c$ be the mean displacement of its original six reference-lattice neighbors, including zero displacement for any pin. The six are fixed by initial geometry for both runs. The exact expansion

$$
|u|^2=|c|^2+|u-c|^2+2c\cdot(u-c)
$$

gives paired contrasts 0.05364, 0.14887 and 0.00062, respectively. Fixed identities can cease to be neighbors. These quantities describe motion relative to the reference lattice. At $\Gamma=70$ and lag $64\tau_B$, the primary paired contrast is 0.72873 [0.36876, 1.08870] and the fixed-group contrast is 0.75201. The latter splits into 0.23644, 0.56025 and −0.04468. The warmer stage follows the cold stage within each history. The tabulated t intervals, sign tests and 20,000 paired resamples use the map as the sampling unit. [All estimates](results/paired-trajectory/summary.csv)

## Which kinetic restrictions change the contrast?

At $\Gamma\simeq85.47$, restart from the ordinary state at $0,16,\ldots,240\,\tau_B$. For each start, the four dynamics share that placement's start state, labels and random numbers for $16\tau_B$. This construction uses 16 non-overlapping windows. Pairing the branches controls initial geometry within each placement. Keep the denominators and sums over all selected particle–windows within each band of a map. The sparse initial test used four of these starts. The follow-up completed the grid and added the fixed-$Q$ control after examining the three other modes. All kinetic comparisons are exploratory.

| Acceptance rule after the thermal test | Mean paired D | 95% interval | Positive maps |
|---|---:|---:|---:|
| Open dynamics | 0.17499 | [0.10890, 0.24107] | 15/15 |
| Fix the number of isolated 5–7 components | 0.15721 | [0.09554, 0.21889] | 15/15 |
| Fix total absolute coordination charge $Q$ | 0.07124 | [0.02964, 0.11285] | 14/15 |
| Freeze the full Delaunay graph | 0.00718 | [−0.02151, 0.03587] | 8/15 |

Let $Q=\sum_i|6-z_i|$ over all sites with Delaunay degree $z_i$, including pins. Its conservation blocks a net change in absolute coordination defects per proposal. It still allows some defect glides, exchanges and changes of connectivity. Fixing the isolated 5–7 count permits formation of a neutral connected quartet and compensating changes. The two count restrictions have overlapping, non-nested allowed moves. Freezing the graph restricts even exchanges preserving both counts. Each restriction is a symmetric endpoint test, with forbidden move probability returned to the current state. [Detailed balance and local graph algorithm](kinetics.md) · [Three-mode study including the pilot](branch_study/results.md)

The open-minus-fixed-isolated difference in $D$ is 0.01777 [−0.01253, 0.04807]. The open-minus-fixed-$Q$ difference is **0.10374** [0.06417, 0.14332], positive on every map. The difference between fixed $Q$ and frozen graph is **0.06406** [0.02195, 0.10618]. Their mean single-move acceptance fractions across both placements are 0.633624 and 0.633540, respectively. Conditional dynamics and the spatial distribution of vetoes can differ even at similar overall acceptance. The direct open-minus-frozen contrast is 0.16781 [0.09847, 0.23714]. The data support contributions from paths sensitive to changes in coordination and from rearrangements that remain available at fixed total absolute charge. These interventions reroute trajectories, so their contrasts cannot be assigned as causal percentages to specific microscopic events.

## Relation to observed topological events

The [event analysis](event_series.md) uses the dense origin grid. A split is a circuit-validated breakup of a neutral cluster into two isolated 5–7 units with opposite Burgers vectors. For the sustained definition both must be trackable for at least $1\tau_B$ within the window. Subtract the map's far MSD from each squared displacement, mark direct participants, and divide by the total number of particle–windows in each band. The marked near-minus-far contribution plus its complement equals the observed contrast. The paired contribution of sustained splits is 0.00294 [0.00134, 0.00454], or 1.59% of the paired dense-grid estimate (paired resampling interval 0.89% to 2.44%). Including any split gives 14.36%, and taking the union of births and splits gives 30.10%. The overlapping definitions, finite detection cadence and possible extended displacements restrict the interpretation. [Per-definition results](results/event-series-check/proportions.csv)

Thus the direct windows of persistent split participants cover little of this model's placement effect under the stated centering. The strong sensitivity to the broader graph restriction identifies a role for local rearrangement. Defect creation, glide, strain relaxation and cooperative motion can all influence those rearrangements. The distinction between these processes in the experimental solid remains open.

## Independent review and data guide

The compact [block data](results/paired-trajectory/branch_blocks.csv) contain 1,920 rows (15 maps × 2 placements × 4 rules × 16 blocks). Each row gives a seed, placement, rule, zero-based block, accepted and vetoed trial counts, the sum of accepted squared jumps in simulation length units, and the near/far counts and sums of squared displacements in squared particle radii. The 385,136,640 attempted moves per rule are Monte Carlo trials, with 15 independent layout seeds for uncertainty.

[review_pairs.py](src/review_pairs.py) with the extraction flag verifies trajectory and array digests, reads endpoint coordinates, computes periodic distances to all seven pins directly, and reconstructs each row. The default offline pass uses the compact tables to recompute ratios of pooled sums, contrasts and t intervals. It also checks both crossed-displacement identities, the common-neighbor expansion, and the dense centered-event budgets independently. [Complete output](check_output.txt)

There are 69,120 open frames checked against their sources and 4,320 filtered graph checks with fresh periodic triangulations (three times per segment). Re-reading the 180 original and 60 additional branch records gives a maximum endpoint energy discrepancy of $8.02\times10^{-11}$. The pilot 135310 was kept separate. Unwrapped coordinate checks over 60 histories found zero single-frame minimum-image discrepancies. [Three-mode verification](branch_study/verification.json) · [Charge verification](branch_study/charge_verification.json) · [Unwrapped coordinates](results/paired-trajectory/unwrapped.json) · [Rebuild instructions](README.md)
