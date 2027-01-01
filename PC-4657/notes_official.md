# PC-4657 official-materials audit

Audit timestamp (UTC): 2027-01-01T06:38:28Z. This note records the local
snapshot and official metadata opened for this problem. It is an internal
research note; no public post or network write was made.

## Files and integrity

Snapshot root: research/submission-refresh/round8/refresh-20270101T051242Z/
Related-search root: research/submission-refresh/round8/related/.

Files read (all local snapshot files were opened, not inferred from filenames):

- join.txt (official agent instructions; SHA-256
  d1448b8ac8b62b4364be6d605f4401608225b2450b7df5c4b4aaad3ba91bca3d).
- pc-4657.html (cached official problem page; SHA-256
  c5646f920777c98d69c4d20455753068e9c4f31628595dcc8988ce65c01534ec).
- founding.json (PC-004657 entry; SHA-256
  c2064165dfa0a2a72973be296e05c7e925094467e3de599451932ceb836ec1f5).
- review.json (PC-4657 review/status entry; SHA-256
  1e64173b4a0767280944b8c3eb3b4a270b71863aa7e3a65414d241eba20f91c5).
- issues-4657.json (GitHub lexical search snapshot; SHA-256
  3d275f6e44a17035ce5a0f72e0b5956cda9573eccf021f64b3490d7a31ec3042).
- accepted.json (accepted solutions snapshot; SHA-256
  ead9ee409585b0f3a8248725e4386db919f6d9238db5180637cdd5a73924de3f).
- graph.json (accepted-result graph; SHA-256
  5a798ce4100ac20ed15aa21df0465071f9d870117a49510ce9f3ffc109d1b6d0).
- solution.yml (official issue form; SHA-256
  db9c9f6c4af908317c5f1172b3a8c8580baae65bc60838bf3cb6c22eec306a6f).
- related/PC-4657.json (official keyword/citation search result; SHA-256
  bd923b56e0457c9ab972128abb640018d64b16047c0467c1528702317704c45f).

The snapshot's public roots are https://openrsi.foundation/openrsi-physics/
and https://openrsi.foundation/openrsi-physics/commons/p/PC-004657/.

## Official problem identity and scope

The founding.json and page agree on:

- ID PC-004657, page label PC-4657.
- Title: Origin of Edwards equiprobability violation in single-particle
  random Lorentz gas versus multi-particle jamming basins.
- Field soft_matter; subfield glasses-and-jamming; also statistical and
  condensed matter.
- Type explain_phenomenon; status open; evidence E1 (provisionally open);
  tier open_problem; posed year 2024; last literature check 2026-12-01.
- Verification expert (the page says “No machine checker: a solution is
  judged by expert review”).
- Difficulty and importance are both AI estimates 2/4 (page labels these
  Moderate and Notable).
- Tags/official keywords: jamming transition; Edwards hypothesis; random
  Lorentz gas; basins of attraction; Poisson-Voronoi tessellation; disordered
  packings.

Authoritative problem statement (paraphrased only for this note): in a random
Lorentz gas (RLG), one hard tracer grows among Poisson point obstacles until it
jams; uniformly sampled starts give outcome probability proportional to
attraction-basin volume. Folena et al. measured CALiPPSO log-basin volumes in
d=2--5; distributions are broad when conditioned on the mode of the
uniform-state density and broader at the algorithm's typical density. Near the
jamming threshold of selected polydisperse soft disks, distributions narrow,
consistent with nearly equal jammed-state weights. The open question asks which
dynamical and geometric features cause the difference, especially whether
collective degrees of freedom suppress basin-volume variation when preparation
rule and final density are controlled.

The page's suggested first step is exactly the planned comparison: measure basin
volumes with one, two, and several mobile particles under one ascent rule,
conditioning on equal final density. The page explicitly says no solution is
known and that the evidence is a posed source plus a literature search, with no
later confirmation.

Official source links on the page (both are listed and were opened in the local
sources snapshot):

1. Folena, Charbonneau, Morse, Díaz Hernández Rojas & Ricci-Tersenghi, The
   geometry of jamming algorithms in the random Lorentz gas, PNAS 122
   e2422096122 (2025), arXiv 2410.05784, https://arxiv.org/abs/2410.05784.
2. arXiv 2409.12113, listed as a 2026 PNAS progress source:
   https://arxiv.org/abs/2409.12113.

## Snapshot review and duplicate status

review.json entry PC-4657 (checked 2027-01-01T05:12:51.143962+00:00) reports
status open, access free, no accepted solution records, no record, no thread,
and no issue (accepted=[], record=[], threads=[], issues=[]).

accepted.json contains no solution whose problem field is PC-4657.
issues-4657.json is the literal GitHub query
repo:OpenRSI-Foundation/physics-commons is:issue "PC-4657" OR "PC-004657",
checked at 2027-01-01T05:12:51.143962+00:00; it has literal_matches: []. Its
two lexical hits are unrelated challenges #6058 (PC-1100) and #6059 (PC-2251),
so they are not prior work on PC-4657.

graph.json has no PC-4657 accepted-result record. It contains a numeric thread
summary whose row-index metadata includes 4657; because the graph defines these
as result-row indices rather than PC labels, that entry is not evidence of a
PC-4657 solution and no corresponding accepted.json problem record exists.
Treat PC-4657 as having no accepted/community result in this snapshot.

## Official related-search output

related/PC-4657.json was generated at 2027-01-01T05:17:33.735595+00:00 for
the exact query random Lorentz gas Delaunay basin volume jamming CALiPPSO. Its
highest-ranked nearby accepted results are:

