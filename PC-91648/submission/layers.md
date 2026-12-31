# A memory-reduced certificate on successive area layers

The second C++ implementation [layered.cpp](../layered.cpp) uses the same marked-growth probabilities as the main proof, with a different indexing and storage method. It retains the adaptive upper bound at each possible mark. For the lower bound on the east-first corner and the upper bound on paths which must still deviate from that corner, it only needs one mark per nonterminal shape.

## Why a single boundary mark suffices

A shape is a down-set of completed vertices. **Condition on the already followed prefix of the prescribed corner having survived:** its next path vertex is an eligible mark. If the bottom row is unfinished, that mark is the next vertex on the bottom row and therefore the bottommost eligible vertex. If the bottom row is full, the mark lies in the last column at the first unfinished row; its eligibility implies all vertices to its left in that row have been completed, and every row below is full. Again it is the bottommost eligible vertex.

The survival condition is necessary. For instance, on a $3\times3$ vertex board the shape consisting of the whole bottom row and nothing else has its first unfinished corner vertex at $(2,1)$, which is not eligible; its bottommost eligible vertex is $(0,1)$. In a live corner computation this shape cannot be reached with that corner mark: when $(2,0)$ fires, $(2,1)$ was not newly unlocked, so the corner contribution is zero. The table may nevertheless contain a boundary value for this shape, but it is never read as a surviving corner continuation. The same induction applies before the first permitted deviation. This is why one boundary mark per shape is sufficient for the root calculation, not a claim that all shapes have a live corner mark.

Any update of a different eligible vertex leaves this boundary mark fixed. When the boundary mark fires, an unlocked east successor always continues the corner and is again the boundary mark. This is the case of an unfinished horizontal run. A newly unlocked north successor provides the optional first deviation, using its adaptive upper value. An initial north step is excluded because reflection is used to compare only paths starting east. If east is unavailable the corner is on the final column: it can continue only on a newly unlocked north successor, and there is no opportunity to deviate later. An unavailable required successor has probability zero. These rules use **newly** unlocked sites. An already eligible neighbor has an earlier growth parent.

## Layer-local indexing

Set $m=n+1$. Encode the row lengths from top to bottom as positions $j_r=r+\ell_r$, with $r=0,\ldots,m-1$, of $m$ one-bits in $2m$ slots, indexed from the low end. Each available move changes a one followed by a zero into a zero followed by a one. Values are processed in decreasing order of $\sum j_r-m(m-1)/2$, the area. Each update therefore reads exactly the next layer.

Split the mask into two $m$-bit halves. Precompute for each half its number of ones, sum of their positions, number of internal moves, and rank within the class of identical count and position sum. For fixed upper half $h$ and area $a$, the low half must have count $m-\#h$ and sum $a+m(m-1)/2-\operatorname{sum}(h)-m\#h$. This specifies one class uniquely. Concatenating those classes in upper-half order enumerates exactly the current layer and gives the shape offset by addition of the within-class rank.

For each low class keep prefix sums of low moves before each member, for each value of the adjacent high bit. This accounts for the move across the split. Adding the high half's internal count times the member's rank gives the relative offset of that shape's block of adaptive values. The program checks both layer indices, the total number $\binom{2m}{m}$ of shapes (including the terminal one), and the total $m\binom{2m-1}{m-1}$ of eligible tags, the latter obtained by fixing a movable adjacent bit pair.

Firing tag $j$ in low-to-high order removes it and installs its available north and east successors at the same location, in that order. All tags before it retain their indices, and all tags after it shift by the number of new tags minus one. No other positions change eligibility. The source code uses these two contiguous ranges to add the contributions for non-firing tags.

## Arithmetic and checks

Each nonnegative bound is an integer in units of $2^{-31}$ with the unit value $2^{31}$ fitting an unsigned 32-bit integer. Each sum and its possible round-up use unsigned 64-bit arithmetic, with at most 18 summands and at most 17 extra units for upward division. The adaptive and compulsory-deviation values round up after averaging. The fixed-corner lower value rounds down. These are deterministic enclosures. An adaptive choice at every live step can only increase the best success probability compared to a fixed path. A strict gap therefore simultaneously rules out every fixed noncorner path. The Python exact-rational calculations in the research package use their own shape and transition representation.

Compare the [pilot](../results/layers-pilot-layered.txt), [larger run](../results/layers-long-layered.txt), [final run](../results/layers-final-layered.txt), and [original implementation at the same scale](../results/layers-ref-layered.txt). All ten columns agree between the final and previous layered runs through $n=16$, and the first eight fields agree with the original implementation for $1\le n\le14$. At $n=15,16,17$ the layered runs give the following enclosures.

| $n$ | Total marked states | Corner lower numerator | Noncorner upper numerator | Denominator |
|---:|---:|---:|---:|---:|
| 15 | 4,808,643,120 | 245029 | 177409 | 2147483648 |
| 16 | 19,835,652,870 | 140992 | 102421 | 2147483648 |
| 17 | 81,676,217,700 | 81225 | 59232 | 2147483648 |

Reproduction from the problem directory, with assertions enabled:

~~~sh
mkdir -p build
g++ -std=c++17 -O3 -fopenmp -Wall -Wextra layered.cpp -o build/layered
python3 -B run_limited.py env OMP_NUM_THREADS=2 build/layered 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16
sed 's/Weight(1) << 55/Weight(1) << 31/' certify.cpp > build/reference31.cpp
g++ -std=c++17 -O3 -fopenmp build/reference31.cpp -o build/reference31
python3 -B run_limited.py env OMP_NUM_THREADS=2 build/reference31 1 2 3 4 5 6 7 8 9 10 11 12 13 14
~~~

The implementation actually allocates **two arrays at the largest layer size**, even when the two largest layers are not adjacent. At $n=16$ its values occupy 2,722,150,912 bytes; the recorded peak resident set was 2,673,788 KiB. The independent generating-function count in [independent_layers.py](../independent_layers.py) reproduces the $n=17$ maxima of 113,093,022 shapes and 1,046,657,461 marks. At $n=17$ these two arrays alone require 10,182,748,040 bytes (9.48 GiB). The coordinator's ten-thread run had a peak resident set of 9,972,088 KiB and elapsed time 10:07.75; it exceeded the original 6 GB session limit. It must not be repeated under that limit.

Only on a machine with **at least 12 GiB of available memory**, the $n=17$ calculation can be reproduced separately with the following command after building as above. It must not use `run_limited.py`, whose 5 GiB limit is for $n\le16$:

~~~sh
env OMP_NUM_THREADS=2 /usr/bin/time -v build/layered 17
~~~

The $n=15,16,17$ root values have not been independently recomputed by a second algorithm. A finite comparison cannot establish the all-size conjecture.
