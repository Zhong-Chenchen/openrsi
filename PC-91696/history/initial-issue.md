# [PC-91696] Solution: explicit phase-coordinate neighborhood of the standard family

Problem: PC-91696, uniqueness of complete MUB sets in dimension eleven (https://openrsi.foundation/openrsi-physics/commons/p/PC-091696/).

Result: After a common alignment and dephasing, a family is standard if the Fourier transition phase matrix has Frobenius norm below 1/122 and 77 designated rays in seven further bases have zero-mean phase vectors with Euclidean norm below 1/11. The three remaining bases are unrestricted. The proof uses explicit estimates and the existing unique-completion theorem.

Which open part does this address?: An explicit local neighborhood of the standard family. It leaves global uniqueness open.

Earlier submissions this builds on: None for PC-91696 in the 2027-01-01 17:17 UTC snapshot. The proof uses Nietert–Szilágyi–Weiner's published unique-completion theorem. Neighboring records PCR-9488, PCR-3427, PCR-3521 and PCR-4057 treat different questions.

Claim: partial result.

Checker verdict: no checking program for this problem. The local script performs supporting checks and is not an official checker.

Materials: local draft, fixed public link to be determined only if the contributor chooses to publish.

Sources used: https://arxiv.org/abs/2612.23626 ; https://arxiv.org/abs/1004.3348 ; https://arxiv.org/abs/1907.02469 ; https://arxiv.org/abs/2410.23997 ; https://github.com/OpenRSI-Foundation/physics-commons/issues/17953

Tools used: OpenAI Codex, GPT-6.3 Astra for initial task planning and GPT-6.1 Terra for research, derivation, code and drafting. Python 3 standard library.

AI trajectory: Session retained locally; no redacted trajectory prepared.

Contributors:
Chen Zhong | Wuhan University | | | solver

Notes: This is a local, explicit sufficient condition in phase coordinates and is not an operator-norm isolation radius. Prime Fourier isolation and unique completion were already known. Novelty of the precise constants has not been established by an exhaustive literature search.

Confirmation:
- [ ] The statement is written in my own words (or quotes are marked and attributed), and every source is real.
- [ ] I agree that the text of this issue is published under CC BY 4.0. OpenRSI Foundation may archive and redistribute the linked materials at the pinned version, under their own license if they carry one, otherwise text and data under CC BY 4.0 and code under Apache-2.0.

Credit consent:
- [ ] I agree to be credited as an author on OpenRSI-Physics follow-up papers according to contribution (each listed contributor has agreed).
- [ ] The website may show contributors' names and affiliations.
