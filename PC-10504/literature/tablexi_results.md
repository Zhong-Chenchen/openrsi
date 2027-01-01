# Table XI rational-design audit (CODATA 2022)

Run: 2027-01-01T15:28:16Z UTC, Python 3 standard library, PC-10504/literature/tablexi_matrix.py, exact fractions.Fraction row algebra and covariance arithmetic (conversion to Decimal only for printed decimals). Source opened locally: CODATA 2022 RMP PDF in research/submission-refresh/round11/sources/codata2022.pdf (SHA-256 b60ec7272ba990a2975277b9d9109d4e6f372874d1872bae5e43e39b6716372f; extracted text SHA-256 3170dde93fd8e884858d104afaad8aae9f8ec986ab2f2e6345bc658c21d4c927). The source's Table XI was read at extracted-text lines 1274–1313, Table XIII at 1388–1410, and Table XVII at 1698–1722.

The design matrix has one column per latent H/D level energy. Each transition is represented as E(final)-E(initial), so the sign agrees with the positive optical frequencies. Fractional rows follow Table XVII exactly: A1–A4, A20–A21 have the -1/4 reference transition; A5 is D minus H isotope shift; A8 is the 1/3,2/3 4P centroid; A24/A25 are the individual 4P components minus A6/4; A26/A27/A29 are 2P1/2 -> 2S1/2; A28 is 2S1/2 -> 2P3/2. The complete 29 x 25 matrix is in tablexi_matrix.json.

## Exact rank and nullspace

- Matrix shape: 29 rows x 25 state columns.
- Exact rank: 23.
- Complete left nullity: 6.
- A convenient exact Fraction basis (all omitted coefficients are zero) is:

| basis label | exact closure relation |
|---|---|
| A7 | A7 - A6 = 0 |
| A22 | A22 - A9 = 0 |
| A23 | A23 - A12 = 0 |
| A25 | A25 + A24/2 - 3 A8/2 + 3 A6/8 = 0 |
| A27 | A27 - A26 = 0 |
| A29 | A29 - A26 = 0 |

The requested centroid relation is the fourth basis vector multiplied by -2/3:

A8 - A6/4 - (A24 + 2 A25)/3 = 0.

The exact matrix product is identically zero in all 25 columns. This is a structural closure statement and uses no QED level theory.

## Covariance and closure statistics

Table XIII correlations among A data were entered as exact decimal Fractions. All unspecified A-pair correlations are zero, as the table only reports r > 0.0001. The 29x29 covariance passes an exact LDL^T positive-definiteness check; the smallest exact diagonal pivot is 0.00006053537919 kHz². tablexi_results.json contains the full basis vectors, residuals and covariance metadata.

Using the full covariance in the six-dimensional left-nullspace, the joint closure statistic is Q = 18.48870113287543045894, df = 6, p = 0.00512020. The individual basis residuals (the six basis coordinates are correlated; these z values are descriptive, while the joint Q is the invariant test) are:

| relation | residual (kHz) | marginal sigma (kHz) | z |
|---|---:|---:|---:|
| A7−A6 | −0.017 | 0.00809209 | −2.1008 |
| A22−A9 | 5.71 | 2.69785 | 2.1165 |
| A23−A12 | −13.3 | 6.70522 | −1.9835 |
| A25+A24/2−3A8/2+3A6/8 | 12.438125 | 13.44108 | 0.9254 |
| A27−A26 | −17 | 21.93171 | −0.7751 |
| A29−A26 | −32.2 | 20.25438 | −1.5898 |

If all Table XI standard uncertainties are expanded by 1.7 while preserving correlations, Q = 6.3974744404413254, df = 6, p = 0.38016735; this is the expected Q/1.7² scaling.

To quantify the lower bound after allowing only the six CODATA high-residual rows A12–A15, A22 and A23 to move freely, the script adds six row-offset nuisance columns and performs exact GLS after dropping dependent columns. The remaining minimum is Q_min = 10.0747453262337924, df = 4, p = 0.03918725. Thus changing those six rows alone cannot make all 29 no-theory closures statistically ordinary under the published covariance; the A6/A7 and 2P closures remain.

## Limitations and failed alternatives

- This is a kinematic/no-theory closure audit of Table XI. It does not reproduce the 79-constant CODATA LSA or the 25 additive correction rows B1–B25; no QED, finite-size, recoil or hyperfine parameters are fitted here.
- The matrix's state-energy gauge columns are intentionally left in place; exact rank is 23 and gauge redundancy is handled by the left-nullspace, not by choosing an arbitrary zero of energy.
- A first attempt to invert the GLS normal matrix with all 25 state columns plus six free offsets failed because the columns are linearly dependent (gauge/free-row overlap). The script records the corrected procedure: exact RREF selects independent columns before inversion. This does not alter the minimum Q.
- No claim is made that a six-row data correction is physically attributable to a single mechanism; the calculation only supplies a mathematical lower bound under the stated free-offset model.

Re-run: python3 -B PC-10504/literature/tablexi_matrix.py from the repository root. Outputs: tablexi_matrix.json (matrix, values, uncertainties, correlations) and tablexi_results.json (rank, basis, Q/df/p, positivity and residuals).