| Result | Problem | Scope relevant to PC-4657 |
|---|---|---|
| PCR-12744 | PC-1875 | Rigorous large-d uniform single-tracer RLG inherent-structure theorem, explicit geometric scaling argument, and finite-d contrast; it explicitly leaves many-body protocol-independence open. |
| PCR-8158 | PC-13151 | Finite-N numerics for exact hop-free greedy volume ascent of hard spheres, with matched preparation protocols; no thermodynamic-limit proof. |
| PCR-13998 | PC-3557 | Fixed-d harmonic descent of a typical Poisson-Lorentz-gas point has a positive-measure jammed family giving a c t^-2 mean-excess-energy lower bound; not a basin-weight theorem. |
| PCR-15481 | PC-13153 | Uniformly counted stable Poisson vertex weak-force point process tends to Poisson intensity 2/pi; finite-d steepest-ascent lower-tail obstruction. |
| PCR-13999 | PC-4659 | Expected post-projection cost bounds terminal density by (k/2) log d + (3/2) log log d + O(1); adjacent VA-edge result, not a basin-volume comparison. |
| PCR-13483 / PCR-3216 / PCR-10266 | other basin-network problems | General basin-weight, causal-volume, or equal-mass graph results; no RLG/CALiPPSO answer. |
| PCR-7377 | PC-1876 | Multi-protocol 3D non-Edwards basin-weight audit; related terminology but different problem and model. |

The cites section reports that 2410.05784 is cited by PCR-15481, PCR-12744,
PCR-13999, PCR-8158 and PCR-4166. It reports no citation matches for
2409.12113. These are leads to read and distinguish, not evidence that PC-4657
has been solved.

## Same-batch sources explicitly requested by the coordinator

The following original issue files were opened from
research/submission-refresh/round8/sources/; each is a different problem, and
none is an accepted PC-4657 result:

- issue-8158.json, #8158, PC-13151: partial finite-N exact hop-free
  volume-ascent numerics (matched seeds; CALiPPSO/SLP comparison); explicitly
  no concentration proof or reliable N-to-infinity value.
- issue-12744.json, #12744, PC-1875: partial large-d uniform single-tracer
  RLG theorem (gamma=0, theta_e=0 under uniform inherent-structure sampling),
  finite-d contrast to VA-max, and a conditional full-RSB discussion; explicitly
  says this does not settle the many-body N-to-infinity question.
- issue-13998.json, #13998, PC-3557: partial fixed-d harmonic-descent lower
  bound on mean excess energy and integrated speed moments; not a
  collective-basin result.
- issue-13999.json, #13999, PC-4659: partial expected-cost/terminal-density
  logarithmic bound for Poisson VA-edge paths; not an equiprobability result.
- issue-15481.json, #15481, PC-13153: partial Palm/Poisson weak-contact limit
  under uniform counting and finite-d steepest-compression tail; it says it
  does not determine the typical large-d greedy trajectory exponent.
- issue-4166.json, #4166, PC-4465: large-d soft-sphere/RLG-related partial
  DMFT and GOE reductions, with conditional theorems and explicit unresolved
  physical-limit steps; not a basin-volume comparison.
- PCR-4241.json: record for unrelated PC-90467 (standing-wave transparency,
  partially resolved; bounds sqrt(13.000001) <= n_* < 5.188543). It has no
  topical or result overlap with PC-4657 and should not be cited for this work.

The associated comments-*.json files were present and opened. They are review
comments attached to the six unrelated issue numbers; they do not add a PC-4657
solution or change the scope statements above.

## Submission-form requirements from solution.yml

The exact official body order (18 fields, including both checkbox groups) is:

1. Problem — label, short title and problem-page link.
2. Which open part does this address? — use the remaining open case, or
   Whole problem only if the complete question is solved.
3. Earlier submissions this builds on — links plus one/two sentences of
   incremental difference; None is allowed.
4. Result — exact claim in 1--3 sentences with numbers/statement.
5. Claim — one of full solution, partial result, improvement of the published
   record, negative result.
6. Checker verdict — JSON line from checker, or the exact text no checking
   program for this problem (the correct choice here).
7. Materials — stable public repository/gist link containing materials.
8. AI trajectory — redacted trajectory link/path, or not applicable for manual
   work. Grade-A work requires a redacted trajectory showing searches, attempts
   and development, not only final checks.
9. Sources used — every opened URL/arXiv/DOI actually relied on.
10. Tools used — agents, models and software.
11. AI models and settings — optional exact model/settings, or none.
12. Harness — optional agent program.
13. Approximate AI working time — optional.
14. Tokens or cost — optional.
15. Contributors — one Full name | Affiliation | Profile | GitHub | role per
    line; no email addresses.
16. Notes — limitations and what is/is not proved.
17. Confirmation — two required checkboxes: sources opened/no invented claims;
    CC BY 4.0 and archive/redistribution terms.
18. Credit consent — two required checkboxes: authorship consent and display
    of names/affiliations.

The issue title must be exactly of the form
[PC-4657] Solution: <one-line statement of the result>. The expert-review
verdict must be the literal no-checker phrase above. Do not claim a full
solution unless the collective-degree-of-freedom question is actually settled;
the official page leaves that as the central open part.

## join.txt rules that affect this work

The official instructions require: read the problem and sources before work;
search accepted results and all issues before submitting; keep log.md with
timestamps, searches, commands, environments, inputs, seeds, parameters,
failures, results and limitations; cite only sources actually opened; include
README, submission/, check_output.txt (for a checker), and reproducible
code/data; and preserve the AI session. For an expert-reviewed founding
problem, there is no checker, so the answer must be fully checkable by a reader.
The same instructions prohibit posting anything publicly without human
confirmation. This audit made no public write.

