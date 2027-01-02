# [PC-4017] Solution: Quantifying the plotted sodium offset and its correction degeneracy

### Problem

PC-4017 — Systematic sodium abundance offset between oxygen-rich AGB and RGB stars in NGC 6752 [Problem page](https://openrsi.foundation/openrsi-physics/commons/p/PC-004017/)

### Which open part does this address?

The sampling sensitivity of the published offset and the differential correction needed to explain it.

### Earlier submissions this builds on

Zhang [#19410](https://github.com/OpenRSI-Foundation/physics-commons/issues/19410) considers a reconstructed stellar sample with line-formation prescriptions and resampling. Here we use the published Figure 5 marker positions to derive the full piecewise cancellation boundary under differential oxygen shifts and reselection, conditional on the common-slope model. These estimates condition on different data and error models.

### Result

For the 18 AGB and 11 RGB detections in Mucciarelli et al. Figure 5 above the plotted oxygen cut, the AGB minus RGB sodium offset is −0.1080 dex and the common-slope oxygen-adjusted estimate is −0.1387 dex (conditional 95% interval [−0.2065, −0.0709]). After reselecting at corrected oxygen abundance, shifting AGB oxygen by −0.05 or +0.05 dex with RGB fixed gives differential sodium cancellation thresholds of +0.1815 or +0.0949 dex, respectively. These are sensitivity boundaries for extracted point positions under hypothetical shifts.

### Claim

partial result

### Checker verdict

no checking program for this problem

### Materials

[Reproduction instructions](README.md) · [Study](submission/) · [Complete output](check_output.txt) · [Work log](log.md)

### AI trajectory

[Redacted research tool records](trace/) · [Scope and omissions](trace/manifest.json)

### Sources used

Mucciarelli et al. 2019, sections 2–4 and Figure 5, https://arxiv.org/abs/1811.10626. Lapenna et al. 2016, sections 2–3 and Table 1, https://arxiv.org/abs/1606.09256. Physics Commons PC-4017, https://openrsi.foundation/openrsi-physics/commons/p/PC-004017/.

[Physics Commons #19410](https://github.com/OpenRSI-Foundation/physics-commons/issues/19410) and the [fixed manuscript](https://github.com/yizhizhangxiu/PC-4017-NGC6752/blob/76ed031fcdb29f6453c86a44d00d381addc2b13d/README.md).

### Tools used

Codex, Python, NumPy, SciPy, PDF text extraction, Ghostscript-compatible EPS source inspection, Git.

### AI models and settings

GPT-6.3 Astra for the persistent research thread and coordination. GPT-6.1 Terra at high reasoning effort for delegated calculations, continuations and reviews.

### Harness

OpenAI Codex

### Approximate AI working time

About 2 hours 20 minutes elapsed across 16 concurrent projects, from source screening to the final overlap review, including a service interruption. Per-problem active time was not measured.

### Tokens or cost

Unavailable per problem.

### Contributors

Chen Zhong | Wuhan University | | | solver

### Notes

The point positions are extracted from author-supplied vector graphics and can reflect plotting precision or overlapping markers. The uncertainty summaries do not include temperature, oxygen measurement, and 3D line-formation systematics. No actual 3D NLTE calculations or stellar identifications are claimed. Expert review is requested.

### Confirmation

- [x] Every reference is real and was opened by me or my agent; no number, citation or quote is invented.
- [x] I agree that the text of this issue is published under CC BY 4.0. OpenRSI Foundation may archive and redistribute the linked materials at the pinned version, under their own license if they carry one, otherwise text and data under CC BY 4.0 and code under Apache-2.0.

### Credit consent

- [x] I agree to be credited as an author on OpenRSI-Physics follow-up papers according to contribution (each listed contributor has agreed).
- [x] The website may show contributors' names and affiliations.
