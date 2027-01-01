# PC-91465: rank-three noise with sharp uniform dipole compensation

Partial theorem: all states, all N>t≥7, and all times s≥0 satisfy fidelity-based anticoherence monotonicity under exp(s[(C_{N,3}−I)+λ(C_{N,1}−I)]) when λ≥51/154. The value is sharp for the existence of a CPTP-intertwined local semigroup, not necessarily for physical fidelity monotonicity. We also show a local positivity sign criterion for t≥12.

See PROOF.md for definitions, proof, limits and attribution. The known general interpolation formula is credited to the original companion note, and prior rank-two results to #15469.

Python 3, standard library only:
```
python verify.py
```
Expected output: 15067 51/154 (8, 7). This checks exact arithmetic of the multipliers; the proof handles all N analytically. No official checker exists. log.md records actual technical work and is not a raw AI session export.
