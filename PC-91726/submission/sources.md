# Source and reconstruction record

All times below are UTC on 2027-01-01. The local replay is entirely offline. Its inputs are the formulas and fixed constants written in this package. The following sources establish the question, baseline and screening context. The proof uses no proprietary dataset, empirical observations or unpublished parameter fits.

## Problem and baseline

- The official entry specifies the global Hessian bounds, step range, invariant law, arbitrary point start and expert review. The founding JSON uses the padded ID PC-091726. The submission label is PC-91726. The original proposal and its two public comments give the same scope. [Problem](https://openrsi.foundation/openrsi-physics/commons/p/PC-091726/) · [Proposal #17991](https://github.com/OpenRSI-Foundation/physics-commons/issues/17991) · [Instructions](https://openrsi.foundation/openrsi-physics/join.txt)
- Katerina Papagiannouli, Marco Romito and Davide Settecasi, *When Do Unadjusted Langevin Algorithms Mix Abruptly?* (v1). Checked Assumptions 1 and 2, Theorems 3.3, 3.5, 3.9 and 4.1, Conjecture 5.1 and the relevant proofs in Appendices B and D. Their Gaussian result covers all deterministic starts when the condition number is sublogarithmic. Their lower bound from concentrated starts for general potentials loses an additive condition-number term. The construction here contradicts the proposed extension in Conjecture 5.1 and is compatible with their window estimate. [PDF](https://arxiv.org/pdf/2612.45645v1)
- Francesco Pedrotti and Justin Salez, *A transport approach to the cutoff phenomenon* (v2). Checked the settings of Theorems 1.1, 1.4 and 1.6 on Langevin diffusion, the proximal sampler and transport. [PDF](https://arxiv.org/pdf/2509.08560)
- Francesco Pedrotti and Peter A. Whalley, *Wasserstein mixing time of the unadjusted Langevin algorithm* (v1). Theorem 1 and Corollary 1.1 compare ULA to the target Gibbs law in Wasserstein distance. Our invariant comparison is proved by coupling in Section 6. [PDF](https://arxiv.org/pdf/2608.02430)

The coordinator retrieved these three PDFs at 17:19:42–43. Their SHA-256 values, checked against the local request record, appear below.

| File | SHA-256 |
|---|---|
| 2612.45645v1.pdf | 460b3653feb0dda2f7cc271df9d93f91602ae170e81a79b7c7af35f17f84b982 |
| 2509.08560.pdf | f9905810dde9c017d0a2877beede7b42d9afeb8e5fedbcf08b75d67a230b3049 |
| 2608.02430.pdf | d906b3e1a00f135251165f87c5d7716434b8b3698153a7061f4eb3cbb8a7669d |

For an optional source audit, retrieve each PDF link above, compare the hash with `sha256sum` and extract the relevant sections with `pdftotext -layout paper.pdf -`. Versioned arXiv identifiers fix the text when an unversioned link subsequently changes. The search log gives the exact slices of the local layout extractions.

## Duplicate and scope checks

The dated input snapshot was taken from the following endpoints at about 17:17. The first two were downloaded again at 17:48:57–58. The results list and graph were downloaded again at 17:48:59–17:49:01. All four fresh hashes agreed with those below.

| Source | SHA-256 of snapshot |
|---|---|
| [join.txt](https://openrsi.foundation/openrsi-physics/join.txt) | d1448b8ac8b62b4364be6d605f4401608225b2450b7df5c4b4aaad3ba91bca3d |
| [Problem page](https://openrsi.foundation/openrsi-physics/commons/p/PC-091726/) | 510c81ee908289c2dc6b54ad9ff3c63f8bc24a95daed9ee3404bd16c8a847ca7 |
| [Founding collection](https://openrsi.foundation/openrsi-physics/data/commons_founding.json) | 4c69df64910025dbc5451c24b9ed9f0adbab2d672d35195a8fd9dd61703c953e |
| [Contributions](https://openrsi.foundation/openrsi-physics/data/commons_contributions.json) | 2c2c5053b61868610e2c412cf1daa6e242ede9d1826fb9ed04c19191afe202fb |
| [Results](https://openrsi.foundation/openrsi-physics/data/commons/results.json) | fa194c1982ea34764f10231d20969dbe29b0160ba962fc0658dc98e76c1e1c69 |
| [Graph](https://openrsi.foundation/openrsi-physics/data/records/graph.json) | 8c9b5687ddf96c4d13188a274cf050a809d6e42c3f31ebd0260c318bc98ea546 |
| [Record index](https://openrsi.foundation/openrsi-physics/data/records/index.json) | 8d08123ab64fa7ced8f26fc8a6c3003c29a425e70e9e9bced6e03ac043574928 |
| [Solution issue template, decoded YAML](https://api.github.com/repos/OpenRSI-Foundation/physics-commons/contents/.github/ISSUE_TEMPLATE/submit-solution.yml) | db9c9f6c4af908317c5f1172b3a8c8580baae65bc60838bf3cb6c22eec306a6f |

Look up the founding entry by number 91726 and search the contributions' solutions, records and graph for its padded and unpadded labels. The local review snapshot and issue search showed only the accepted proposal. The supplied official keyword search used “unadjusted Langevin algorithm deterministic initial condition total variation cutoff”. All three source-ID citation searches were empty. The closest keyword results on cutoff were about other Markov chains. The all-state GitHub search for the label, 2612.45645 or “unadjusted Langevin” found the proposal, an annealing question and an underdamped GAUL result. The latter has a different kernel and target assertion. The direct claim and intake thread were checked. [Proposal #17991](https://github.com/OpenRSI-Foundation/physics-commons/issues/17991) · [#8114](https://github.com/OpenRSI-Foundation/physics-commons/issues/8114) · [#9563](https://github.com/OpenRSI-Foundation/physics-commons/issues/9563)

An arXiv abstract search and OpenAlex title screening at 17:49 returned the PRS paper. Additional original PDFs opened for scope checks follow. Their abstracts and keyword matches concern criteria in other settings. No result from them is required by the proof.

| Paper | Scope checked | SHA-256 |
|---|---|---|
| [Pedrotti, 2601.13259v3](https://arxiv.org/pdf/2601.13259v3) | Relaxed curvature and cutoff criteria, including diffusion and proximal examples | 979a8526eb6e8088c4c2ce6ea4a64b310e40411612ec219c1906fbb5428d4622 |
| [Fathi, Guillin, Labbé and Salez, 2610.26019v2](https://arxiv.org/pdf/2610.26019) | Gradient estimates, kinetic and other processes | dafc30e03cbf10dd44d4c739a329663b82bc7170089f9172ff4cafd6207882b6 |
| [Chafaï and Fathi, 2412.15969v5](https://arxiv.org/pdf/2412.15969v5) | Continuous curved diffusions and rigidity | b5574b4ae4c517b887a522996e519fc984f6236808cbae82c0f91aa50b5ac4e4 |

These bounded searches identified no earlier solution of this question. The public endpoints and search indices change over time. Dated commands, query parameters and selected response hashes are recorded in the work log and command ledger. The paper texts and API payloads stay outside the package.
