# What the released aggregates can and cannot identify

The phone workbook supplies, for city i, resident count N_i, sampled-user count U_i and sampled mean distinct same-city voice-call degree W_i. The workbook gives W_i only to 0.01, so L_i = round(U_i W_i) is a compatible integer edge-count example under the source paper's sampled directed-degree interpretation. It is not a uniquely observed edge count. The construction checks the full rounding-compatible range U_i(W_i - 0.005) <= L_i <= U_i(W_i + 0.005), with integer endpoints. It does not assert that any phone tie is a close physical contact.

The graph results below are conditional on a model in which U_i distinct phone IDs correspond one-to-one to a subset of N_i residents and W_i represents the induced directed graph's mean degree under the same arc rule used for the population. Equation (3) of the phone paper defines contacts to other sampled users in the same city, which motivates this model. Appendix A states that only the operator's outgoing call records were supplied, calls received from other operators were absent, and a recipient's location could not be inferred directly from the receiving event. The paper also discusses multiple phone IDs per person and estimates residence from originating call locations. The released city aggregates do not independently establish the one-ID-per-resident correspondence, complete inclusion of every eligible sample-to-sample arc, cross-operator filtering, or the exact rounding convention. The bound and constructions establish what follows if these assumptions are imposed on compatible aggregate data.

For the 99 exact IBGE-code matches, the largest possible sampled edge count per resident after the workbook rounds W_i to 0.01 is

\[
\max_i U_i(W_i+0.005)/N_i=2.760822243.
\]

The compatible integer maximum, computed from the closed 0.01 rounding interval, is max_i L_i/N_i = 2.7608221002. The continuous envelope above is retained to show the rounding convention. The smallest resident count is 228,332. Therefore every city has enough unobserved residents to complete the induced sample subgraph to a simple directed graph whose full-population mean degree is any prescribed value in [3, 7], after rounding the desired total edge count to an integer. The lower bound follows from L_i < 3N_i. The upper capacity condition is
\[
L_i+(N_i-U_i)(N_i-U_i-1)\ge 7N_i,
\]
and its correct direction is a lower bound on the left-hand side. It says that the compatible sampled edges plus the available unobserved-to-unobserved directed edges are enough to reach a total of 7N_i. The verified condition holds for every released row in src/independent.py, using the lower endpoint of the compatible L_i interval, so all compatible counts satisfy the capacity requirement.

There are three explicit constructions using the same released aggregates. The constant construction gives d_i=5 for every city and elasticity 0. A stronger witness adds a directed Hamilton cycle that interleaves sampled and unobserved vertices. Since every released U_i/N_i <= 0.304895, the cycle can avoid sampled-sampled arcs and is strongly connected. The negative-sign construction gives
\[
d_i=5\exp\{0.1[\log(N_i/A_i)-c]\},
\]
where c is the midpoint of the observed log-density range. Its realized elasticity of mean full-population degree with respect to log A after log N is removed is −0.100000014. The positive-sign construction reverses the sign in the exponent and gives +0.100000010. The compatible rounding calculation gives a slope error bound of 1.4625×10^-6, reported conservatively as 1.47×10^-6. All target means stay in [4.5561, 5.4872]. The Hamilton-cycle residual-capacity checks and the three realized slopes are reproduced by src/independent.py.

Consequently the city-level triples (N_i,U_i,W_i) alone do not determine a citywide call-degree elasticity or a unique close-contact number under this graph model. Other released information, including any independently verified city-specific degree distributions, may impose additional constraints and must be assessed separately. The fitted −0.04135 applies to the sampled outgoing voice-call degree W. A population interpretation needs additional assumptions or direct population-level observations.

## Count-level partial-identification envelope

The stronger statement above fixes one compatible integer edge count and supplies a Hamiltonian witness. A separate count-level calculation uses only what is released. For each city, let E_i be the unknown full directed edge count. Under the induced-graph assumption, the sampled subgraph contributes an integer L_i in the closed rounding interval, and the remaining possible arcs number N_i(N_i-1)-U_i(U_i-1). Thus

    L_i <= E_i <= L_i + N_i(N_i-1) - U_i(U_i-1).

