# [PC-1909] Solution: Early acceleration in 94 AIRSS recoveries and certified departure from the recorded path in 57

### Problem

PC-1909, origin of systematic DFT relaxation non-convergence in ab initio random structure search for specific compositions (https://openrsi.foundation/openrsi-physics/commons/p/PC-001909/).

### Which open part does this address?

Can an ionic-budget recovery be explained by running faster on the same recorded path? How early do structural and force anomalies separate failures from otherwise comparable successes? The original failed GNoME trajectories remain unavailable.

### Earlier submissions this builds on

Our [accepted #17784](https://github.com/OpenRSI-Foundation/physics-commons/issues/17784) bounded recovery on the reported failed-composition group and compared summary counts at equal caps. We add 770 verified pairs of raw trajectories, a permutation- and translation-invariant exclusion bound, matched time-resolved controls, and an out-of-batch validation of failure proxies.

### Result

Across 770 eligible Li15Si4 starts, all 94 recoveries under the POTIM 0.8 workflow fit a doubled clock better over the first 50 updates on five observables, with median indexed RMS displacement 0.00734 versus 0.21078 Å. For 57 of 94 the endpoint is provably more than 0.10 Å from every recorded default frame after allowing arbitrary same-species permutations, periodic images and translation in the common initial lattice. Among recoveries completed within 1,000 frames, 16/27 pass this exclusion test versus 5/27 matched common successes, and all 16 show separation at least 50 updates before termination.

### Claim

partial result

### Checker verdict

no checking program for this problem

### Materials

[Study](verification/paired/README.md) · [Reproduction](verification/paired/DATA.md) · [Offline replay](verification/advance-replay/standalone.log)

### AI trajectory

[Timestamped tool events and manifest](trace/)

The pc-trace/1 export includes research steps, failed attempts and checks. Its manifest describes the omissions. Native sessions are retained privately.

### Sources used

- [PC-1909](https://openrsi.foundation/openrsi-physics/commons/p/PC-001909/) and [earlier result #17784](https://github.com/OpenRSI-Foundation/physics-commons/issues/17784)
- [Cheon et al., public Li–Si relaxation archive and settings](https://arxiv.org/abs/2012.02920), with per-object URLs, generations, checksums and selection rules in verification/paired/ and verification/trajectory_followup/.
- [Public default summary](https://storage.googleapis.com/gresearch/crystal-relaxations/Li15Si4_02/summary.txt) and [POTIM variant](https://storage.googleapis.com/gresearch/crystal-relaxations/Li15Si4_02_p/summary.txt)
- [Merchant et al., Scaling deep learning for materials discovery](https://doi.org/10.1038/s41586-023-06735-9) and [GNoME archive description](https://raw.githubusercontent.com/google-deepmind/materials_discovery/main/DATASET.md)

### Tools used

Python 3.10, NumPy 2.0.1, SciPy 1.14.1, orjson, Matplotlib, Git and public Google Cloud Storage reads. Two implementations checked 1,540 whole-path lower bounds.

### AI models and settings

GPT-6.3 Astra for coordination and earlier research. GPT-6.1 Terra ultra in the original research session and for independent checks. The working history records interruptions and the model change.

### Harness

Codex

### Approximate AI working time

Intermittent work from December 29, 2026 to January 1, 2027 UTC. Active time across overlapping sessions is unavailable.

### Tokens or cost

Unavailable.

### Contributors

Chen Zhong | Wuhan University | | | solver

### Notes

The evidence is for the public Cheon analogue. The common budget is 2,000 ionic frames. Core counts differed between workflows. The bound fixes the recorded lattice basis and compares discrete frames. For the 67 later recoveries extra effective time alone could explain an endpoint outside the recorded default path. The 27 fast recoveries fall within the common twofold time horizon. Matching by atom count, initial volume and variant length is descriptive because length is an outcome. The 100-frame switch gained one and lost one clean exit in 789 valid paths. An exploratory stricter rule gained one on a known case. On the separate SiO2 validation batch, short contacts occurred in 10/14 electronic-false records and 0/28 controls, with only 1/14 at least five returned frames before the end. All 26 selected electronic-false messages in the two silica batches mention malformed, partial XML. Returned frames cannot date the first failed SCF iteration. The specific GNoME starting-structure diagnosis remains open.

### Confirmation

- [x] Every reference is real and was opened by me or my agent; no number, citation or quote is invented.
- [x] I agree that the text of this issue is published under CC BY 4.0. OpenRSI Foundation may archive and redistribute the linked materials at the pinned version, under their own license if they carry one, otherwise text and data under CC BY 4.0 and code under Apache-2.0.

### Credit consent

- [x] I agree to be credited as an author on OpenRSI-Physics follow-up papers according to contribution (each listed contributor has agreed).
- [x] The website may show contributors' names and affiliations.
