# Data description and provenance

The exact audits use only the public CODATA Table XI frequencies and uncertainties, Table XIII correlations, and Table XVII observational-equation signs. Decimal strings are converted to Fraction; no binary frequency arithmetic is used. The complete rational design matrix is in verification/rational_design_matrix.csv and literature/tablexi_matrix.json. Exact difference rows and covariance are in verification/exact_difference_matrix.tsv and verification/exact_difference_result.json.

Opened source URLs:

- CODATA 2022 report: https://physics.nist.gov/cuu/pdf/RevModPhys.97.025002.pdf (Tables XI-XIII, XVII and Sec. XV.A).
- Yzombard et al., 1S-3S cw spectroscopy: https://arxiv.org/abs/2302.07537.
- Brandt et al., 2S-8D: https://arxiv.org/abs/2111.08554.
- Maisenbacher et al., 2S-6P: https://arxiv.org/abs/2602.14980.
- Bullis et al., 2S-8S/9S/10S: https://arxiv.org/abs/2604.26401.
- Pohl et al., H/D spectroscopy and partial adjustments: https://arxiv.org/abs/1607.03165.

Original PDFs remain ignored local intermediates. scripts/fetch_sources.py supplies public download and SHA-256 validation; no PDF is committed.
