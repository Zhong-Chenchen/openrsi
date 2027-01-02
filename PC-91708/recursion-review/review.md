# Independent review of the excursion computation

## Result

The seven-block prefix calculation and its finite-cover certificate check out for
the stated parameters. The independently obtained upper bound is

`846615802667979955241734662447074297/19487171000000000000000000000000000000`

which is approximately `0.043444777216148`, strictly below `f = 0.044`.
The prefix enumeration has 669 terminal branches and 129309 frontier branches.
Subject to the contour and cell-weight facts stated in the pinned submission,
the strict inequality supports the recursive excursion estimate and the stated
percolation conclusion at epsilon `47/50 = 0.94`. No error was found in the
prefix rejection rules or finite-cover calculation.

## Geometry and normalization

Orient the parent sides east and west, with vertices `(-1,0)`, `(0,0)`,
`(0,1)`, and `(-1,1)`. The doubled parent-cell center is `(-1,1)`. A block
whose first edge starts at `(x,y)` in direction `(dx,dy)` has doubled cell
center `(2x+dx-dy, 2y+dx+dy)`. This is the left-hand incident cell. The
independent enumeration uses this integer formula and rejects repeated cell
centers in the parent word.

The replacement of a paired cell and its excursion by its three sides preserves
the end directions, displacement and total turning. The connecting side joins
two consecutive lattice vertices already on the simple circuit, so its interior
contains no other lattice vertex. Its endpoints already have their two circuit
edges, which prevents another portion of the circuit from using this connecting
edge or visiting either endpoint. Recursively replacing disjoint or nested
excursions therefore preserves the simple-path property needed by the prefix
test. The two genuine parent edges provide the three previsited vertices and
the preoccupied parent cell used by the program. The terminal vertex `(0,1)`
is intentionally left available until it is first reached.

The positive orientation of the excursion closed by the downward side gives
turn count four for the closed curve. Its two new junction turns contribute
two more quarter turns than the two original separators, so the excursion
itself has signed turn count two. Thus an actual completed excursion must
reach `(0,1)` with the outgoing second-parent-side direction west, represented
by exact unwrapped turn sum `2`. If `(0,1)` is reached at an earlier internal
edge of a proposed block, simplicity precludes continuing and returning to it.
Accordingly the enumeration stops at its first visit. The exceptional
straight/straight one-block excursion is counted separately with weight `B2`.
For every other excursion the endpoint condition `g+b>0` is applied at the
last separator. The local exclusion `j=2, a=b=0` is applied in the prefix and
again in the finite-cover tail.

Each block followed by a separator has tilted weight `B[j]*z**(j-b)`.
The first separator contributes `z**(-g)`. Since every actual excursion has
total signed turn two, division by `z**2` removes the tilt. On the frontier,
the remaining tail is allowed to intersect itself and the prefix, revisit cells,
and reach congruent rather than exact endpoint states. All transition weights
are nonnegative, so these relaxations give an upper bound. The reward is
available at the frontier state itself, which includes excursions ending
exactly after seven blocks. Prefix terminal branches are instead counted
immediately and never also enter the frontier.

The strict bound survives a sufficiently small increase from cell weight
`lambda=1` because the finite prefix is a finite polynomial in lambda and
the tail resolvent remains finite and continuous near one under the strict
contraction certificate. The separately counted exceptional term is
`lambda*B2`. Induction over nesting depth and monotone convergence then give
the uniform excursion estimate used for the root circuit sum.

## Integer checks

Run from the repository root with

```sh
env OPENBLAS_NUM_THREADS=1 python3 -B PC-91708/recursion-review/independent_check.py
```

The independent program imports the submitted code only to construct its two
supersolution arrays. It then checks every finite-cover state and every
transition using independent Cartesian coordinate calculations and Python
integers. The smallest contraction gap is `3186210` and the two smallest
supersolution gaps are `735320` and `362747`. Its separate stack enumeration
uses immutable sets of integer coordinate pairs, Python integer products, and
an independently derived common denominator. Its counts and exact bound match
the recorded submitted output. Full output is in `independent_check_output.txt`.

The submitted NumPy accumulation checks an upper bound before multiplying or
adding nonnegative `int64` terms. The observed values are well inside that
bound. The independent check additionally evaluates the final certificate with
unbounded Python integers, including the normalization and endpoint reward.

## Scope

This review checks the stated recursive contour argument, the seven-block
prefix, and the finite certificate. It relies on the pinned submission's
model-specific cell-weight table and its exterior-contour construction. It
does not constitute a separate derivation of the underlying stick model or
an independent review of the cited papers.
