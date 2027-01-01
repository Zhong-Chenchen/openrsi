# PC-10504 corrected partial solution

[Sharp simultaneous print-precision bounds](rounding.md) quantify which conclusions survive perturbing all printed inputs. The 5% comparison with six free offsets is sensitive to frequency rounding alone.

The earlier commit 8288f7d is superseded. It used binary floating-point subtraction for approximately 2.466e12 kHz frequencies; for example, its A6-A7 value 0.01708984375 kHz is invalid. The corrected scripts parse every printed decimal as Fraction and perform matrix algebra exactly.

The exact repeated-transition D matrix contains A12-A23, A9-A22, A6-A7, A26-A27 and A26-A29. With the full printed Table-XIII covariance it gives Q=17.632668014685625/5, p=0.0034438184. A6-A7 is exactly 0.017 kHz, A12-A23 exactly 13.3 kHz, and A9-A22 exactly -5.71 kHz.

The 2026 2S-8S difference is appended as A10-N8S. Since A10 is correlated with A12, Cov(A10,A12)=24.944128 kHz^2 is retained in D Sigma D^T. The full result is Q=17.770843006474805/6, p=0.0068311289; the marginal 2026 control is Q=1.378249334822371, p=0.2403996, and the conditional increment is Q=0.138174991789180, p=0.7101021. Unknown A23-related covariances are scanned in verification/exact_difference_result.json.

The rational Table-XI design matrix has 29 rows, 25 level columns, rank 23 and six exact left-null relations. The requested A8 centroid relation is an exact design identity, with measured residual -8.292083333333333 kHz and Q=0.856331. The complete no-theory closure is Q=18.488701132875430/6, p=0.00512020. Allowing arbitrary offsets only on A12-A15,A22,A23 leaves Q_min=10.074745326233792/4, p=0.03918725.

These are published-value kinematic closures. They do not identify a physical cause, apply QED corrections, or reproduce the unrounded 79-constant CODATA adjustment. The 1.7 numbers are explicit uncertainty-scaling sensitivities only.
