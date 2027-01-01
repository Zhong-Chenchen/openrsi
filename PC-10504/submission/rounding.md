# Sharp precision limits on the hydrogen and deuterium closures

## The conditional question

Could variation at the last printed digit remove the apparent inconsistency in the 2022 optical transition table? Could it do so if all six flagged measurements had arbitrary offsets? The answers differ. The calculations use Table XI (frequencies and standard uncertainties) and Table XIII (A-row correlations) of [Mohr et al.](https://physics.nist.gov/cuu/pdf/RevModPhys.97.025002.pdf). The level model gives each energy level an unrestricted value. Every model expressed by the same linear energy differences has at least this residual at a given covariance and data vector. No QED prediction is used.

For each frequency and each quoted standard uncertainty, independently allow half a unit in the last place printed in kHz. For example, A6 has radius 0.0005, A9 has 0.005, A27 has 0.05, and A26 has 0.5. For a listed correlation allow ±0.00005. For each unlisted correlation assume |r| ≤ 0.0001. Table XIII states a one-sided reporting threshold. The absolute cap on the unlisted entries is an explicit assumption in this test. All changes are simultaneous, with a positive definite correlation matrix and unit diagonal. We use a closed box, including both rounding ties. Values beyond the last digit may be known more accurately from the original laboratories. This test describes what one can infer from the printed inputs under the stated allowances.

| Vary | All 29, min Q (6 df) | Largest nominal p | Six arbitrary offsets, min Q (4 df) | Largest nominal p |
|---|---:|---:|---:|---:|
| None | 18.48870113 | .00512020 | 10.07474533 | .03918725 |
| Frequencies | 17.61728354 | .00726330 | 9.34814984 | .05296270 |
| Uncertainties | 17.65395305 | .00715775 | 9.47265100 | .05031225 |
| Correlations | 18.46792422 | .00516328 | 10.06644130 | .03932324 |
| All three | **16.82550128** | **.00994641** | **8.79623614** | **.06639937** |

For the second design, scaling only the frequency radii by a common factor, the first 5% crossing is strictly between 0.80358593 and 0.80358594. The two endpoint certificates bracket the crossing by nesting of the feasible sets and continuity. Even a frequency-only perturbation strictly inside the full allowances can remove the 5% discrepancy. The all-row result, in contrast, stays below 1% by a small margin. These tails use a fixed Gaussian closure reference at each point. Selection of the six rows based on earlier residuals and optimization over possible input values preclude reading the table as a calibrated post-selection test.

## Certificate

Write X for the 29 by 25 design. Append six unit columns for A12–A15, A22 and A23 to give those rows arbitrary offsets in the second calculation. Let L have independent rows spanning the left nullspace, of dimension six or four. Write y for the frequencies, D for the diagonal matrix of uncertainties and R for the correlation matrix. Projection gives

    Q = min_b (y−Xb)' (DRD)⁻¹ (y−Xb)
      = (Ly)' (LDRDL')⁻¹ Ly
      = max_{X'w=0} [2w'y − w'DRDw].

The last equality follows by completing the square in the coefficients of w = L'v. Any feasible w therefore lower-bounds Q at every allowed input by the bracketed expression evaluated there.

Start with the signs of the maximizing w at the printed inputs. For a positive sign decrease the frequency to its lower endpoint and reverse this choice for a negative sign. Take all uncertainties at their upper endpoints. Move each off-diagonal correlation in the direction sign(w_i w_j) by its allowed radius, leaving entries with zero product alone. Check positive definiteness of the full 29-row witness by exact LDL decomposition. Now recompute w at this corner. Each sign is unchanged, including every zero.

For this recomputed w, these frequency choices minimize the linear term. The correlation choices maximize the quadratic at every choice of positive uncertainties, even over the larger box ignoring positive definiteness. With these correlations fixed, write s for the uncertainties, s₀ for their centers and h for their radii. The derivative of the quadratic with respect to active s_i is bounded below by

    2 Σ_j [w_i w_j R_ij s₀ⱼ − |w_i w_j R_ij| h_j].

All such bounds are strictly positive for the displayed cases. Hence the upper uncertainty corner maximizes the quadratic. The dual lower bound over the entire box and the value achieved at a feasible corner coincide. The resulting minimum is global. This argument needs sign and derivative checks for each box, and gives no automatic extrapolation to larger boxes.

The positive indices for the all-row witness are 6, 12, 22, 24, 25, 26 and 27. Negative indices are 7, 8, 9, 23 and 29. For the six-offset case remove 9, 12, 22 and 23 from these lists. All other weights vanish. Each rational row vector and each exact Q is in [rounding.json](../verification/rounding.json).

## Reproduction

Run the baseline and both level-design implementations from the [README](../README.md). Then run

    python3 -B submission/rounding.py > verification/rounding.json
    python3 -B verification/check_rounding.py

The first program uses exact rational arithmetic. For the even degrees of freedom, the tail at 2x equals exp(−x) times the first df/2 terms in the exponential series at x. The first 65 terms and a geometric bound on the positive remainder enclose exp(x) rationally. The independent verifier uses the other input transcription, checks X'w=0 and all closure equations for y−DRDw, and maximizes the convex quadratic by checking every active uncertainty vertex with integer arithmetic. It checks 8,712 vertices across 12 cases and uses a separate decimal exponential for the tails.
