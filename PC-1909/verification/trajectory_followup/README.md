# Follow-up: observable failure signatures in public AIRSS trajectories

This follow-up extends issue #17784 with a trajectory-level analysis of the public Cheon random-relaxation archive. It studies returned JSON frames and archived status strings. It does not contain the GNoME or UniMat failure trajectories, VASP OUTCARs, electronic SCF iteration histories or a new VASP run.

## SiO2_03 exploration and SiO2_04 validation

The discovery batch is SiO2_03, restricted to two SiO2 formula units, or six atoms. Its summary contains 12 explicit electronic-false, 12 selected clean and 12 selected ionic-limit paths. The 12 electronic-false records are all such explicitly labeled six-atom records in that batch. The clean and ionic-limit paths were chosen by a fixed SHA-256 ranking from 44 and 271 eligible records. Another 475 six-atom summary records are unresolved or have other labels and are not counted as either successes or explicit electronic failures.

After inspecting the discovery trajectory outputs, we selected two descriptive thresholds: (1) the maximum norm among finite atomic forces reaches max(10 eV/Å, twice the first-frame maximum), and (2) a periodic distance between two distinct atoms is less than 0.75 Å. These thresholds and the matching protocol were fixed before opening the validation trajectories. The validation batch is SiO2_04. It includes all 14 explicitly electronic-false six-atom records and 14 unique clean plus 14 unique ionic-limit controls selected from 47 and 257 eligible records respectively. Each control has the same composition and atom count and an initial cell volume within 5% of its electronic-false reference, with maximum observed difference 3.7525%. Three clean and ten ionic-limit controls also have the same reported initial space group. The remaining 473 six-atom records in that summary are unresolved or have other labels and are not assigned to the three categories here. All these eligibility counts condition on a recorded formula-unit field; the number of planned six-atom starts among rows with missing size or jobs absent from the summaries is unknown.

| Batch and terminal label | Valid paths | Force threshold ever | Force at least 5 returned frames before end | Short contact ever | Short contact at least 5 returned frames before end |
|---|---:|---:|---:|---:|---:|
| 03 electronic-false, discovery | 12 | 12 | 10 | 10 | 0 |
| 03 clean controls | 12 | 1 | 1 | 0 | 0 |
| 03 ionic-limit controls | 12 | 5 | 5 | 0 | 0 |
| 04 electronic-false, held out | 14 | 14 | 13 | 10 | 1 |
| 04 clean controls | 14 | 4 | 4 | 0 | 0 |
| 04 ionic-limit controls | 14 | 9 | 9 | 0 | 0 |

All 78 selected paths were downloaded and validated against their GCS object lengths and MD5 hashes, with local SHA-256 values recorded in the timestamped fetch logs. Of the 20 short-contact electronic-false paths in the two batches, force crossed its threshold first in 19 and in the same returned frame in one. The nearest contacting pairs were O–Si in nine, O–O in six and Si–Si in five paths. In 18 of the 20, the largest finite atomic-force norm at the first contact frame belongs to a site in the closest pair. These last two statistics are post hoc descriptions of the observed contacts.

The 04 force criterion is sensitive on these 14 records but also flags four ultimately clean controls and nine ionic-limit controls. The short-contact criterion is much later: three 04 events first appear in the final returned frame, six appear one to three frames before the end, and one appears 25 frames before the end. A returned frame count is not time to a failed SCF iteration. A clean SiO2_03 trajectory, 100444, triggered the separate frozen volume-oscillation rule at frame 641 and subsequently finished clean at frame 1325. Neither rule establishes a safe universal early-stop policy.

All 26 electronic-false messages also say the XML was malformed and only partial data were available. Seven of the 12 in 03 and ten of the 14 in 04 also report float overflow, and all 26 carry an ionic-true flag alongside the electronic-false flag. These fields must not be treated as a trustworthy ordering of SCF and ionic failures. One returned 03 force frame contains a non-finite component. The analysis records it and uses the maximum norm over complete finite atomic vectors as a lower bound, rather than silently treating the unknown component as finite. An independent checker found and reproduced the affected frame's first observed force crossing. The raw partially parsed frames may themselves be compromised, and they do not establish the first SCF failure.

