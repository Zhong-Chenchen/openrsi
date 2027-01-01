# Result files

Final, cross-checked outputs:

- deletion/deletions.csv and deletion/summary.json: the exhaustive coordinator
  audit, matching the independent coordinator output byte for byte.
- published_baseline.json: separate-rung fixed-parameter baseline fits.
- intercept_final.json: a clean replay with matched-sample, fixed-flow-zHD
  comparisons. Its explicitly named zManticore legacy fields change flow
  redshifts and are sensitivity results only.
- one_per_host_hf_zHD.json: first-release-row-per-host comparison using the
  fixed Hubble-flow zHD convention.
- hierarchical_partial_id_v2.json: host-shared velocity and separate
  normalized selection-prior pressure calculations; not a calibrated joint
  posterior or physical confidence interval.

The remaining JSONs are preserved historical attempts and do not define the
final answer. In particular, intercept_replay.json,
intercept_replay_replay.json, and one_per_host_baseline.json contain the old
Hubble-flow-zCMB convention; hierarchical_partial_id.json precedes the final
selection-integral convention. intercept_replay_corrected.json contains
both the correct fixed-flow comparisons and now-retired exploratory
row-independent velocity/magnitude calculations. The main results are those
identified above and in submission/answer.md.
