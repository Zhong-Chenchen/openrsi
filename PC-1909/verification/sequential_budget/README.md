# Equal-budget replay and composition audit

This is a partial result for PC-1909 based on the public Cheon random-relaxation data. The original GNoME failing trials and their VASP logs are unavailable here. The calculation below is an archive replay in **ionic-step units**. It does not identify the GNoME-specific cause or establish an equal-CPU or equal-wall-time improvement.

## Result

Take the planned LiSi suffixes 1–2,000 in each of the three Cheon batches. The suffixes identify independently generated starts, not matched atomic structures. The batch labels are nominal initial volumes of 320, 400 and 560 Å³. The summaries record eight formula units whenever the field is present. The observed initial cell volumes are 304.022–335.978, 380.011–419.982 and 532.034–587.952 Å³ respectively.

For the 320 batch, 1,955 starts have blank-message, finite-energy clean exits. These use 1,058,294 recorded ionic steps. Reserve the maximum 2,000 steps for each of the other 45 starts, including all failures and missing or incomplete records. The 2,000 starts can then be run sequentially in **any order** within 1,148,294 charged ionic steps, producing at least those 1,955 recorded clean exits in this replay. The calculation assumes a single run per start capped at 2,000 ionic steps. A clean run stops at its recorded exit. Error or partial runs may end earlier, but their accounting still reserves the full cap. Setup, structure generation, restarts, failed electronic iterations and elapsed or CPU time are not measured by this step budget.

The 400 batch has 47 explicitly electronically converged but ionically unconverged starts at 2,000 steps. It has at most 1,953 possible clean exits out of 2,000, even if every other unresolved or error record is treated as a success. The same upper bound for the 560 batch is 1,940, because 60 starts reached the ionic cap. These are bounds on this selected archive, conditional on its status labels and the 2,000-step cap. See [derivation.md](derivation.md) for the proof and accounting.

The practical fixed-budget replay also uses 1,000 outcome-blind pseudorandom start orders per batch. At a budget of 1,000,000 ionic steps, the median lower bound for the 320 batch is 1,702 completions. The medians of intentionally optimistic upper bounds for the 400 and 560 batches are 1,616 and 1,484. In all 1,000 sampled order pairs, the 320 lower bound exceeds each comparator upper bound. The nearest-rank 2.5%–97.5% ranges of the **differences** are 48–123 and 180–259. These ranges describe order variation within these fixed pools. They are not population confidence intervals. The selected pools and budget were examined after the data were available.

Initial space-group labels are associated with work. In the 320 pool, the 371 `P1` starts give 361 clean exits at 1.047 clean exits per 1,000 charged steps, using the conservative accounting above. The 1,616 starts with a known non-`P1` group give 1,594 exits at 2.050 per 1,000 steps. The 13 starts with unknown initial group are reported separately. A space-group filter could change structural diversity and its generation cost is not counted. This association does not establish that symmetry itself causes the difference.

As a size-stratified comparison, select known 15- and 18-atom cells from Li₂Si batch 02 and SiO₂ batch 04. Both batches have an eight-core setting and 2,000-step cap in Table 1. Assign every start with missing cell size to the selected Li₂Si group as a failure, and to the SiO₂ group as a success. Also give every SiO₂ record except its 237 explicit ionic-limit rows a success. The resulting Li₂Si lower rate is 813/881 = 92.28%, while the SiO₂ upper rate is 1,868/2,105 = 88.74%. This handles missing size and unknown terminal status adversarially. Composition, cell geometry, starting-volume distributions, and potentially other settings differ, so the contrast is descriptive rather than a causal isolation of chemistry.

Cheon Table 1 reports rounded whole-batch total core-hours of 414,000, 511,000 and 231,000 for the three LiSi batches, and 4,853, 2,875 and 1,912 clean exits. The respective ratios are 1,172.2, 562.6 and 827.7 clean exits per 100,000 reported core-hours. These ratios use different-sized whole batches and rounded aggregate times. They are not the sequential equal-step experiment and do not reveal individual-run costs.

## Reproduction

The code requires Python 3.10 or later and only its standard library. Run from the repository root `PC-1909/`.

```sh
python3 -B verification/sequential_budget/fetch_inputs.py
sh verification/sequential_budget/check.sh > /tmp/pc1909-check.txt
diff -u check_output.txt /tmp/pc1909-check.txt
```

`fetch_inputs.py` uses seven public summary objects, saves them under ignored `sources/raw/`, and checks their SHA-256 values without overwriting an existing mismatched file. It does not require VASP. If the objects are already present with the expected hashes it uses the local copies. The full verification output is in [check_output.txt](../../check_output.txt). It includes all five budget levels, the result for seed 0, every source hash, subgroup counts, the independent 18,000-entry check against the previous 2,000-cap curves, and a direct replay of seed 0 by a second implementation. The recorded output was generated with Python 3.10.12.

The source object for each batch is `https://storage.googleapis.com/gresearch/crystal-relaxations/<batch>/summary.txt`, where the batch names are listed in [verify.py](verify.py). The seven exact paths and expected hashes are implemented in [fetch_inputs.py](fetch_inputs.py) and `verify.py`. The scientific setting and Table 1 are from Cheon et al., *Dataset of Random Relaxations for Crystal Structure Search of Li-Si System*, arXiv:2012.02920v3, https://arxiv.org/abs/2012.02920. The problem is in Merchant et al., *Scaling deep learning for materials discovery*, https://doi.org/10.1038/s41586-023-06735-9 and https://openrsi.foundation/openrsi-physics/commons/p/PC-001909/.

The [official prior-result screening snapshot](prior-screening.json) records the December 31, 2026 search, endpoint hashes and the absence of an exact PC-1909 accepted result or issue in that search.

## Interpretation

The stated batch-volume labels follow Table 1, whose column heading says volume per formula unit. The actual summary's initial-volume field is near 320, 400 or 560 while its formula-unit field is eight. We therefore report the directly recorded total-cell values and divide by eight only when explicitly reporting per-formula-unit volumes. The table heading and the summary fields do not by themselves identify the original generator's exact volume input or establish matched structures.

The initial structures, symmetry and distance distributions, random seeds and possibly run conditions are not fully controlled between batches. A clean exit does not establish discovery of the same low-energy minima or equal search coverage. Ionic steps have variable electronic and computational cost. The source paper's reported aggregate core-hours cannot be attached to individual trajectories, and the values are rounded. The bounds and randomized replay quantify what follows from the archived labels under the specified accounting, not a prospective, independent replication.
