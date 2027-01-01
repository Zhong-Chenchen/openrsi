# Exact derivation and scope

## Decimal arithmetic

The printed Table XI frequencies and uncertainties are read as decimal strings and converted to rational numbers. For example,

    A6-A7 = 2466061413187.035 - 2466061413187.018 = 17/1000 kHz.

No binary float is used in frequency subtraction, covariance construction, matrix inversion or quadratic forms. Decimal is used only for square-root display; chi-square survival probabilities are evaluated after the exact rational statistic is formed.

## Repeated-transition and 2026 difference matrix

The five old contrast rows are

    A12-A23, A9-A22, A6-A7, A26-A27, A26-A29.

The sixth row is A10-N8S, where N8S=770649350001.65(1.94) kHz from arXiv:2604.26401. The covariance is formed as D Sigma D^T. In particular, the first and sixth rows share

    Cov(A12-A23, A10-N8S) = Cov(A12,A10) = 0.4532*6.4*8.6 = 24.944128 kHz^2.

The old statistic is Q=17.632668014685625/5. With the new row, Q=17.770843006474805/6. The marginal new-row statistic is 1.378249334822371/1; conditioning on the old five rows gives increment 0.138174991789180/1. The old and new values are therefore not added as independent chi-squares. A scan of unreported A23-A12 and A23-A10 correlations over the printed-cutoff range ±1e-4 changes Qfull only to 17.7706131752–17.7710728642; a separate A23-N8S scan is retained in the exact result JSON.

Scaling all old CODATA uncertainties by 1.7 while leaving the new measurement unscaled is reported as a sensitivity calculation only. It does not reproduce a nonlinear adjustment.

## Full Table-XI rational design

Using Table XVII signs, each A row is a rational linear combination of 25 H/D latent level energies. A8 is the 4P centroid; A24 and A25 are its two components after subtracting A6/4; A26/A27/A29 use the 2P1/2-2S1/2 component; all signs are retained from the observational equations. The exact 29x25 matrix has rank 23 and left nullity 6. A convenient null basis is

    A7-A6
    A22-A9
    A23-A12
    A25 + A24/2 - 3 A8/2 + 3 A6/8
    A27-A26
    A29-A26.

Multiplying the fourth relation by -2/3 gives the requested identity

    A8 - A6/4 - (A24+2 A25)/3 = 0.

The measured residual is -8.292083333333333 kHz with Q=0.856331 and p=0.354767. The full six-dimensional left-null closure, using all printed Table-XIII A covariance, is Q=18.488701132875430/6, p=0.00512020. Multiplying every Table-XI uncertainty by 1.7 gives Q=6.397474440441325/6, p=0.38016735.

To obtain a conservative correction lower bound, allow arbitrary row offsets only on A12-A15,A22,A23, fit the remaining 23 rows to the rational level design by exact GLS after selecting independent columns with RREF, and retain the marginal covariance of those 23 rows. The minimum is Q=10.074745326233792/4, p=0.03918725. This is a mathematical lower bound under free row offsets, not a physical attribution.

## Limits

The source publishes rounded Table-XIII correlations and not the unrounded 79-constant CODATA covariance or adjusted constants. Unprinted correlations are set to zero for the baseline audit and scanned only in the stated sensitivity tests. No full CODATA least-squares refit or systematics attribution is claimed.
