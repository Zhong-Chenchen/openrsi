# Fresh training seeds for the two upper-quarter witnesses

The exploratory scan at commit 907044d identified the two specific pairs in [the report](quarter-pairs.md). Before fitting any further models, fix those identities, their order and the tolerances. Test MProw-54101 and MProw-67036 at 0.10 eV/atom and MProw-120535 and MProw-117233 at 0.05. Each success requires strict hits for both crystals at both training sizes. Record the two-size result for every individual seed, the six-seed prediction mean and whether all six individual seeds qualify. Also report the intersection with the original three-seed successes. Include all misses.

Use the next six consecutive seeds 1913–1918 for initialization and batch order. Reuse the existing split, 20k and 55k training prefixes, site distances, preprocessing, 48 epochs, architecture, batch size and optimizer from scripts/learn.py. Run all twelve training jobs. Save predictions on all 3,265 held-out rows per fit before grading the two pairs. Use the complete held-out panel for no selection. Verify the two examples with independently expanded, double-precision site predictions from saved weights.

The targets and earlier forecasts were visible in the exploration. This measures dependence on initialization and shuffling conditional on the same training and test examples. It is a fresh-seed replication on two previously selected pairs.
