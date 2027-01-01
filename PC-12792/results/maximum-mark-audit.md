# Audit of the maximum-mark calculation

This is a conditional count test for the common IBD proxy, not an official
constraint on the Akaho models. The 7--13 s window is applied independently
on each detector clock. The calibrated statistic uses the maximum reconstructed
energy in each detector and the random total number of marks in that window;
the two calibrated defective-uniform tails are combined. It is a different
test from the preceding all-ranks scan. Both were examined after observing the
data, and the starts were explored after observing them.

For each proxy template let S be its upper total signal mean, A its upper soft
signal mean, P its upper conditional soft fraction, and L its lower total
signal mean. For each fixed a in [0,1], the code uses
`soft - a*total <= min(A-a*L, max(P-a,0)*S)` **for that template** and then
takes the maximum over templates and the zero-signal point. Thus the order of
minimum and maximum gives an upper envelope for their convex hull; taking the
minimum of separate template maxima would generally be looser. For the IMB
stress variant the code derives lower supporting lines from the mandatory
per-bin rates and forms the maximum of the KII- and Baksan-implied lower bounds.
This is conditional on a common IBD proxy and overlapping signal fluence.
The no-IMB result corresponds to overlap 0 and is the appropriate default
when the exposure and relative clocks do not establish that overlap. The
0.5 and 1.0 variants require at least that fraction of the **signal fluence**
to be seen in IMB live time, not merely a fractional window overlap. They are
stress tests, not established IMB constraints.

The last-rank probability is evaluated by a Poisson sum in
`scripts/check_maximum_mark.py`, independently of the recurrence in
`scripts/maximum_mark.py`. With seed 127920127 the check probes 512 randomly
weighted proxy mixtures with randomly placed mandatory bin mass and spare
rate, including energies above the plotted range. The largest difference in
last-rank probability was 1.11e-16, and no total/soft/IMB or combined-bound
violation was seen. This finite test is a check, not a proof of global
coverage or of the proxy's applicability. Full output is in
`results/check-maximum-mark.txt`.

At the stated proxy assumptions and nominal backgrounds, the 1024-box
maximum-mark upper value without IMB is 0.0371264748 for the normal ordering
or the union of all templates, and 0.0122574283 for inverted ordering.
Replacing the background energy spectrum by a fully unknown one gives
0.0666161458; raising the total Baksan background to 0.1055 Hz while keeping
the assumed shape gives 0.0965785727. The start sensitivities at 6, 8 and 9 s
are 0.0565128950, 0.0984403490 and 0.0589302313. These are distinct
conditional analyses. A four-start Bonferroni upper is 0.1485058994 for the
maximum-mark statistic; allowing both the maximum-mark and rank-scan rules and
the four starts gives 0.2970117987 by the recorded union bound. The 7 s value
alone therefore does not establish a family-wide exclusion.

The outer slack parameter in `maximum_mark.py` is an **additional detected
signal mean per detector**, not a multiplicative flux uncertainty. Values
0.01, 0.025, 0.05, 0.10, 0.20 and 0.50 give no-IMB bounds 0.04081, 0.04546,
0.05361, 0.07142, 0.11270 and 0.26306. The baseline finite-figure envelope
already permits a full plotting unit per spectral bin and 0.1/s in the
separate total rate, with unassigned rate at arbitrary energies. Fine and
coarse total-intensity box checks give 0.037066 and 0.037370, respectively.
These checks do not cover a physical mismatch in the common-IBD proxy, or an
arbitrary additional cooling component with an unconstrained spectrum.
