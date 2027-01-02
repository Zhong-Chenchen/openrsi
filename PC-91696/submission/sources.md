# Sources and data

- Yang, Liu, Li, Deng, *Uniqueness of complete sets of mutually unbiased bases in dimension seven*, arXiv:2612.23626, version 2, section 8 identifies dimension 11 as the next prime case: https://arxiv.org/abs/2612.23626
- Durt, Englert, Bengtsson, Życzkowski, *On mutually unbiased bases*, arXiv:1004.3348, §5.3 discusses zero defect of prime Fourier matrices: https://arxiv.org/abs/1004.3348
- Nietert, Szilágyi, Weiner, *Rigidity and a common framework for mutually unbiased bases and k-nets*, arXiv:1907.02469, Theorem 1 and Corollary 1 prove unique completion when at most √d bases are missing: https://arxiv.org/abs/1907.02469
- McNulty and Weigert, *Mutually unbiased bases in composite dimensions*, arXiv:2410.23997, appendix B reviews defect and isolation: https://arxiv.org/abs/2410.23997
- Accepted proposal #17953 gives PC-91696 and the equivalence relation: https://github.com/OpenRSI-Foundation/physics-commons/issues/17953
- Read neighboring accepted records PCR-9488, PCR-3427, PCR-3521, PCR-4057. They address product MUB extension, global Weyl–Heisenberg sets in composite dimensions, approximate designs, and tensor-product extension, respectively. They are context rather than ingredients of the proof.

All counts and test arrays are generated in memory by verify.py. There are no external datasets or input files. The exact finite-field diagnostic uses the primitive 11th root 2 in F₂₃. The seeded floating-point diagnostics use Python's built-in complex arithmetic and seed 91696. Output can vary slightly across platforms because of floating-point library implementations.

The two elimination programs generate their entire matrices by enumerating sorted monomials and modular coefficients. blocks.cpp uses the number of supplied bases and the number of weight/translation blocks as its last two arguments. holes.cpp uses the two degrees and the number of deleted initial indices. The calculation needs only the generated integer data. See rigidity.md for the coefficient rules, rank lifting and support enumeration. history/ preserves the unsuccessful calculations and superseded source. Independent checks use the same mathematical problem with separately constructed matrices.
