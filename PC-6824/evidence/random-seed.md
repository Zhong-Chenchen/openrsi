# Random-seed control at 803 source structures

The first 803-structure fit used initialization seed 123. I trained a second fit with the same source list, draw 0, architecture, optimizer, scheduler, batch size and 25 epochs, changing only the initialization and shuffle seed to 42. Both fits use the same 256 ID and 256 H probe rows. The H probe is unlabelled. The source-only training assertion and the probe code never score H errors.

The probe row digests are identical for the two fits. Their H predictions have correlation 0.98733 and their ID predictions have correlation 0.99258. The H prediction mean differs by -0.053918 eV/atom and the ID prediction mean differs by +0.013055. This gives a scale-matched seed variation that is visibly smaller than the 80-to-803 mean change of +0.071469 in the seed-123 pair, although it is not a confidence interval for the historical curve.

| quantity | seed 123 | seed 42 |
|---|---:|---:|
| ID probe MAE | 0.231016 | 0.223233 |
| ID probe bias | -0.047358 | -0.034304 |
| H prediction mean | -0.615686 | -0.669604 |
| H prediction SD | 0.896661 | 0.967995 |

The first-affine pathway audit also has the same source-support result for seed 42. The two H-active columns with zero support remained unchanged. Its shared-null gradient projection was 8.91e-9 relative to the gradient Frobenius norm, the first AdamW update moved that projection by 5.19e-4, and the final H preactivation change had norm 0.405012 with a signed shared-null projection of -0.053415. Seed 123 at this size gave 1.15e-8, 2.09e-4, 0.454209 and -0.078819 respectively. These values are implementation diagnostics for two fits, not a mechanism estimate.

Replay:

    python scripts/train.py local/experiments/ref-803-seed42 --fraction 0.001 --seed 42 --draw 0
    python scripts/seed_compare.py local/experiments/ref-803 local/experiments/ref-803-seed42 results/seed-compare-803.json
    python scripts/check_pathways.py local/experiments/ref-803-seed42 > local/replay/pathways-seed42.json

The raw pathway output is results/pathways-seed42.json and the seed comparison is results/seed-compare-803.json. Both are structure-only diagnostics.
