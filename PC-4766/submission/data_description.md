# Data description and replay inputs

baseline_streams.csv is parsed from the original source archive streamprops-full1.tex and streamprops-full2.tex, with Sagittarius added from Section 3.1 of main.tex. It has 64 rows: 63 anchor pairs and one special Law (2010) Sagittarius pole. Distance and angular uncertainties are retained for the baseline propagation.

current_catalog.csv is derived from the pinned galstreams archive commit 6a304c05bea7f774390a11082ea127719e99b70a. galstreams_master_log.txt is the exact 217-row master log used to select the 141 On=1 names. The CSV includes each selected endpoint pair, reference year, InfoFlags, width and transformed pole (l,b).

All replay paths are relative to submission/; no parent research/ directory, absolute path, or issue file is required. Run:

python3 submission/reproduce.py --mc64 0 --mc141 0 --uncertainty-draws 2000
python3 submission/verification/independent_scan_check.py
python3 submission/verification/independent_bound_check.py
python3 submission/verification/counterexample_nonidentical.py
python3 submission/verification/conditional_longitude.py
python3 -B submission/verification/check_representatives.py
g++ -O3 -std=c++17 -o submission/verification/scan_mc submission/verification/scan_mc.cpp
submission/verification/scan_mc 2000

The exact source and archive hashes, request timestamps, and failed live-refresh commands are retained in source_audit.md and the round-12 request logs. Public references opened for this work are listed in README.md and issue.md.

The C++ calibration uses two independent with-replacement isotropic streams of 2,000 samples each (seeds 4766601 and 4766602), with no shared axes between repetitions. The conditional longitude test uses seed 4766603 and keeps projective absolute latitude while randomizing longitudes independently; its uniform-longitude assumption is an auxiliary null rather than a survey selection function.

The representative sensitivity calculation reads only current_catalog.csv (SHA-256 6c259b51191785489ebc63ae4e49ed3821ee4404e8e741311d1fffeb2dc86a9b). The verification/representative_sensitivity.json report includes the seven candidate projections, individual conditional hit probabilities, every ordered choice, extrema and the three-group mean control in each geometry. Its first choice uses the representatives in Asencio et al. §2. The group order is AAU, Cetus, Jhelum. Both the full-list longitude check and the representative calculation use verification/longitude_null.py. The independent checker recomputes poles and both probabilities directly.

The public reconstruction entry point is rebuild_inputs.py. Given either local paths or the fixed public URLs, it verifies SHA256 values 1a6ffc0afb0451f9d38fbc16ce16de4cbe516bca6094992946b0af2800b4243b (galstreams ZIP) and c04a82e667a7753d4f875efea50d99eded452ad64b4b64971bbec263e683bcc4 (Riley source), extracts only the required master log, selected ECSV summaries, two TeX tables and main.tex, validates ECSV columns and On uniqueness, normalizes Fjorm/Gjoll/Svol, writes an audit.json, and reproduces the committed CSV fields exactly (source_file uses an archive-member label). The raw archives are never copied to the output.

astropy_coordinate_audit.py is an independent latest-frame geometry check. Neither local Python environment imports astropy, so it does not claim an in-environment Astropy call. It reports the latest-frame rotation, all-axis angular differences, R/z sensitivity, Sagittarius treatment, and a 141-track comparison against the original ECSV pole tracks.
