# Literature and data audit, 2027-01-01

## Decision-relevant findings

1. A real classical, neutralized, planar **1/r** simulation benchmark exists.
   Gann, Chakravarty and Chester, *Monte Carlo simulation of the classical
   two-dimensional one-component plasma*, NASA record 19780021968 (1978), original
   report: <https://ntrs.nasa.gov/api/citations/19780021968/downloads/19780021968.pdf>.
   The report was opened through the web reader; its introduction explicitly
   specifies point charges confined to a plane, uniform neutralizing background,
   and interaction 1/r. Section VII and Tables VI and VII give MC pair
   correlations and structure factors, respectively: g(r) at Gamma = 36, 90,
   120, and S(k) at Gamma = 36, 90, for N=100. Table VI also includes HNC at
   Gamma=90; Table VII separately includes HNC at Gamma=90. Distances are r/a
   and wavenumbers ka. This is a useful independent *historical* finite-N
   benchmark, not a new or precision/thermodynamic-limit dataset. The original
   scan OCR is visibly corrupt in places; no reliable machine-readable table
   has yet been downloaded or visually transcribed. Do not use unchecked OCR
   numerical rows as verified input. The web reader returned indexed text but
   attempts to open page screenshots failed; no local PDF byte hash is available.
   Mazars, <https://arxiv.org/abs/1504.03570>, is an additional opened classical
   MC study explicitly using 1/r and homogeneous neutralizing background; its
   Fig. 4 shows S(k) maps for N=8100 near melting, not an available radial
   tabulation usable for this audit.

2. M. W. C. Dharma-wardana, *Coulomb bridge function and the pair-distribution
   functions of the two-dimensional electron liquid in the quantum regime*,
   Phys. Rev. B **82**, 195303 (2010), <https://arxiv.org/abs/1010.5175>, is a
   close prior result not found by the round-13 keyword ranking. Opened the
   full indexed text. It iteratively extracts effective bridge functions from
   ground-state quantum MC pair distributions, compares them to other QMC data,
   and emphasizes numerical problems when g is very small (Sec. III). Its
   mapped potential includes both diffraction corrections and a Pauli
   potential, so it is *not* the pure classical point-charge 1/r bridge
   function requested here. Nevertheless, claims of first 2D bridge-function
   extraction, first numerical 2D OZ inversion, or first bridge-improved 2D
   electron-gas comparison would be misleading; cite and explain the overlap.
   The earlier simulations by Totsui et al.,
   <https://ousar.lib.okayama-u.ac.jp/files/public/1/14059/20160527204120335219/Mem_Fac_Eng_OU_42_48.pdf>,
   also use a diffraction-softened potential plus Pauli term, so are not a
   pure 1/r classical benchmark.

3. All 38 files in the two RODARE records match their declared byte counts and
   MD5. `files.csv` records both hashes and the official direct download URL;
   `curves.csv` maps each of 225 curves to its figure, published curve label,
   plotted quantity, caption state and method. Run `audit_figures.py` on the
   source directory to regenerate them. `near_duplicates.csv` lists 25 pairs
   of PIMC curves whose printed x and y arrays agree to 1e-5; all listed pairs
   happen to agree exactly at printed precision. Examples include 2D_Fig2c
   curve 1 = 2D_Fig3a curve 6 = 2D_Fig5 curve 4 (rs=10, theta=4, N=34),
   2D_Fig2f curve 1 = 2D_Fig3b curve 1 = 2D_Fig5 curve 2 (rs=10, theta=1,
   N=34), and Annalen_Fig3 curve 0 = Annalen_Fig4 curve 1. Do not count copies
   as independent observations or holdouts. Some curves at one state are
   different observables drawn from the same PIMC sample; a lack of exact
   numerical equality does not establish statistical independence.

4. For 2601.14989 Fig. 3 and Fig. 10, captions say rs=5 while their displayed
   legends and RODARE curve titles say rs=4. Fig. 2 at rs=4 has exactly the
   same printed S(q) arrays as Fig. 3 for corresponding N and theta; Fig. 9
   likewise reproduces the Fig. 10 response. The evidence strongly supports
   rs=4 for those numerical curves, but document the source inconsistency.
   Note that Fig. 9/10 are chi/(n beta), not S(q). Fig. 6/7 are g(r), not
   S(q). In 2607.11406, Eq. (24) defines Delta F=(F(q,0)-F(q,beta/2))/F(q,0);
   Fig. 14's verbal caption redundantly says divided by S(q), whereas its
   plotted data agree with that once-normalized Eq. (24). Fig. 16 plots this
   same decay measure for different methods, not the ratio to the ideal gas
   (that ratio is Fig. 15). Fig. 14a theta=1 and Fig. 16b PIMC are identical.

5. If using any quantum cases in model selection, designate entire state
   points beforehand, e.g. use 2D_Fig2c curve 0 (rs=10, theta=4, N=54) only
   for development and reserve Annalen_Fig7 curves 4-5 (rs=30, theta=1 and
   theta=0.5, N=34) for final S(q) evaluation, excluding their associated
   derived curves from tuning. These are distinct thermodynamic states and
   not duplicated printed arrays; the deposits do not document random seeds
   or covariance, so the word *statistically independent* is not established.
   If no PIMC data at any state tune a model, more curves can be prospective
   benchmarks, provided that no repeated data are counted twice.

## Duplicate search and existing accepted work

