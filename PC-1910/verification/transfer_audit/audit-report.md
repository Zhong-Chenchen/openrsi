# Independent audit of the PC-1910 transfer intervention

Audit inputs were read from the temporary stage under ../research/verification/PC-1910-transfer. No stage code, root README, issue-followup or root log was modified. The independent implementation is verification/transfer_audit/verify_transfer.py. It reads the original CSR feature caches, the actual OQ/MP training indices, the saved network weights and the stage interaction archives.

The support reconstruction is independent of intervene.py. For every raw CSR site it removes exact zero entries, identifies the central one-hot and the set of nonzero radial species, then enumerates every subset of that set. Training support is rebuilt from the first 20,000 or 55,000 training rows. The empty subset is explicitly allowed for every center, matching the declared intervention rule. The OQ support has 55,480 and 129,167 observed motifs, with 84,108 and 163,800 allowed subsets at 20k and 55k. MP has 34,534 and 67,323 observed motifs, with 47,038 and 84,842 allowed subsets. All packed cover flags agree with this independent reconstruction. Full OQ and MP support audits report zero mismatches. The fixed CSR support checks also report zero mismatches for both databases.

The fixed panels contain 95 low and 63 high OQ structures, and 87 low and 67 high MP structures. The independent CSR replay evaluates all six graph seeds at both sizes on those 158 and 154 structures. OQ raw predictions differ from the saved network prediction field by at most 5.38e-7 eV/atom and the six interaction outputs differ from the staged interaction archive by at most 4.89e-15. MP full-panel CSR replay covers all 3,265 structures, all six seeds and both sizes. Its raw prediction difference is at most 1.99e-6 eV/atom and its interaction difference is at most 4.66e-15. The fixed MP replay has raw difference at most 1.16e-6 and interaction difference at most 2.72e-15. Exposure and unseen counts agree exactly.

The stage direct.py implementation is a second independent dense-mask check. Its preserved direct.log reports PASS for 3,864 model-structure cases over the 332 OQ, MP and U5 fixed structures, with maximum direct-mask differences below 4.56e-15. It uses packed interaction archives rather than raw CSR, so it validates the Boolean-lattice and network output arithmetic independently while the CSR replay validates extraction and support mapping.

All 12,374 OQ and 3,265 MP rows in interaction/structures.csv match the independent ensemble values after averaging the six seed outputs along axis zero. Every fixed interaction result row in interaction/results.csv matches the independent aggregate. The high-side primary values at both sizes are

The formula-level gap summaries in interaction/gaps.csv also match after rebuilding every fixed low-high Cartesian product, averaging within each formula, sorting OQ formulas by their human-readable element-symbol string as the staged panels code does, and repeating the 3,999-draw seed-191057 formula bootstrap. gap-check-OQ.csv and gap-check-MP.csv both have zero mismatch rows.

| panel | structures | baseline hits | order4 hits | pooled scalar bound | independent-term bound |
|---|---:|---:|---:|---:|---:|
| OQ | 63 | 49 | 46 | 40 | 36 |
| MP | 67 | 35 | 24 | 14 | 13 |

The independent-term numbers 36 and 13 are therefore reproducible from the saved coefficients and the fixed high panels. They use edited error plus the sum of absolute removed site coefficients. This is a sufficient worst-case bound when each removed term can receive an independent sign. The pooled scalar condition uses edited error plus the absolute pooled removed component. It is exact for a per-crystal scalar in [-1, 1] and remains sufficient if one common scalar is required across the entire panel. Calling it exact for one globally shared scalar would be stronger than the calculation supports because a common scalar can exploit cancellations across different crystals.

The order4 truncation keeps Boolean coefficients with at most three noncentral species, which is central plus at most four total species. The training logs report a maximum training motif size of four total species. The seen truncation keeps subsets whose central species and noncentral species co-occurrence occurred in the training motifs. It does not require the radial magnitudes or the full nonlinear feature vector to have been observed. This distinction should remain explicit in any claim about chemical support.

The first direct invocation of the temporary OQ pack code in this audit used the pre-fix sparse advanced indexing and failed at m=1. The failure is preserved in stage-intervene-oq.log and the original erroneous support table is preserved as support-OQ-index-bug.csv. The temporary stage now contains the corrected extraction code and the locked interaction archives. The audit's own first m-group implementation also had a site-index grouping bug. Its mismatched table is preserved as support-OQ-index-bug.csv. The corrected implementation stores explicit global site-index lists for every motif size. A later intermediate forward version omitted the first SiLU and applied the wrong output operation. Its failed raw replay is preserved as replay-OQ-failed-forward.csv with raw deltas from 3.40 to 5.96. No failed output is used in the passing results.

The OQ composition weights are available in the stage and the independent dense composition replay checks all 12 OQ composition weights. The largest prediction difference is 9.41e-7 eV/atom. The transfer stage has no six-seed MP composition weight set. The root cache contains an older three-seed M5 composition set, but it is outside the 42-file transfer lock and was not substituted for a missing transfer artifact. Any article claim about a new six-seed MP composition intervention therefore needs the missing weight files or a clear scope restriction.

The audit does not recalculate crystal neighbors from fractional coordinates. It validates the raw CSR matrices and the saved graph weights that already encode the neighborhood inputs. The direct.py check validates the packed interaction inputs. A separate geometry reconstruction would be needed to certify the upstream graph construction itself.

Reproduction commands from PC-1910 are

    OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B verification/transfer_audit/fixed_csr_replay.py OQ
    OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B verification/transfer_audit/fixed_csr_replay.py MP
    python3 -B verification/transfer_audit/postprocess_transfer.py OQ
    python3 -B verification/transfer_audit/postprocess_transfer.py MP

The full MP CSR replay is recorded in replay-MP.csv. The OQ fixed CSR replay is recorded in fixed-csr-replay-OQ.csv. The staged direct.py output is copied to staging-direct.log with input hashes in input-hashes.txt. All audit failures, corrections and scope decisions are recorded in log.md.

After the stage is copied into the repository, the same scripts accept the archived location with --stage verification/transfer. The temporary-stage form used here was --stage ../research/verification/PC-1910-transfer.
