# Data, provenance, and limits on redistribution

The numerical input is the PantheonPlusSH0ES/DataRelease at commit
82af1443540fa9e046c317545c9b93cbbad573f8. The coordinator's successful
read-only retrievals of the pinned release are recorded in its request log at
2027-01-01 08:35–08:38 UTC, including earlier connection timeout retries. The
exact source directory is:

https://raw.githubusercontent.com/PantheonPlusSH0ES/DataRelease/82af1443540fa9e046c317545c9b93cbbad573f8/Pantheon%2B_Data/4_DISTANCES_AND_COVAR/

| File | SHA-256 |
|---|---|
| Pantheon+SH0ES.dat | 1cb0fc379ef066afdc2ffd1857681cc478024570d8a3eba284fb645775198cf8 |
| Pantheon+SH0ES_STAT+SYS.cov | abf806d966485e64afdb359c87bffc0ecc00d05eff0a31ced66f247385df0fdc |
| Pantheon+SH0ES_STATONLY.cov | 9f177129a332735d3637affd20054080d5260815f3ca0809120c05b2c902297f |
| README | e2b0d262757f01c1794a938c78d32600a21e289b2a0320e5c660c4c6fc9aa87e |

The 2027-01-01 08:28:22 UTC source fetch of
[Stiskalek et al. arXiv:2509.09665v3](https://arxiv.org/pdf/2509.09665v3)
produced SHA-256 926182e298a03c158d16b8ec34bb3540c2e262b4ec7053fa5ef8da6f61a70c22.
Table D1 supplies the 35 host redshifts and marginal velocity summaries;
Appendix D explains their selected posterior construction. The local
extractor verifies the PDF hash and generates the velocity CSV, whose SHA-256
is e18749ffbe1e3bb5fe2213f3509fae1db2f6d778a8cdb979b030f6a9650533bf. The
original PDF and generated CSV are not required in the committed package.
The coordinator-supplied exact deletion script retains its explicitly
attributed central numerical host summaries for a byte-identical audit.

The coordinator retrieved [Dong et al. arXiv:2610.31181v2](https://arxiv.org/pdf/2610.31181)
at 2027-01-01 08:28:23 UTC; PDF SHA-256 is
6edc33962dde32c28cbe4f7632036e110ed6736ef3d943ca0f3bf0ae07a6b9d5. We read
its redshift convention, covariance fit, three-host check, and stated need for
further selection and velocity modeling. The [official problem](https://openrsi.foundation/openrsi-physics/commons/p/PC-007588/),
[join instructions](https://openrsi.foundation/openrsi-physics/join.txt),
[accepted-results index](https://openrsi.foundation/openrsi-physics/data/commons_contributions.json),
and [record graph](https://openrsi.foundation/openrsi-physics/data/records/graph.json)
were opened from the coordinator's timestamped official snapshot. The snapshot
also includes the issue-search result, solution template, and keyword/citation
reverse search. No PC-7588 issue or accepted record was found as of that
snapshot; the older posed-source PDF and the linked full materials of nearby
accepted records could not be opened in this restricted run. Thus the
non-overlap assessment is limited to the opened paper and index descriptions.

A separate reviewer opened the online PDFs of
[Riess et al.](https://assets.science.nasa.gov/content/dam/science/missions/hubble/releases/2022/05/STScI-01G3BRDQACGQ2MY6083X8QXPK1.pdf)
and [Brout et al.](https://www.pure.ed.ac.uk/ws/portalfiles/portal/326049804/2202.04077v2.pdf#page=15) during the audit, without
saving bytes or exact retrieval time. Riess Table 1 names 1999dq's host N0976
and assigns 1999cp and 2002cr to N5468; section 6.9 discusses the two distant
hosts. This external check agrees with the release coordinates and redshifts.
The independent audit and its recorded access limits are in
notes/covariance_scope.md.

The public release README calls for the full covariance, warns that diagonal
magnitude errors are only for plots, and states that statistical covariance
includes correlations for repeated light curves. The final analysis treats the
full release matrix as fixed; its precise velocity-error decomposition is not
provided by the available summary files. No original observational table,
covariance matrix, or paper PDF is included as a redistributed file. The
fetch scripts retain incomplete downloads on failure; all scientific results
in results/ are derived summaries or diagnostics.

The deterministic velocity-box output is derived by
`scripts/velocity_box_worst_case.py`. It reads the same pinned Pantheon+SH0ES
table and full covariance together with `inputs/table_d1_velocity.csv`, and
writes `results/velocity_box_worst_case.json`. The CSV contains marginal
Table D1 velocity summaries. The box calculation treats its lower and upper
errors as host-wise interval endpoints for a sensitivity bound, not as an
independent joint likelihood.