## Paired Li15Si4 illustration

The frozen outcome-stratified sample has 23 default/POTIM 0.8 pairs, including 12 default ionic-limit to P clean, six clean/clean, four ionic-limit/ionic-limit and one clean/ionic-limit. An independent implementation confirms identical species ordering, lattice matrices and fractional coordinates in all 23 first archived frame pairs. The 12 selected recovery pairs did not trigger the frozen large-amplitude volume two-cycle rule in either branch.

For the reverse transition, Li15Si4_02_600044, the default branch ended clean at 181 frames and maximum force 0.009669 eV/Å. The 0.8 branch reached the 2,000-step cap, with a fixed-rule oscillation detected at frame 113 and terminal maximum force 0.917693 eV/Å. Its last 200 volumes alternate between means 421.872746 and 428.166023 Å³. Exploratory geometry shows a mean indexed periodic RMS displacement of 0.032417 Å at lag one versus 0.00001551 Å at lag two, and mean consecutive force-vector cosine -0.99999886. The paper's default and variant rows report different core counts, and first-frame identity does not prove that POTIM is the sole changed numerical detail.

An explicitly counterfactual replay of the 23 archived pairs restarts the default branch from the first frame if the P branch triggers the frozen rule. It would change 18 to 19 clean paths while charging 26,955 versus 25,249 ionic frames under a 2,000-frame per-start cap. This calculation was chosen after the reverse case was observed. It assumes deterministic path replay and ignores restart, SCF, wall-clock and core-hour costs. It is not evidence that the rule is safe on new inputs, especially in view of the SiO2 clean counterexample.

## Files and reproduction

- protocol.md, selection.csv and silica_protocol.md, silica_selection.csv fix the initial trajectory selections and volume rule.
- silica04_protocol.md and silica04_selection.csv fix the held-out validation. The v1 metadata-only matching attempt is retained separately.
- fetch.py, fetch_silica.py and fetch_silica04.py obtain only public GCS objects. The three fetch event files preserve attempts, object URLs, GCS generation IDs, byte lengths, MD5 and SHA-256 hashes.
- silica_explore.py, silica03_leads.py, silica04_analyze.py, contact_details.py and their outputs provide event-level measurements. label_audit_output.txt records overlapping status messages.
- check_contact_numpy.py is an independent vectorized implementation. It verified all 78 SiO2 paths through their first detected contact or end. After wrapping fractional coordinates it tests 27 images, and checks the reciprocal-vector bound needed to exclude all other periodic images. The largest bound in the checked frames is 0.59452745, below the 1.5 sufficiency threshold. Synthetic edge cases are in check_contact_synthetic.py.
- nonfinite_audit.py and the retained contact_independent_attempt1 files document the first failed independent run and its correction.
- check_output.txt records the complete local validation run. The official task has no machine checker.

Run from PC-1909 with Python 3 and NumPy. The first command verifies and supplies the SiO2 summaries. The next two copy the bundled Li15Si4 summaries. The fetchers then download 124 public trajectories.

    python3 -B verification/sequential_budget/fetch_inputs.py
    cp verification/li15_budget_independent/summaries/Li15Si4_02_summary.txt sources/raw/
    cp verification/paired/Li15Si4_02_p_summary.txt sources/raw/
    python3 -B verification/trajectory_followup/fetch.py
    python3 -B verification/trajectory_followup/fetch_silica.py
    python3 -B verification/trajectory_followup/fetch_silica04.py
    NP_PY=python3 sh verification/trajectory_followup/check.sh

The raw files are not redistributed here. The three fetchers append to their event logs and do not replace failed or missing sampled cases. The analyses use Python standard library; the independent contact checker uses NumPy. The current run used Python 3.10 and NumPy 2.0.1 with one numerical-library thread.
