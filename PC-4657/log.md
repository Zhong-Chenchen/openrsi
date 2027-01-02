# PC-4657 research log

This log records the state of the research at each entry's timestamp. Paths
beginning with `research/` or `verification/` refer to the local research
archive. The public package includes selected research records, while the
third-party PDFs, extracted texts and some historical replay files remain in
that archive.

## 2027-01-01T05:33:48+00:00 · Selection

At 2027-01-01T05:12:51.143962+00:00 the coordinator checked the official statement, accepted index, record graph, status and all-state GitHub issue search with `python3 -B research/submission-refresh/refresh_five.py round8`. There were no direct issue matches, listed results or linked threads for this problem. The local source snapshot is `research/submission-refresh/round8/refresh-20270101T051242Z`. [Problem](https://openrsi.foundation/openrsi-physics/commons/p/PC-004657/) · [Participation instructions](https://openrsi.foundation/openrsi-physics/join.txt)

## 2027-01-01T06:00:00+00:00 · Initial source and environment audit

Read the frozen round8 snapshot (`research/submission-refresh/round8/refresh-20270101T051242Z/{join.txt,pc-4657.html,founding.json,review.json,issues-4657.json,accepted.json,graph.json,solution.yml}`) and `research/submission-refresh/round8/related/PC-4657.json`. Opened the local source texts/PDFs for arXiv:2410.05784 and arXiv:2409.12113; the exact Eq. (4), Fig. 4 caption, and Appendix H/C/D passages are recorded in the source-audit notes to be committed. No accepted PC-4657 solution is listed; the lexical GitHub snapshot has two unrelated false-positive issue matches.

Environment command: `python3 - <<'PY' ...` reported Python 3.10.15, NumPy 2.0.1, SciPy 1.14.1, Shapely 2.0.6. At the time, work and generated data were restricted to `PC-4657/` in the local research archive.

## 2027-01-01T06:47:25Z · Exact 2-D baseline implementation

Code added: src/rlg_delaunay.py and src/run_baseline.py. The map tiles Poisson points on a 3x3 periodic image, computes true scipy-Qhull Delaunay triangles and circumcenters, follows the simplex-to-circumcenter graph, clips each triangle to [0,L)^2, and sums exact polygon areas by physical stable-state key. The root simplex is initialized by index (flow_from_simplex) so a circumcenter on a Voronoi boundary is never used to choose the first triangle. Stable periodic image pieces are aggregated before descendant fractions. State-uniform and volume-weighted variances are computed separately in fixed radius bands around the uniform-state mode r_mode=sqrt(1/pi) at rho=1.

The first baseline command had a coding failure (np.isfinite(root) used the output directory Path instead of the root area); its complete failure log is retained at data/baseline_M64/failures.json. After repair, the command was:

PYTHONPATH=src python3 src/run_baseline.py --M 64 --samples 12 --starts 100000 --validation-samples 2 --out PC-4657/data/baseline_M64_v2

It produced 777 basin rows and no run failures. Every area sum matched L^2=64 with maximum relative error 4.44e-16; independent uniform starts on the first two disorder samples had L1 frequency-vs-area errors 0.01785 and 0.01759, and maximum per-state absolute errors 0.00150 and 0.00141 at 100,000 starts. Mean conditional Var(log V) across the 12 samples was 0.0725 (state-uniform) / 0.0685 (volume-weighted) for eps=0.04, 0.1088 / 0.1041 for eps=0.08, and 0.1465 / 0.1340 for eps=0.12. These are finite-band replication diagnostics, not a thermodynamic claim.

## 2027-01-01T06:47:38Z · Fixed-density geometric family

**Historical qualification:** the numerical delta=0.001 placement probability
below is not an interval certificate of the claimed neighborhood; the B value
is a six-point patch value, while outside predecessors can increase its basin.
See notes_geom_review.md and the corrected interval certificate.

Code added: src/geometric_family.py. The six-point Delaunay patch uses the central equilateral triangle (-a,0),(a,0),(0,sqrt(3)a) and three outward points at distance h. For a=1,h=0.8, all three neighbor triangles are obtuse/unstable and map to the central stable triangle: A0=sqrt(3)=1.7320508075688772, V_B=4.132050807568877, V_B/V_A=2.385640646055102, Delta log V=0.8694677029679917. For h=1.2, all neighbors are stable and V_A=A0. With 500 random point perturbations of radius eta=1e-3, the B ratio remained [2.38317848,2.38823503] and the root radius remained [1.15400329,1.15545706]; the A ratio remained exactly 1 and no trial failed. The guard rectangle contains all four relevant circumdisks, so the Poisson event with one obstacle in each of six disjoint discs and none elsewhere in the guard has the explicit positive lower bound 2.22996418e-49 for rho=1, delta=1e-3 (guard area 36). For a sufficiently small final-radius band, strict interval separation gives Var(log V | band) >= q_A q_B Delta_epsilon^2 (with p(1-p) only after restricting to E_A union E_B); the numerical Delta log V above is the reference, while the exact conditional probability is not estimated from a finite histogram. The protected-disk enumeration and 100-trial replay were written at 2027-01-01T07:08:11Z (data/motif_v2 and data/motif_replay_v2): h=0.8 has four admissible center-in-root triples, h=1.2 has one.

## 2027-01-01T06:54:09Z · Multi-particle collective LP

**Historical qualification:** the rounded-key variances below are not
established basin-volume variances; the old word converged meant feasibility
within a numerical tolerance, not a proof of jamming. See the independent raw
and clipped terminal audit in results/terminal_lp_audit.md.

Code added: src/lp_calippso.py and src/run_multibody.py. The joint LP maximizes a common radius increment over all mobile-obstacle tangents and (in coupled mode) mobile-mobile tangents on the same periodic torus. no_pair removes only mobile-mobile constraints and uses the identical obstacles, starts, trust region and tolerances. Each terminal record retains active contact rank/nullity, Gram singular values, exact minimum gap, iterations and LP backtracks.

The first M=25,K=500 invocation yielded no output within the 30 s shell window; its progress was retained in the research archive. The same process later completed all three samples (537.1 s total, with n=4 almost entirely singleton and four no-pair LP backtracks), so data/multibody_M25_K500/ is preserved as a resolution-failure record and is not used for a claim. A separate complete diagnostic run was:

PYTHONPATH=src python3 src/run_multibody.py --M 16 --samples 2 --starts 150 --n 1,2,4 --out PC-4657/data/multibody_M16_K150

All 1,800 LP starts converged, but nearly all n=4 states were singletons; the corresponding zero variances are explicitly an unresolved finite-start artifact. To obtain a readable two-particle comparison, the final exploratory run was:

PYTHONPATH=src python3 src/run_multibody.py --M 9 --samples 2 --starts 3000 --n 2 --out PC-4657/data/multibody_M9_K3000

It produced 12,000 row-level runs and 3,338 discovered state rows with no Python exceptions. Coupled LPs had no backtracks; no-pair had 28 and 2 backtracks in the two disorder samples and terminal minimum-gap magnitudes below 3.8e-8. In the coupled runs, an active mobile-mobile contact occurred in 4,229/6,000 starts (70.5%) across both samples, so the comparison contains genuine collective constraints. Within eps=0.08 around r_mode, coupled state-uniform variances were 0.738 and 0.521 versus no-pair 0.188 and 0.280; volume-weighted variances were 1.855 and 2.076 versus 0.849 and 1.604. The coupled distribution is broader in these finite samples, not narrower. Singleton fractions remain high (about 82--88% in the band), so this is an exploratory finite-size/noise diagnostic and cannot establish an asymptotic enhancement or suppression theorem.

## 2027-01-01T07:04:35Z · Independent replay and boundary audit

Code added: src/independent_verify.py; output is results/independent_verify.json. It compared 3x3 and 5x5 periodic image layers for all 12 baseline seeds: state counts matched, maximum per-basin area difference was 1.7764e-15, maximum L1 area difference 4.8364e-15, and area-sum error was at most 2.8422e-14. Strict-centroid assignment versus known-simplex graph flow had zero mismatches over 163 clipped triangles for seed 20270101. It also replayed the motif ratios and six LP safety checks; every LP converged with nonnegative true minimum gap within 3.2e-8, and the n=2 coupled replay had one active pair contact and rank four.

Known limits retained: exact basin volumes are available only for the 2-D single tracer; multi-particle volumes are Monte Carlo frequencies, with high unseen-state/singleton sensitivity; the LP is a controlled joint linearized CALiPPSO-like protocol, not a proof of global optimality; finite radius bands do not represent conditioning on a zero-measure exact radius; Qhull tie events are measure zero and no tie occurred in recorded seeds; no claim is made that the finite coupled broadening persists with system size.

## 2027-01-01T07:09:50Z · Jacobian finite-difference audit

The ordered-triple map in src/angle_density.py was replayed after the protection proof. Four angle choices gave maximum relative determinant error 3.12e-10 against 2 A_unit R^3; output is results/angle_density.json.

## 2027-01-01T07:19:18Z · Clean baseline replay

After adding the optional 5x5 image-layer switch, the complete M=64 baseline was rerun with the same command and seeds into data/baseline_M64_v3. Its sample area errors, start-frequency errors and all 777 basin rows agree with baseline_M64_v2 (sample area-sum difference exactly zero in the JSON summaries), confirming that the layer-generalization edit did not change the 3x3 result.

## 2027-01-01T07:21:35Z · Simplex geometry decomposition

The baseline record was extended with full-triangle shape q=A/(3 sqrt(3) R_s^2/4), simplex circumradius, count and directed bottleneck summaries. The M=64, 12-seed run was rerun as data/baseline_M64_v4; pooled corr(log V,n_simplex) in radius bands 0.04, 0.08 and 0.12 was 0.603, 0.536 and 0.519, while pooled corr(log V,mean q) was 0.211, 0.117 and 0.069. Per-disorder correlations remain in bands.csv; these are descriptive decomposition diagnostics, not causal or asymptotic claims.

## 2027-01-01T07:23:21Z · Final harness after geometry extension

check_harness.sh was rerun after the shape fields and protected-disk code were frozen. The full check_output.txt ended with reproducibility_harness=pass, maximum layer area difference 1.7764e-15, Jacobian relative error 3.1163e-10, motif ratio 2.385640646055102 and smoke-baseline area error 2.2204e-16.

## 2027-01-01T07:28:49Z · Final local commit

The final local Git history is clean at the completion commit recorded in the response. Manifest JSON parsing and all listed-file hashes pass; no public issue, repository, push, comment, contact or signature was made.

## 2027-01-01T08:24:05Z · Geometric certificate and strict collective replay

**WITHDRAWN CERTIFICATE AND MISLABELED LP AUDIT:** the following historical
paragraphs equate a fixed-window probability to Palm probabilities, use an
invalid perturbation bound, and call clipped/same-implementation LP checks
independent or strict. The stated 3.75901809e-146 variance is withdrawn.
Correct outward-rounded bounds and independent matrix assembly are recorded in
notes_geom_review.md and results/terminal_lp_audit.md; old artifacts are retained.

The original shared session was audited after the clean e2fd880 export. src/geometric_family.py now scales the centroid as (0,a/sqrt(3)); the a=0.5,1,2 audit preserves the ratio 2.385640646055102 and scales the root radius linearly. The explicit delta=1e-5 certificate in data/motif_geom_cert500/motif.json gives root-radius interval [1.1546392323,1.1547618480], band epsilon 6.13105785e-5, B/A >= 2.3855731416, Delta >= 0.8694394064, event lower bound p0=q_A_lower=q_B_lower=2.22996418e-73, and full-band q_A q_B variance lower bound 3.75901809e-146. The 500+500 eta=0.001 perturbations are empirical stress tests; the interval certificate is the quantitative open-neighborhood result. The JSON now explicitly labels the full-band bound q_A*q_B*Delta_epsilon^2.

The original M=9, two-disorder, 12,000-start collective replay was rerun into data/multibody_M9_K3000_strict_v2 with strict terminal increment tolerance 5e-8, gap tolerance 5e-8 and full-precision terminal_records.npz. Every row was feasible within the declared gap tolerance; all 12,000 strict terminal rechecks succeeded, with maximum independent terminal increment 6.8723e-14. There were 28 no-pair retries in sample 0 and 2 in sample 1; 8,357 raw gaps were slightly negative but explicitly clipped within the 5e-8 tolerance. All 6,000 paired coupled/no-pair starts passed strict terminal rechecks. The independent replay is in terminal_lp_audit.json; strict/all and paired/deduplicated sensitivity is in terminal_sensitivity.json and results/terminal_lp_audit.md.

## 2027-01-01T08:24:05Z · Portability audit

check_harness.sh now selects PYTHON, then PYTHON3, then python3/python from PATH, reports only the interpreter basename, and does not require issue.md or a machine-specific absolute path. Public README, solution and log commands use relative paths and the optional PYTHON variable. The system default python3 in this environment lacks NumPy; the Swift environment is passed explicitly through PYTHON for the final harness replay. Temporary Python caches remain ignored by .gitignore; old failures and raw outputs remain under data/.

## 2027-01-01T08:31:39Z · Final validation

**Historical validation only:** subsequent review found the geometry and LP
errors marked above; its result must not be treated as the current audit.

Portable check_harness.sh completed with PYTHON set to the available scientific interpreter and reported reproducibility_harness=pass. bash -n, py_compile for all src scripts, document/source whitespace checks, the explicit geometry certificate assertions and the strict_v2 LP assertions passed. The manifest at that checkpoint was regenerated after these outputs and excluded temporary __pycache__ and pyc files; selected raw and failed runs remain under data/.

## 2027-01-01T08:42:51Z and 08:50:41Z · Independent terminal audit and retries

src/independent_lp_recheck.py independently assembled both raw and clipped
nine-image LPs for the 12,000 stored full-precision endpoints; its summary
records the 08:40:55.410 to 08:42:51.735 UTC run, inputs, solver, parameters
and every group. Unmodified LPs were infeasible for 3 and 8 no-pair endpoints;
8,357 endpoints had negative gaps; all 12,000 clipped LPs passed the bounded
increment test. This is not a physical-jamming certificate. The 28+2 retries
were separately replayed; at 08:50:41.123 UTC all 30 endpoints matched the
stored positions and radii bit-for-bit. The full outputs, histories and
per-sample sensitivity tables are under data/independent_lp_recheck_v1/.

The original command selected one numerical thread and used the recorded NPZ
and runs.csv as inputs; the exact portable command is in that directory's
README.md. A previous strict replay and its anomalous progress output remain
under data/multibody_M9_K3000_strict/. The default system Python lacked NumPy;
the available scientific environment was explicitly selected for replays.

## 2027-01-01T08:58:46Z · Closed-form shape moments and annulus theorem

Using the Palm acute-shape density X/I1, direct integration gave I1=3pi/8,
I2=3pi^2/64+3/4 and I3=53pi/128. src/shape_isolation.py recorded an outward
interval for C=(16/27)[53/48-(pi/8+2/pi)^2], and the empty sqrt(2)R annulus
proved the first all-density bound C exp(-rho*pi*R^2). At 08:58:57.419 UTC,
src/verify_shape_isolation.py independently integrated the original angle
domain and used seed 46570101, 300,000 square proposals and 110,391 accepted
shapes; outputs are retained in data/shape_isolation/ and results/. An
exploratory I4/I5 symbolic integration was interrupted before output; no
result from it is used. This annulus theorem remains valid but is weaker than
the later exact-lune result.

## 2027-01-01T09:12:13Z · Exact lune law and improved variance bound

For a stable root, each adjacent predecessor exists exactly when the
corresponding edge's diameter-disk lune is occupied. Three lune counts are
independent conditional on the root geometry, and all three empty is exactly
the singleton-basin event. The shape-tilted common-submeasure argument gives
Var(log V | R)>=C exp(-rho R^2 G_max), G_max=pi/8+3sqrt(3)/4. The analytic
and outward-rounded outputs are in results/lune_singleton.json and
data/lune_singleton/theory_stdout.txt; the latter records its full output.

The original Folena paper already reports one-simplex frequencies. The opened
2013 Aldous notes at 09:13:23 UTC and Draganov et al. paper at 09:14:22 UTC
state the prior Gabriel/critical-edge empty-diameter-disk condition. The
originals and extracted texts were held in the research archive, and source
hashes and the sandboxed DNS failure are documented under data/lune_singleton/.
The issue #12744 record also has a distinct escape-lune
argument. The contribution is scoped accordingly, without an exhaustive
priority claim.

At 09:13:38.084 UTC the recorded fixed-count periodic baseline gave 425
singletons among 777 states, with equal-disorder mean 0.54462; the infinite
Poisson Palm integral gives 0.52616075435. At 09:18:12.723 UTC, seed 46570202,
1,500 conditional Poisson neighborhoods per shape and independent Delaunay
enumeration gave zero criterion mismatches, 298+131 nonadjacent direct
predecessors, and five independent area cross-section checks. See
data/lune_singleton/README.md for portable commands and full output.

## 2027-01-01T09:19:34Z · Local harness observation

The portable harness started at 09:18:39 UTC and was observed complete with
reproducibility_harness=pass by 09:19:34 UTC. It checked the revised closed-form
and interval constants, independent angular and Delaunay calculations, the
six-point guard, periodic baseline and finite LP smoke run. The transcript is
check_output.txt. A later final rerun is necessary after the manifest helper
and audit notes are added; its transcript replaces the current harness output,
whose earlier version is preserved by Git.

## 2027-01-01T09:24:35Z · Verified main-result checkpoint

The completed expanded harness began at 09:23:03 UTC and was observed passing
by 09:24:35 UTC; its recorded README and solution hashes match the files. An
independent 09:24:13 UTC check against the pinned official solution.yml found
all 18 headings in order, the required model and contributor attribution, and
four unchecked confirmations. The earlier run recorded the previous solution
hash before a wording correction; its full transcript is preserved in
data/revision_history/check_output_before_conditioned_count_note.txt.
The original main results and 12,000-terminal audit are now ready for the
requested local checkpoint, before the uniform-start corollary.

## 2027-01-01T09:27:55Z · State and uniform-start singleton probabilities

The main exact-lune result was first saved as local commit e46b769. The
corollary uses the known stable-root intensity rho, the exact singleton
probability and Gamma(2,1) radial integration; it requires no claim that every
infinite path terminates. Direct acute-angle quadrature gave state-counted
singleton probability 0.5261607543505886 and whole-space uniform-start
probability 0.23979358863943923. The original 777 basin records give
equal-disorder means 0.5446230076654254 and 0.24574748258346205, respectively;
the latter sums clipped singleton basin areas and divides by L^2=64.

The fixed-radius V-size-biased versus state-Palm total variation is bounded
below by exp(-rho R^2 G_max) K, where K=(53/48-mu^2)/(2mu^2)>0.02108 and
mu=pi/8+2/pi. The bound function exceeds 0.01230 at rho*pi*R^2=1. At
09:28:00.957 UTC an independent 256-by-256 Gauss-Legendre angular integration
and separate Gamma integrals agreed with both singleton probabilities;
the nonsmooth positive-part integral was within 4e-7 of the analytic-inner
quadrature. Commands, outputs, limitations and all sample values are in
data/sampling_laws/ and results/sampling_laws*.json.

## 2027-01-01T09:31:00Z · Sampling-law validation

The expanded harness began at 09:29:58 UTC and was observed complete with
reproducibility_harness=pass by 09:31:00 UTC; its recorded README and solution
hashes match the working files. At 09:30:44.709 UTC a separate Decimal replay
of all 777 original rows independently confirmed the 425 singleton count and
both per-sample mean fractions; its code and full output are retained under
data/sampling_laws/. No almost-sure global termination assertion is needed or
made. The pre-corollary harness transcript remains in data/revision_history/.

## 2027-01-01T09:33:53Z · Independent clean archive replay

Exported local checkpoint a406da3fe860995615c135106e9870cce524fc6a to a fresh
directory under verification/ with issue.md deliberately omitted. Before
replay, the 260-entry manifest verified with that single allowed omission.
Invoking check_harness.sh from outside the export began at 09:32:41 UTC and
passed. At 09:33:53.798 UTC, an independent comparator found six deterministic
files byte-identical and six JSON results identical except for their actual
generation timestamps. Full commands, check_output.txt, manifest verification,
comparison code and output are in data/clean_replay_a406da3/.

This clean export verifies the complete code and numerical result checkpoint;
the subsequent local commit adds only this replay evidence, trajectory/log
entries and a refreshed inventory. No push, publication, message or signature
was made.

## 2027-01-01T13:32:22Z · Main-session replay and fixed-d audit

Read the main-session clean export report for 630fff68: all 17 commands
passed, 15 listed outputs were byte-identical, nine were equivalent apart
from recorded timing fields, and all 22 terminal arrays reconciled. Its
unaltered report was retained in the research archive as
data/dimensions/parent_replay_report_630fff6.json.
No additional LP work was requested or performed in this audit.

Read Folena et al. Fig. 4 and Appendices C/H and the already opened issue
records #12744 and #13999. The specified Edelsbrunner–Nikitenko–Reitzner
arXiv:1607.05915 original was opened at 13:34:31 UTC; Theorem 1 and Eqs.
(33), (34), (53), (62)–(67), (81) were checked. Its SHA-256 and prior-work
boundaries are documented in data/dimensions/README.md and notes_literature.md.
The original PDF and extracted text were held in the research archive. A first
sandboxed fetch could not resolve arxiv.org; the approved read-only retry
succeeded.

## 2027-01-01T13:39:37Z · Independent dimensions and geometry checks

Copied the main session's dimension script and original output unmodified in
the research archive. The script is included under data/dimensions/.
Its 524,288-sample-per-dimension, seeds 4657002–4657005 replay finished at
13:36:51 UTC and was byte-identical. The separately implemented 72-digit
interval theory was generated at 13:37:33 UTC; d=2,3,4 critical-simplex
intensities match the opened paper. A different-seed 32-by-4096-block direct
spherical, barycentric, determinant and geometric check finished at 13:39:37
UTC. Its largest mixed-moment or shape deviation was 2.124 jackknife
standard errors; all sampled step and segment margins were positive.

The first new sampler attempt failed at 13:39:18 UTC: NumPy batched solve
required a trailing RHS dimension. The bug was corrected before replay. The
redacted and unredacted tracebacks were retained in the research archive.
See data/dimensions/README.md for the available commands, inputs and outputs.

## 2027-01-01T13:45:36Z · Allocation and marked-law certificate

Independently checked the clearance inequality, the empty-cube path bound,
the locally finite near-center-pair marks with finite dependence and lattice
coloring, and the finite-branching reverse-chain argument. The resulting
all-chain termination and finite-basin proof is in
submission/general_dimensions.md. The 32-by-32 outward-rounded midpoint and
interval second-derivative calculation was generated at 13:45:36 UTC and
encloses the planar singleton-event probability gap in
[0.2860959257669165,0.2866819348234533], proving marked-law TV>0.28609.
The 0.286367165711 value is numerical quadrature, not a computed TV equality.
An earlier, wider interval-rectangle certificate and its output are retained.

## 2027-01-01T13:57:56Z · Fixed-dimensional local harness

The final harness started at 13:57:20 UTC with SKIP_LP=1 and was observed
passing by 13:57:56 UTC. It reran the fixed-dimensional interval formulas,
the independent spherical and geometric checks, the midpoint TV certificate
and independent checks of 36 derivative points, together with the earlier
non-LP planar tests. It explicitly reused the previously recorded LP results
and did not run an LP. The historical transcript in
data/revision_history/check_output_before_logarea.txt records hashes for the
README, solution and fixed-dimensional proof at that checkpoint.

The official issue-field check at 13:56:12 UTC confirmed all 18 fields in the
required order, the exact contributor line, both model names, and four
unchecked confirmations. A prior local harness transcript before the final
summary wording is retained in data/revision_history/.

## 2027-01-01T14:01:55Z · Clean fixed-dimensional replay

Exported local checkpoint 9f67c8c73136e67e502d15ec7da1cf7914a99490 to a fresh
directory under verification/ with issue.md omitted. Its 305-entry manifest
passed with only that allowed omission. The external-to-export invocation of
the harness started at 14:01:06 UTC with SKIP_LP=1 and passed; it ran no LP.
At 14:01:55.066 UTC, the independent comparator found eight deterministic
artifacts byte-identical, including retained inputs, and six generated JSON
results identical after excluding only their generation times. Commands and
complete outputs are in data/clean_replay_9f67c8c/.

The following final local commit adds the clean replay evidence, trajectory
and log entries and refreshed inventory only. No push, publication, contact
or signature was made.

## 2027-01-01T15:28:59Z · Log-area extension and retained audit

The starting local revision was 004feeb07df902efc64c7dc03c7ce1b1a5f3fb2f;
the coordinator's five independent checks of that revision passed. The
original report and replay were retained in the research archive. The prior
confirmed parent angular audit is included under data/log_area/. The earlier
parent log_area_split.json unconditional
singleton-variance field is invalid because it used a fixed-Z=1 probability;
only the corrected parent_log_area_verified.json is used here. Its numerical
singleton probability is 0.5261607543505886 and its numerical variance lower
bound is 0.33933899511925575.

The opened Gusakova–Thäle arXiv:1909.05589 paper concerns general typical
and volume-weighted simplex log volumes; its local PDF and extracted text
are deliberately excluded from Git and the manifest. No new source was
downloaded during this final cleanup. Symbolic beta derivatives and separate
adaptive angle integration were checked with src/verify_log_area.py; the
independent output was generated at 15:28:54 UTC. Its quadrature agrees with
the corrected parent output to better than 1e-10.

At 15:28:59 UTC, src/certify_log_area.py used a 128-by-128 outward-rounded
rectangle lower sum and the retained certified singleton-event gap. The lower
sum exceeds 0.0090740401484853, giving a combined lower expression exceeding
0.2951699659 and hence scalar and marked TV >0.295. Its interval encloses the
lower-sum expression, not the true TV. Independent quadrature estimates the
lower/upper integral bounds at 0.2975693980072983 and 0.4323862810079567;
these are not strict decimal certificates. The exact C_log and the rigorously
enclosed bound function at Z=1 are recorded in results/log_area_certificate.json.
The conditional theorem applies for almost every R; unconditional log second
moments are finite by the argument in submission/solution.md.

## 2027-01-01T15:38:17Z · Targeted validation and closeout

In the Python 3.10.15 environment (NumPy 2.0.1, SciPy 1.14.1, SymPy 1.13.2,
mpmath 1.3.0), the following deterministic invocation passed, with thread
counts set to one and the full transcript in check_output.txt:

    CHECK_MODE=logarea PYTHON=python3 bash check_harness.sh

The actual configured interpreter was used in place of python3. The saved
previous harness transcript is data/revision_history/check_output_before_logarea.txt.
The new mode ran no simulations and no LP. The 18 official issue headings,
the exact contributor line and the four unchecked confirmations passed the
local schema check, with its output recorded in the research archive. The
original PDF was held in that archive. Selected failed or superseded results,
LP records and earlier certificates are included under data/. No multi-particle
basin-volume or asymptotic suppression conclusion is established.

## 2027-01-01T15:42:37Z · Clean staged-tree replay

The first manifest check was inadvertently concurrent with the replay that
rewrote check_output.txt; it failed on that file alone. Its unmodified output
is retained in data/log_area/clean_attempt1_manifest_stdout.json. A fresh
export of staged tree b346154c616bed113a43c16c65012c9d2a6b691c then passed
all 329 manifest entries before the replay was started. Its deterministic
harness passed, and all three generated certificate/audit JSON files were
identical to the project outputs after ignoring only generation timestamps.
The full replay transcript and comparison are in data/log_area/clean_replay_output.txt
and data/log_area/clean_replay_compare.json. No LP, simulation, external
communication or publication was involved.

## 2027-01-01T17:03:32+00:00 · Final mathematical audit

The follow-up proof review checked the shell and termination arguments, variance and TV certificates, and the planar first-contact implication. Expanded the latter to specify the empty circle and uniqueness of the adjacent triangle. Counts of adjacent predecessors do not enumerate the entire basin.
2027-01-01T17:16:40Z  replayed current HEAD 9f488b8 with python3 and CHECK_MODE=logarea; deterministic log-area and scalar-TV checks passed.  Certified TV lower bound 0.2951699659154018, fixed-Z=1 variance lower bound 0.05376954803247463, and planar shape log variance 0.07032240013172104.
2027-01-01T17:19:00Z  finite-n extension: derived and added submission/finite_n_extension.md.  The note proves exact Cartesian-product basins and n-fold log-volume variance for a deliberately decoupled no-pair map, and an induction criterion for pair-coupled/no-pair trajectory identity on a separated sector.  It explicitly records why the current common-radius joint LP does not automatically satisfy the product hypotheses.
2027-01-01T17:24:00Z  reran the deterministic certificate scripts into results/head_replay/ and stored SHA-256 hashes in results/head_replay_summary.json.  The archived outputs reproduce the proof metrics at that checkpoint without relying on an external environment path.
2027-01-01T17:27:16Z  independently replayed the package archive at revision 21a5084 with research/submission-refresh/replay4657.py in the local research archive.  The clean extracted tree passed dimensions, independent dimensions, marked-TV Taylor, derivative audit and the parent dimension sample.  The report was recorded in that archive at research/submission-refresh/round8/replay-4657-20270101T172659Z/report.json.

## 2027-01-01 17:50 UTC · Review of the finite-n hypotheses

The midpoint rule on a truncated optimal segment gives a counterexample to the earlier deterministic-selector argument. Added the explicit restriction property and a fixed lexicographic sufficient rule. The separation inequality guarantees feasibility even at equality, where a pair constraint can bind. The volume statement additionally requires coordinatewise termination on the product basin, and the logarithmic identity assumes positive state volumes. These are hypotheses for the exact analytic model. The documented HiGHS runs remain diagnostics. Inventory commands were `python3 -B src/create_manifest.py` and `python3 -B src/create_manifest.py --verify`. The separate coordinator replay is indexed in the project research log.

## 2027-01-02 · Submission literature refresh

The 04:14 UTC official snapshot showed accepted PC-4657 results #18681 and #19342. Opened both issue records and their pinned manuscripts. Qian's #18681 gives an interacting ascent with factorized basins and a conditional count–geometry variance identity. Kuang's #19342 independently states the same planar singleton criterion, lune area and conditional probability, then derives a two-term small-basin expansion. Updated the issue draft, README and proofs to cite these results and identify their overlap. The explicit bulk variance and TV bounds and the all-fixed-dimension allocation argument are the focus of the present submission.

## 2027-01-02 04:37–04:38 UTC · Independent release check

The [independent replay](verification/release-20270102/README.md) reproduced six numerical files after accounting for timestamps and the input path. The interval certificate gives the planar shape log variance in [0.07032240013171419, 0.07032240013171422]. The 17:16 UTC log entry above records a numerical approximation. The [selected tool events](trace/README.md) include development and correction records from January 1.
