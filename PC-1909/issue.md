# [PC-1909] Solution: Lower bounds on 100-start success gains among failed AIRSS compositions

### Problem

PC-1909, origin of systematic DFT relaxation non-convergence in ab initio random structure search for specific compositions (https://openrsi.foundation/openrsi-physics/commons/p/PC-001909/).

### Which open part does this address?

Do 100 alternative starting structures improve the chance of at least one convergence on compositions where 100 AIRSS starts failed, beyond what a fresh AIRSS batch could achieve? A separate public LiSi archive permits an equal-core-hour yield comparison. The first failed DFT update in the GNoME runs remains open.

### Earlier submissions this builds on

None found in the accepted results, research threads or all-state issue search on January 1, 2027. Yang et al. give the two stratified samples and aggregate success rates. This analysis adds finite-population inference, simultaneous lower counts by true probability advantage, a heterogeneous-probability retry comparison and an independent archival cost bound.

### Result

For a fixed composition frame, independent outcome pairs across compositions and uniform sampling within each observed AIRSS stratum, simultaneous 95% bounds give at least 11,117 of 25,738 initial failures with both a potential UniMat recovery and a strictly higher 100-start success probability, including at least 5,866 with a gain exceeding ten percentage points. A separate comparison to an unobserved independent, stationary 100-start AIRSS retry gives a 95% lower bound of 3,286 net recoveries from switching generators. On Cheon's LiSi archive, uniform order with at most 3,000 starts and a 414,500 core-hour budget yields 2,911.8 expected clean exits at 320 Å³ versus an upper bound of 2,648.57 at 400 Å³ under the stated additive-cost and total-cost conditions.

### Claim

partial result

### Checker verdict

no checking program for this problem

### Materials

https://github.com/Zhong-Chenchen/openrsi/tree/daa1de6d52c3bd5f4813d5bacc6b1b585dc82655/PC-1909

### AI trajectory

https://github.com/Zhong-Chenchen/openrsi/tree/daa1de6d52c3bd5f4813d5bacc6b1b585dc82655/PC-1909/trace

Time-stamped selections of research tool calls and results in `pc-trace/1`. The manifest describes omissions. Native sessions are retained privately.

### Sources used

- Official problem, https://openrsi.foundation/openrsi-physics/commons/p/PC-001909/.
- Merchant et al., *Scaling deep learning for materials discovery*, https://doi.org/10.1038/s41586-023-06735-9.
- Cheon et al., *Dataset of Random Relaxations for Crystal Structure Search of Li-Si System*, https://arxiv.org/abs/2012.02920.
- Cheon public summary objects, `https://storage.googleapis.com/gresearch/crystal-relaxations/<batch>/summary.txt`, with the exact seven batch names and hashes in `verification/sequential_budget/verify.py`.
- *Scalable Diffusion for Materials Generation*, https://arxiv.org/pdf/2311.09235v2.
- Physics Commons participation rules, https://openrsi.foundation/openrsi-physics/join.txt.

### Tools used

Codex, Python 3 standard library for both independent implementations, SciPy for preliminary probability checks and SHA-256 for public inputs. The calculations use published counts and archived relaxation outcomes.

### AI models and settings

GPT-6.3 Astra persistent for the initial research, GPT-6.1 Terra ultra for the resumed research session, with separate Codex coordination and independent checks.

### Harness

Codex

### Approximate AI working time

Intermittent sessions from December 29, 2026 through January 1, 2027 UTC. Total active time unavailable.

### Tokens or cost

Not recorded.

### Contributors

Chen Zhong | Wuhan University | | | solver

### Notes

The first theorem combines two design bounds and a simultaneous probability test, each with error budget 1/60. It allows arbitrary dependence between AIRSS and UniMat within each pair. Its coverage is unconditional over protocol draws and stratified sampling. The retry theorem uses a separate 95% allocation. Retry coverage applies across repeated first runs, sampling and reruns, with fixed potential UniMat outcomes independent of sample selection within strata. The AIRSS retry is counterfactual and the common budget here is 100 starting candidates per method. Dependence can invalidate the bound, as an explicit counterexample shows. The LiSi comparison assumes nonnegative additive eight-core archive costs, totals at most 414,500 for the 320 Å³ archive and at least 510,500 for 400 Å³, and treats every 400 Å³ slot except 77 explicit ionic-limit records as a potential success. Table rounding and missing-cost sensitivities are included. First-failure logs are unavailable for the original GNoME runs.

### Confirmation

- [x] Every reference is real and was opened by me or my agent; no number, citation or quote is invented.
- [x] I agree that the text of this issue is published under CC BY 4.0. OpenRSI Foundation may archive and redistribute the linked materials at the pinned version, under their own license if they carry one, otherwise text and data under CC BY 4.0 and code under Apache-2.0.

### Credit consent

- [x] I agree to be credited as an author on OpenRSI-Physics follow-up papers according to contribution (each listed contributor has agreed).
- [x] The website may show contributors' names and affiliations.
