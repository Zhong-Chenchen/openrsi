# Source-equivalent H preactivation results

This is an exploratory mechanism intervention after the locked H scoring pass. The prediction pass read the three saved checkpoints, structure graphs, IDs, H-presence mask and the JARVIS atom table. It did not open source_y.npy or any H label file. The raw matrices were written before the scoring pass. The labels used below are the already archived final-scoring extract. The intervention is retrospective and was not used to select a model or coordinate.

## Lock and independent checks

The intervention set contains all 85 H-free source elements in ascending atomic number plus source_mean. He (Z=2) is absent from the source alphabet and was excluded. The H and ID probe rows are 256 each. The raw H matrix is [q-intervention-raw.npz](../results/q-intervention-raw.npz), with explicit h_rows and h_entry_ids arrays. The ID matrix is [q-id-negative-control.npz](../results/q-id-negative-control.npz), with explicit id_rows and id_entry_ids arrays.

The q vector has ones in columns 19 and 36. For every checkpoint the rank-one source-preserving certificate has denominator 2, maximum source preactivation gap 0, and maximum H target gap below 5.6e-17 in float64. The H entry-ID digest is b8fb9f73240ca2c98d090f56d9dd79c7f83cd8413f0d13c2199cb4411d21505d and the ID entry-ID digest is ff97ae1f2d05f6f91b17fb59a2816703b15629daa776ac0198ee9d4d586572b1. The H digest equals the archived probe order.

The independent ID implementation ran all 86 variants on all 256 ID rows for each of ref-80, ref-803 and ref-8036. The maximum absolute prediction change was exactly 0 for every checkpoint and variant. scripts/verify_q_intervention.py independently recomputed the key cases, matched the scored values and printed

    PASS: key q variants, label scoring, rank-one source certificate and all 86 ID controls

The scoring script reproduces the three base H probe scores before reporting variants. It uses the real entry IDs from the archived probe CSV and writes LF-terminated results/q_intervention_scores.csv.

The saved independent check output is [q_intervention_check.txt](../results/q_intervention_check.txt).

## Quantitative result

The source-equivalent H representation changes the H prediction substantially while preserving the entire source-domain first-layer map. Across the 86 variants, 41 have a mean prediction drift that changes sign across the three source scales. A single additive intercept held constant across those three training sizes cannot produce these sign reversals. The result is a direct counterexample to identifying the H response from H-free source predictions alone.

| Variant | ref-80 drift | ref-803 drift | ref-8036 drift | ref-80 H MAE | ref-803 H MAE | ref-8036 H MAE |
|---|---:|---:|---:|---:|---:|---:|
| Li, Z3 | −0.288986 | −0.202339 | −0.067396 | 0.558027 | 0.385777 | 0.350408 |
| Na, Z11 | +0.111713 | +0.109155 | +0.108100 | 0.596779 | 0.502067 | 0.380351 |
| K, Z19 | +0.970922 | +0.383791 | +0.395950 | 1.135610 | 0.621173 | 0.594225 |
| C, Z6 | −0.672682 | −0.182289 | +1.056850 | 0.780143 | 0.395071 | 1.147822 |
| N, Z7 | −0.541076 | +0.053956 | +0.430814 | 0.669286 | 0.468069 | 0.636197 |
| O, Z8 | −1.662431 | −1.219927 | −0.804243 | 1.713644 | 1.265181 | 0.948178 |
| F, Z9 | −1.550106 | −1.628719 | −1.352823 | 1.605203 | 1.625775 | 1.409771 |
| source_mean | −0.137544 | −0.030095 | +0.236933 | 0.517705 | 0.482594 | 0.522084 |

The largest absolute mean drift is O at ref-80, −1.662431 eV/atom. The largest positive drift is C at ref-8036, +1.056850 eV/atom. The source_mean variant changes sign from −0.137544 to +0.236933 across the scales.

## Mean anchoring

For every variant, a label-free constant anchor subtracts its unlabelled mean drift from that same checkpoint's H predictions. It improves many large-offset cases, including O at ref-80 by 1.033809 eV/atom and C at ref-8036 by 0.548544 eV/atom. It is not uniformly helpful. The smallest anchor gains include −0.005615 for Z59 at ref-80, −0.011121 for Z12 at ref-803 and −0.023599 for Z15 at ref-8036. Thus a mean anchor removes a common offset component while leaving source-equivalent representation-dependent shape and spread.

All 258 scored rows, including raw bias, MAE, prediction drift, anchored bias, anchored MAE and anchor gain, are in [q_intervention_scores.csv](../results/q_intervention_scores.csv) and [q_intervention_scores.json](../results/q_intervention_scores.json). The raw predictions and the all-variant ID controls are available as separate arrays. Their mapped files and scores were included in local revision 94b1579. The intervention changes only H rows in the forward hook. It assigns no physical site energy and does not explain the historical 803,669-source trajectory by itself.

## Reproduction

Run from PC-6824 after the saved checkpoints are present.

    python -B scripts/q_intervention.py --out local/q-intervention-raw.npz
    python -B scripts/q_id_negative_control.py --out local/q-id-negative-control.npz
    python -B scripts/lock_q_intervention.py
    python -B scripts/lock_q_id_control.py
    python -B scripts/score_q_intervention.py
    python -B scripts/verify_q_intervention.py
