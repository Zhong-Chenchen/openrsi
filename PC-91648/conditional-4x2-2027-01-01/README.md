# PC-91648: 4×2 conditional corner-block comparison

Partial result: in the exponential directed polymer, all 14 deviations inside a four-east/two-north corner block are strictly worse than the corner on arbitrary rectangles M≥5,N≥3 conditional on almost every fixed exterior. See PROOF.md for exact scope and attribution to Titov's prior positive-kernel method (#17791). All 4,709,473 exact reduced comparisons independently pass.

## Reproduce
Node.js v24.24.0 (BigInt, no packages):
```
node verify.js 4 2 plain
node verify-mask.js
```
Compare with output-4x2.json and output-mask.json. No official checking program exists. log.md records the actual public technical work; it is not a raw AI session export.
