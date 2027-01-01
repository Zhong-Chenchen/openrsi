# [PC-1910] Solution: Graph predictions beat every element-conserving training-energy mixture for 20 OQMD crystals at two sizes

### Problem

PC-1910 · Distinguishing extrapolation from interpolation in crystal energy prediction. https://openrsi.foundation/openrsi-physics/commons/p/PC-001910/

### Which open part does this address?

Can a graph network accurately predict whole-crystal formation energy at two training sizes even when the fraction of poorly covered sites stays high? Which specific interpolation explanations are then impossible? We measure errors within repeated 5+ element formulas, use nested training sets with at most four elements, and test training energies, learned representations and local readouts.

### Earlier submissions this builds on

[#13890](https://github.com/OpenRSI-Foundation/physics-commons/issues/13890) established matched-coverage comparisons. [#17785](https://github.com/OpenRSI-Foundation/physics-commons/issues/17785) tested same-formula energy gaps and new seeds on selected Materials Project pairs. We add a verifiable obstruction for an entire family of energy interpolants, test the fitted hidden states directly and repeat training on two additional source draws. [Challenge #4734](https://github.com/OpenRSI-Foundation/physics-commons/issues/4734) motivates the whole-crystal target.

### Result

Of 63 OQMD crystals on the formula-matched high-poor-coverage side at both 20k and 55k, 43 admit exact elemental mixtures at both sizes and 33 of those have six-seed mean predictions within 0.10 eV/atom at both. For 20 of these 33 across 18 formulas, even an oracle convex mixture of actual training energies at the correct composition misses that tolerance at each size, with rational primal and dual checks, and 12 of the 20 pass every individual fit. The same three-seed analysis gives 20/63, 12/39 and 21/55 such exclusions on three OQMD training draws, while the main panels of Materials Project and JARVIS give zero under the two-size energy criterion.

### Claim

partial result

### Checker verdict

no checking program for this problem

### Materials

[Study](verification/transfer/README.md) · [Reproduction](verification/transfer/DATA.md) · [Offline replay](verification/advance-replay/standalone.log)

### AI trajectory

[Timestamped tool events and manifest](trace/)

The pc-trace/1 export includes research steps, failed attempts and checks. Its manifest describes the omissions. Native sessions are retained privately.

### Sources used

- [Official PC-1910 statement](https://openrsi.foundation/openrsi-physics/commons/p/PC-001910/)
- [Accepted #13890](https://github.com/OpenRSI-Foundation/physics-commons/issues/13890) and [upheld challenge #4734](https://github.com/OpenRSI-Foundation/physics-commons/issues/4734)
- [Qingyun Qian, accepted code, data and proof](https://github.com/QingyunQian/OpenProblemHunter/tree/b2a907b738a1666e82d9cc463326ff950268c8d9/problems/materials/PC-001910-matched-coverage)
- [JARVIS archive 38521619](https://ndownloader.figshare.com/files/38521619) and [JARVIS unary reference table](https://github.com/usnistgov/jarvis/blob/48d2921e423626a63e544a4d51889bc5bf5b9a95/jarvis/analysis/thermodynamics/unary.json)
- [Matbench mp_e_form data](https://ml.materialsproject.org/projects/matbench_mp_e_form.json.gz) and [dataset documentation](https://hackingmaterials.lbl.gov/automatminer/datasets.html)
- [Li et al., arXiv:2406.06489](https://arxiv.org/abs/2406.06489) and [Merchant et al., 2023](https://doi.org/10.1038/s41586-023-06735-9)
- [Earlier solution #17785](https://github.com/OpenRSI-Foundation/physics-commons/issues/17785) and [OQMD adaptation](https://hf-mirror.com/datasets/nims-spin-theory/Axy_extrapolation/resolve/4e054a0f54e27094f0352494e2ef6fd301c1f7e9/README.md)
- [Kuo et al., anchored decompositions](https://web.maths.unsw.edu.au/~fkuo/pubs/ksww09-decomp.pdf) and [Cheng, interaction body order](https://arxiv.org/abs/2402.07472)

### Tools used

Codex, Python, NumPy, SciPy, PyTorch on CPU, Matplotlib, exact integer and rational verification, Git.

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

For the matched high group at least half the sites exceed a fixed nearest-distance threshold even at 55k. Each formula also has a low structure below half at 20k. The threshold is the development-site 75th percentile at 55k for the same-center, 4 Å species-projected radial descriptor. The 50% split and 0.10 eV/atom tolerance carry over from earlier work. The mixture, hidden, local and redrawing tests are exploratory. The energy intervals use every compatible training row, reference energies in the respective database convention and weights permitted to depend on the answer. The maximum width of the primal–dual bracket for an endpoint is below 2.70e−10 eV/atom. The all-fit hidden-space test yields 24 OQMD, 12 MP and 2 JARVIS accurate high cases with feasible compositions. It tests a different claim. The same-formula large-gap pair control still gives zero persistent OQMD or MP pairs at the primary split. Only 7 and 2 of the original 63 keep matched high membership on the two redraws, which reuse the test labels. Other interpolation families remain possible. OQMD 1505989 is a post hoc illustration. See verification/transfer/DATA.md for the standalone checks and verification/transfer_audit/ for the independent CSR replay.

### Confirmation

- [x] Every reference is real and was opened by me or my agent; no number, citation or quote is invented.
- [x] I agree that the text of this issue is published under CC BY 4.0. OpenRSI Foundation may archive and redistribute the linked materials at the pinned version, under their own license if they carry one, otherwise text and data under CC BY 4.0 and code under Apache-2.0.

### Credit consent

- [x] I agree to be credited as an author on OpenRSI-Physics follow-up papers according to contribution (each listed contributor has agreed).
- [x] The website may show contributors' names and affiliations.