If one also requires strong connectivity while allowing the sampled subgraph topology to vary over all graphs compatible with the aggregate, every one of the N_i-U_i unobserved vertices must have at least one outgoing arc. Strong connectivity also requires an arc from the sampled set to the unobserved set. These arcs are disjoint and all lie outside the sampled induced graph. Thus at least N_i-U_i+1 arcs must be added. Every strongly connected graph also has at least N_i arcs. The aggregate-level strong-connectivity lower endpoint is

    E_i >= max(N_i, L_i + N_i - U_i + 1).

All compatible counts in this data satisfy L_i > U_i-1, so the second term is active. This is an aggregate-level existence envelope. It does not claim that the released files reveal the sampled topology. The stronger fixed-topology Hamiltonian witness above adds a cycle with no sampled-sampled arc to the retained sampled edges and therefore checks a narrower, more conservative feasible set.

Attainment is explicit. Order the U_i sampled vertices consecutively in a Hamilton cycle, followed by the N_i-U_i unobserved vertices. The cycle then uses exactly U_i-1 sampled-sampled arcs and N_i-U_i+1 other arcs. Choose U_i-1 of the compatible sampled edges to be those cycle arcs, add the remaining L_i-(U_i-1) sampled edges arbitrarily, and fill any requested larger edge count with unused arcs incident to an unobserved vertex. This Hamilton cycle is a construction for attaining the bound. The necessary bound above holds for all strongly connected directed graphs, including graphs that lack such a cycle. The released fractions satisfy U_i<N_i and L_i>U_i-1 for every matched city, and src/independent.py checks the integer capacity inequalities.

Residualizing log area against log population and choosing each city endpoint according to the sign of the residual gives the following slope envelopes conditional on the (N,U,W) triples and the stated rounding rule. They are calculated by src/independent.py and are reported as bounds over graph completions, not as estimates. Additional sample information can restrict the feasible set.

| population control | free simple directed graphs | aggregate-level strongly connected graphs |
|---|---|---|
| 2010 census | [-13.599630520, +13.620732724] | [-12.674931119, +12.679089765] |
| 2013 annual estimate | [-13.923397293, +13.922789110] | [-12.936148979, +12.933080275] |
| 2019 annual estimate | [-14.450724273, +14.409499909] | [-13.374499750, +13.358012478] |
| 2022 census | [-14.977894263, +14.881735352] | [-13.863519623, +13.827404338] |

The wide intervals arise because the released aggregates leave almost all resident-to-resident arcs unspecified. Under the source paper's representativeness assumption the calibration path is alpha=0 and reproduces the sampled slope. A finite-population random-edge calibration using W_i(N_i-1)/(U_i-1) is alpha=1. Its area slopes are -0.105436311 for 2010, -0.089195313 for 2013, -0.058119934 for 2019 and -0.016022866 for 2022. These are sensitivity paths under explicit sampling assumptions. They are not observed corrections.

Rounding alone does not change the sign. With exact population and area, independent W_i +/- 0.005 choices give [-0.043407050,-0.039294972] for the 2010 specification. The simultaneous conservative area-plus-W bound remains [-0.043910856,-0.038791059], and the slope error bound used in the construction is 1.47 x 10^-6. Replacing 2010 population by 2013, 2019, 2020, 2021 or 2022 estimates leaves the point estimate negative. Sign changes require a different estimand or additional assumption, such as the administrative-area control (+0.002573974 after the two coherence exclusions), the 1.023 sample-to-population stress multiplier (+0.002157530), or a citywide graph completion. The administrative and multiplier results are exploratory.

The exact finite-count calibration breakpoints, witnesses retaining an arbitrary fixed sample topology, and distinctions between existential and all-compatible-count thresholds are documented in notes/calibration_audit_terra.md. The independent graph audit in notes/graph_audit_terra.md also derives a lower endpoint conditional on an entire sample outdegree sequence, subject to its stated hypotheses. These bounds are conditional on the observables used, rather than an assertion that all other published information has been incorporated.