- The local snapshot of the official page, taken 2027-01-01 13:07:23 UTC,
  is open/no solution and matches the pure-classical model. `review.json`
  reports status `free`, 0 accepted, 0 records, 0 threads and 0 direct issue
  matches as checked at 13:07:27 UTC. `issues-6299.json` contains one raw
  GitHub search hit, issue 7042, but it is a black-lens result for PC-11983 and
  only happens to contain a numeric/text match; it is not a PC-6299 solution.
  Accepted entry issue 6299 is PC-7567 (black lenses) and likewise unrelated;
  issue number must not be confused with problem number. Search results are
  necessarily incomplete and do not prove a global novelty claim.
- `related/PC-6299.json` gives PCR-450 as strongest related keyword hit and
  PCR-5139 for references to 2601.14989. PCR-450 (PC-6300) addresses thermal
  RPA finite-size mesh correction to a Gaussian-tapered interaction-energy
  estimator; its reported mean absolute error is 0.006051 versus 0.001083
  e² kF across nine size pairs, six improved. It does not claim a classical
  bridge parametrization. PCR-5139 (PC-5622) proves first-order exchange
  free-energy bounds, not a correlation bridge. Their original official JSON
  snapshots were opened and verified by SHA-256 (below); direct live site
  pages and GitHub issues could not be opened by the web tool.
- A supplementary local scan of the snapshot's 11,640 accepted entries
  searched `problem`, `result`, `advance`, `cite_title`, and `main_claim`
  for `bridge function`, `coulomb bridge`, `2d ueg`, `2d electron gas`, or
  `two-dimensional electron`. It returned PC-6300/#450, PC-5622/#5139,
  PC-4728/#1289, PC-4936/#5269, and PC-90854/#8182. The last three concern,
  respectively, an electron-gas energy inequality, a gated energy bound, and
  a crystal energy bound rather than extraction of the classical bridge.
  A scan of founding problem titles/statements with both bridge function and
  Coulomb/electron found PC-6299 alone. These are finite keyword checks, not
  exhaustive semantic searches; the additional matches have not been opened
  as primary materials.
- Attempts to open the live official problem page and GitHub issue search via
  the web reader returned inaccessible/internal errors. The parent also
  reported sandboxed and escalated curl DNS failures. A keyword web search was
  attempted but returned unrelated hits and is not a complete GitHub search.
  **No claim of a successful live refresh after the snapshot is warranted.**
- At about 2027-01-01 14:14 UTC, `curl -L --fail --silent --show-error
  --connect-timeout 5 --max-time 12 --output literature/gann1978.pdf
  https://ntrs.nasa.gov/api/citations/19780021968/downloads/19780021968.pdf`
  in the sandbox failed with `curl: (6) Could not resolve host: ntrs.nasa.gov`.
  The same read-only command outside the sandbox was attempted with approved
  escalation and failed with `curl: (28) Failed to connect to ntrs.nasa.gov
  port 443 ... Connection timed out`. No partial PDF was left. The indexed
  text seen through the web reader must not be described as a saved PDF.

## Sources and provenance

The two opened papers are Kalkavouras et al.,
<https://arxiv.org/abs/2601.14989> (v2, PDF SHA-256
`5667dd42ae7149bbc515e628cb6eb291d65af4d5d0102491e02e5c781fe7fd40`,
successful snapshot retrieval 2027-01-01 08:57:04 UTC), and Dornheim et al.,
<https://arxiv.org/abs/2607.11406> (v1, SHA-256
`456e8583e42d0cf31da050e711f10641e2a9020118f750c751c08d5894090bb8`,
retrieved 13:12:07 UTC). The 2026 papers, metadata, and 38 tabulations were
opened as saved local source files. The relevant success and failure entries
from the original request logs are included in `access_provenance.jsonl`. Direct metadata:
<https://rodare.hzdr.de/api/records/4982> (SHA-256
`c5fc694e625891a497576a4a41c2bae7edcdbdef1dc961cc0c968bcf6970fdea`),
<https://rodare.hzdr.de/api/records/5025> (SHA-256
`e0b8c3bd83cbc556851b1b02869b28323672e3cdc4c57d027bd18b2a0b65be3d`).
The records identify the deposit units as those of the associated figures;
both are CC BY 4.0. PCR records were retrieved at 13:20:06 UTC, SHA-256
`886412d18e51198b688e9d5a5ce843f41ce3129574ba7e2e34dba8d5cd3a8dba`
(<https://openrsi.foundation/openrsi-physics/data/records/r/PCR-450.json>) and
`fbf2709456f219743001c0c780bd59d1861900fe4066a0aa5745ccdf60aaedd1`
(<https://openrsi.foundation/openrsi-physics/data/records/r/PCR-5139.json>).
The direct public metadata and papers were also attempted in the web reader;
arXiv records opened, the RODARE pages returned inaccessible. NASA and the
2010 arXiv indexed text were opened through the web reader at approximately
14:12 UTC, with source URLs and limitations above; no bytes were saved from
those web-reader-only sources, hence no locally verifiable hash is claimed.

The archive's PIMC uncertainty columns can be reversed in sign for negative
response curves: use min/max rather than assuming the named `ylow` column is
smaller. PIMC q bins share simulation trajectories and are not independent
error samples. Finite size and finite imaginary-time error must be examined
separately; 2D_Fig6/7 do not provide the short-range classical pair histogram.
