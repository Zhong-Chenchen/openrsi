# Status of retained research artifacts

The current theorem and the current interpretation of every result are in
submission/solution.md and results/terminal_lp_audit.md. Historical files
are deliberately retained for audit; they do not necessarily contain current
conclusions.

- motif_geom_fix, motif_geom_cert and motif_geom_cert500 contain superseded
  six-point numerical certificates. Their fixed-window probability was
  incorrectly used as a Palm probability and the area perturbation bound was
  too small. The corrected all-20-triple interval certificate is
  results/interval_geometry.json; corrected 500+500 empirical perturbations are
  in motif_geom_corrected. The 0.001 perturbations are not the 1e-5 proof.
- multibody_M9_K3000_strict and strict_v2 are preserved replay versions. Their
  historical column converged and historical strict pass describe a bounded
  numerical LP with tolerance and gap clipping, not physical jamming.
  data/independent_lp_recheck_v1 independently assembles raw and clipped LPs.
- Historical unseen_upper_3_over_K fields bound the probability of one fixed
  category with zero observations, not total unobserved probability mass.
- revision_history preserves pre-correction documentation and should be read
  only as a record of withdrawn interpretations.
- The theorem's analytic and independent numerical full outputs are in
  shape_isolation; seeds and parameters are in the output JSON and source code.
- The exact three-lune formula, independent Poisson/Delaunay enumeration and
  prior Gabriel-edge sources are in lune_singleton; results/lune_*.json gives
  the current prediction, finite-baseline comparison and reproducible checks.
- finite_n_extension.md records the exact decoupled finite-n product theorem
  and the pair-coupled same-trajectory criterion. These statements are
  analytic baselines and do not reinterpret bounded joint-LP frequencies as
  basin-volume estimates.
- sampling_laws and results/sampling_laws*.json compare state counting with
  uniform starts, including the fixed-radius total-variation lower bound.
- dimensions retains the parent clean replay report and dimension calculation,
  its byte-identical replay, a separately seeded check, the opened original
  literature, and the interval-certified unconditional marked-TV gap.
- log_area retains the confirmed parent audit and independent replay. An earlier
  parent output named log_area_split.json mistakenly used the Z=1 singleton
  probability for an unconditional variance calculation; its corresponding
  number is invalid. The corrected value uses 0.52616075435... and yields
  0.33933899512... by numerical quadrature. The corrected file is
  parent_log_area_verified.json; no copy of the erroneous file was used.
