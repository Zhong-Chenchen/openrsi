# PC-91696 · Rigidity from two bases and two rays

[Submission summary](issue.md) · [Research log](log.md) · [Reproduction output](check_output.txt) · [Research trajectory](trace/) · [File hashes](SHA256SUMS)

If a complete eleven-dimensional MUB family contains two standard bases and two rays from any one other standard basis in the same alignment, its entire completion is standard. An intermediate result classifies **every single ray** unbiased to three standard bases. Exactly 99 rays qualify. A further consequence allows quantified phase errors in the matched Fourier matrix and the two designated rays.

Read [the rank argument and proof](submission/rigidity.md) first, followed by [the phase estimate](submission/solution.md). The earlier nine-basis completion theorem is an input in the final exceptional case of the cubic argument. The new bidegree-(4,3) certificate forces a whole third basis from only two rays. The general classification of complete families with an arbitrary intersection with the standard family remains open.

## Reproduce

From this directory, use Python 3, a C++17 compiler, and assertions enabled. The five calculation outputs, in order, form [check_output.txt](check_output.txt).

```sh
mkdir -p scratch
python3 -I -B submission/verify.py
g++ -std=c++17 -O3 -Wall -Wextra submission/blocks.cpp -o scratch/blocks
scratch/blocks 23 3 121
scratch/blocks 89 3 121
g++ -std=c++17 -O3 -Wall -Wextra submission/holes.cpp -o scratch/holes
scratch/holes 89 4 3 2
scratch/holes 67 4 3 2
```

The two cubic runs check 121 blocks each, including 60 specified rank-675 matrices. The last two runs prove the same full-rank assertion twice, using roots 2 modulo 89 and 9 modulo 67. A single successful prime per lemma suffices. The field-23 deficiency in the two-hole run is recorded in [history](history/).

The independent [cubic review](cubic-review/review.md) uses a separate implementation of the 60 essential ranks. It refers to the original exploratory version of the total-dimension test, archived under history. Run from here with

```sh
g++ -O3 -std=c++17 cubic-review/independent.cpp -o scratch/independent
scratch/independent
```

All inputs are generated. See [sources and data](submission/sources.md), [research log](log.md) and [Submission summary](issue.md). Expert mathematical review is required. The project supplies its own reproducible certificates.

A second [independent implementation](holes-review/README.md) of the two-zero-coordinate calculation encodes exponent vectors, permutes the row and column order, and also obtains full rank modulo 89. From this directory run

```sh
g++ -O3 -std=c++17 holes-review/independent.cpp -o scratch/holes-independent
scratch/holes-independent
```

The deterministic output is the line starting with field= in [the full timed log](holes-review/run.log). Progress and machine-dependent resource use are listed separately in the same log.

## Comparison with the January 1 public submission

Qingyun Qian's [#18671](https://github.com/OpenRSI-Foundation/physics-commons/issues/18671) also states the classification of 99 rays for a full standard triple. It uses a dimension-99 quotient at bidegree (4,3). Our cubic calculation proves that intermediate result by using 60 particular blocks followed by the nine-basis transversal theorem. The new intersection criterion needs only **two rays** from the third basis. Its weight-zero matrix has the two designated coordinates deleted and imposes just the two remaining unbiasedness conditions. The two proofs using bidegree (4,3) thus test different systems of equations.
