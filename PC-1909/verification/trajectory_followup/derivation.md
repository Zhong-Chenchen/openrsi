# Definitions and checks for the trajectory follow-up

## Status and fixed populations

For each selected summary line, clean means an empty message with an energy and step count. Ionic-limit means the summary explicitly contains both electronic convergence true and ionic convergence false. Electronic-false means the summary explicitly contains electronic convergence false. These are archive labels, not a reconstructed order of the solver's internal events. Every selected electronic-false line in the six-atom SiO2_03 and SiO2_04 populations also says the XML was malformed and partial data were returned. The same lines carry an ionic-true flag. The 03/04 counts of float-overflow messages are 7/12 and 10/14.

The SiO2_03 sample has all 12 explicit electronic-false rows and 12 preselected rows from each comparison status. Thresholds for force and contact were then chosen from this discovery analysis. The SiO2_04 validation includes all 14 explicit electronic-false rows and one unique control of each comparison status per failure. All cells have two SiO2 formula units. Control choice, a 5% volume caliper, tie-breaking and nonreplacement are fixed in silica04_protocol.md and silica04_selection.csv before opening the SiO2_04 paths. The original no-caliper proposal and its metadata-only selection remain as v1. The actual final 04 matching has 42 distinct paths and maximum volume difference 3.7525%. Equal composition, cell size and similar cell volume do not make the random structures identical.

The phrase "before selecting" in the frozen v2 protocol refers to the final v2 cohort. The retained v1 candidate cohort had already been constructed from summary metadata and was replaced after its 47.2% maximum volume mismatch was seen. No SiO2_04 trajectory JSON had been opened at either selection point.

## Observable events

Let F_t be the maximum Euclidean norm among atomic force vectors whose three components are finite. If any component is missing or non-finite, F_t is a lower bound for the unknown true maximum. The force event is the first returned frame t where F_t >= max(10 eV/Å, 2 F_1). If F_1 is not fully finite the initial threshold is unknown. If any earlier frame has non-finite components, an earlier crossing cannot be excluded. One discovery trajectory contains such a frame at its observed event, with no earlier non-finite frame. The separate non-finite audit records it.

For lattice row vectors a_1,a_2,a_3 and fractional site difference d, the contact event is the first returned frame where a pair of distinct sites has

    min over n in Z^3  ||sum_i (d_i+n_i) a_i|| < 0.75 Å.

The direct implementation uses reciprocal vectors b_i satisfying a_i · b_j = delta_ij. If a candidate Cartesian vector has norm below r=0.75 Å, Cauchy–Schwarz requires |d_i+n_i| < r ||b_i||. This bounds each integer n_i in a finite interval. The implementation checks all integers in these intervals and marks a frame indeterminate if the lattice is degenerate or the candidate count exceeds its fixed cap. No validation trajectory had an indeterminate frame before its first contact or end.

The independent NumPy implementation first wraps d_i into [-0.5,0.5], tests n_i in {-1,0,1}, and checks r||b_i|| < 1.5 at each frame. An excluded integer has |d_i+n_i| >= 1.5 and cannot yield a contact under that checked bound. The maximum observed bound was 0.59452745. It reproduced all 78 first force and contact events; its first version exposed the NaN handling issue, and both the failure and correction are retained.

For any event first seen at t in a trajectory with N returned frames, the reported lead is N-t. It is not the number of steps before the first failed SCF iteration, which is unavailable. For the 04 electronic-false group, force lead is at least 5 for 13/14 and at least 10 for 11/14. Contact lead is at least 5 for 1/14. The 04 clean and ionic-limit controls show force events in 4/14 and 9/14 respectively, so a force threshold alone does not certify impending failure.

## Frozen volume rule and restart replay

For a window of L returned cell volumes, use the same indices i=3,...,L in both sums:

    A1 = mean |V_i - V_(i-1)|
    A2 = mean |V_i - V_(i-2)|.

The fixed criterion is A1/mean(V) >= 0.001 and A2/A1 <= 0.25. The first detected 100-frame window is the first window satisfying it. The tail uses min(200, floor(N/2)) frames and needs at least 20. A short trajectory is not a negative observation for a window it cannot support. The fixed rule flags SiO2_03_100444 at frame 641 although it terminates clean at frame 1325, demonstrating that the observable is not a general early-stop certificate.

In Li15Si4_02_600044 the same rule flags the P branch at frame 113. A counterfactual restart of the separately archived default branch from the identical first frame would use 113+181=294 ionic steps within the 2000-step cap. This calculation assumes replay of the observed paths, counts each restarted frame and was formulated after the pair was inspected. It does not claim a mid-trajectory continuation or equal core-hours.

## Scope

The held-out batch confirms the two specified observed associations within its selected archive records. The controls were chosen after summary outcomes were known, and only three clean controls share the failure's initial space group. The electronic-false group excludes unresolved messages. No rate over all planned GNoME starts, causal intervention, actual first SCF failure, CPU cost or operational safety guarantee follows from these data. In particular, physically extreme final frames in malformed XML-derived trajectories may reflect parsing or numerical artifacts.
