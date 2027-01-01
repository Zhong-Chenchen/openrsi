# PC-12792 literature and submission deduplication audit

Audit time: 2027-01-01T18:56:03+08:00 (UTC+08). This report records an independent read of the coordinator snapshot and the local primary-source copies. The snapshot was created at 2027-01-01T08:27:50Z; its request log records successful HTTP 200 retrieval of the official page, join.txt, and arXiv:2308.01403 (the source PDF request has SHA-256 86e3a752e5053a5cf43ddc704bdbaeeeca3d620058acfa2dee4701b922e286ea). No public post, push, or contact was made.

## Files and commands actually opened

I read the following files from the supplied snapshot (paths below are relative to the snapshot root):

* join.txt (the instructions fetched from https://openrsi.foundation/openrsi-physics/join.txt);
* pc-12792.html (the problem page fetched from https://openrsi.foundation/openrsi-physics/commons/p/PC-012792/);
* founding.json, accepted.json, graph.json, review.json, issues-12792.json, and solution.yml;
* related/PC-12792.json and the required neighbouring reverse-search files related/PC-7410.json, related/PC-7588.json, related/PC-7589.json, related/PC-7600.json, and related/PC-14240.json;
* sources/requests.jsonl, sources/2308.01403.txt, sources/2308.01403.pdf, and sources/garching.html.

The main read commands were cat join.txt; a Python json.load scan of all listed JSON files; rg searches for SN 1987A, late, Kamiokande, Baksan, IMB, background, fallback, phase transition, cooling, and likelihood in 2308.01403.txt; sed reads of lines 1016–1278, 1278–1665, 1655–1910, 1910–2300, and 2305–2850; and sha256sum over the relevant files. The extracted source text was opened through the end of Sec. VIII and Appendix A (including detector tables, clocks, efficiencies, low-energy backgrounds, and event lists), not only through the abstract. The source PDF and extracted text hashes are respectively 86e3a752e5053a5cf43ddc704bdbaeeeca3d620058acfa2dee4701b922e286ea and 047d526646655431baef6a881b1f95c67dad2534c1e2bd276940cbe5b8288d04.

## Official problem and baseline scope

The page states the unresolved target precisely: explain (or constrain the origin of) the three Kamiokande-II candidates at 9.2, 10.4, and 12.4 s and the two Baksan candidates at 7.7 and 9.1 s, while respecting the early bursts, the shorter IMB signal, detector backgrounds, and clock uncertainties. It explicitly lists slow PNS cooling, fallback accretion, and a late dense-matter phase transition as possibilities; it labels the problem partly solved, expert review, and gives the entry point as a combined Kamiokande/IMB/Baksan fit with backgrounds.

The source paper actually opened, arXiv:2308.01403 (Phys. Rev. D 108, 083040, 2023), is a baseline study rather than a solution of that open question. Its Sections III–V and Appendices A/C establish the following facts relevant to overlap: the event tables and detector response are explicit; IMB has 8 events at 0–5.6 s, high threshold, negligible low-energy background, and a large trigger-efficiency uncertainty; Kam-II has 9 early events, then events 10–12 at 9.219, 10.433, and 12.439 s plus a 7.3 s gap, a nominal low-energy background rate 0.187 Hz, and a digitized trigger efficiency; BUST has events at 0, 0.435, 1.710, 7.687, and 9.099 s after its own uncertain clock, with a broad background rate 0.034–0.0345 Hz and no clean energy separation; and LSD contributes a contemporaneous non-observation constraint. The paper models detector backgrounds rather than censoring individual events, maximizes over IMB efficiency nuisance parameters, and allows an independent time offset for Kam-II and BUST because their absolute clocks are uncertain.

The same paper finds that its 1D convective PNS models generally give 5–8 s signal durations and cannot naturally produce the late groups. It quantifies late-count background probabilities (for example, two extra BUST events in 13 s have probability about 6.2%, or 1.7% restricted to 7–13 s under the stated assumptions; three Kam-II events above the Nhit threshold have quoted probabilities down to 0.03% depending on the window and threshold), but explicitly says that a combination of background and signal fluctuations cannot be excluded and that fallback or a phase transition remain speculative. Its fallback late-burst exercise is a Maxwell–Boltzmann fit to late events, not a joint non-homogeneous Poisson fit with clock offsets, energy smearing, threshold/dead-time treatment, and a calibrated scan over the late-time start. Therefore a new analysis may build on this paper only by adding a genuinely joint, selection-aware likelihood and a calibrated common late-time constraint; calling the 2023 model comparison itself a new result would repeat the baseline.

The supplied garching.html source was opened to verify the paper's stated model-data availability (model signals are available from the Garching Core-Collapse Supernova Archive). No author contact or data request was made.

## Search for prior Physics Commons material

* review.json has PC-12792 status free, partly solved, with zero accepted results, zero record entries, zero threads, and zero issue matches at 2027-01-01T08:27:53.189755+00:00.
* accepted.json was searched over all 11,485 accepted solutions for exact problem labels PC-12792 and PC-012792; the count is 0.
* issues-12792.json contains one GitHub search hit, issue #13096, but its title is [PC-2253] Partial result: Causal non-identifiability, ...; its body addresses a glass-transition problem and never addresses SN 1987A. It is a search false positive caused by the broad number term, not a prior submission to PC-12792.
* graph.json has no textual PC-12792 identifier in its raw edge/thread map (the map stores numeric row indices); review.json is the authoritative zero-record result for this snapshot.

The reverse-search file related/PC-12792.json was opened in full. Its query is SN 1987A Kamiokande Baksan late neutrino events cooling accretion likelihood IMB, and it returns 12 ranked results plus a cites map containing only 2308.01403 with an empty result list. The top result is PCR-11666 for PC-1514 (neutron–antineutron searches); although its title mentions Kamiokande and IMB, it concerns baryon-number violation search combinations and contains no SN 1987A late-event likelihood. The next plausibly nearby item is PCR-8190 for PC-12791 (failed-supernova collapse time), which concerns EOS/progenitor collapse tracks and not the 1987A event list or detector backgrounds. The remaining ranked items are unrelated dark energy, compact-object, or other neutrino topics. No ranked result claims the joint late-event origin.

For completeness, I opened all required neighbouring reverse-search files. Their queries and nearest results are substantively disjoint:

| File | Topic returned by the official query | Overlap with PC-12792 |
|---|---|---|
| related/PC-7410.json | starling flocks, mutual diffusion, local equilibrium, finite-size scaling | none (active-matter/statistical dynamics) |
| related/PC-7588.json | Pantheon+ intercept and supernova host-selection bias | none (Type-Ia distance ladder, no neutrino events) |
| related/PC-7589.json | Pantheon host-environment density and Hubble bias | none (large-scale-structure/SN-Ia redshift reconstruction) |
| related/PC-7600.json | angular versus 3D BAO discrepancy | none (BAO distance systematics) |
| related/PC-14240.json | solar-flare QPP period/amplitude correlations | none (solar time series) |

The required adjacent problem pages were also opened. PC-12791 is a failed-SN collapse-time model, PC-7588/7589/7600 are cosmology systematics, PC-14240 is solar-flare QPPs, PC-7410 is active-matter dynamics, and the other neighbour pages in the snapshot are atomic spectroscopy, four-sphere scattering, and random-Lorentz-gas jamming. None has a claim about the SN 1987A late-event origin or a detector-level joint likelihood.

## Accepted-material keyword audit

A second full-text search of accepted.json for SN 1987, 1987A, Kamiokande, Baksan, fallback neutrino, and proto-neutron found only contextually unrelated accepted material: a proton-decay/neutron–antineutron combination (PC-150/PC-1514), a Diósi–Penrose gamma-ray constraint using neutrino-detector data (PC-3659), a relic-decay/CMB paper that mentions SN1987A only as a generic bound (PC-121), and several broad PNS/neutrino-transport or quark-nucleation problems (PC-4781, PC-73, PC-4625, PC-4776). None fits the event times and energies from Kam-II/BUST jointly with IMB, and none supplies a prior accepted result for the open question. Detector names occurring in the neutron–antineutron result are not a substantive overlap: that work combines nucleon-oscillation searches over years of data, whereas this problem concerns a seconds-long 1987 supernova burst and non-homogeneous signal/background rates.

## Deduplication conclusion

There is no accepted or in-review Physics Commons result that claims the PC-12792 target, and no neighbouring problem materially overlaps it. The only directly relevant opened literature is arXiv:2308.01403, which should be cited as the baseline and credited for its event tables, detector efficiencies/background curves, independent Kam-II/BUST clock offsets, and the qualitative conclusion that late counts are difficult for the tested PNS models. A contribution is genuinely incremental only if it adds a joint marked non-homogeneous-Poisson treatment (including detector-specific energy response/background, IMB threshold and efficiency nuisance, dead time, clock offsets, and a pre-registered/scanned late-window calibration) and reports a common late-time flux/background constraint with explicit identifiability limits. It must not present the paper's existing late-event probabilities, 1D model durations, or speculative fallback/phase-transition discussion as new.
