# PC-1909 · Silica validation

This follow-up adds the trajectory analysis in verification/trajectory_followup/ to the previously published issue #17784. The principal result is the frozen SiO2_04 force and periodic-contact validation with same-chemistry, same-size, approximately volume-matched controls. The complete written derivation is verification/trajectory_followup/derivation.md, the inputs and limitations are in verification/trajectory_followup/README.md, and the full local check is verification/trajectory_followup/check_output.txt.

The two thresholds were chosen using the SiO2_03 discovery archive before the independent 04 trajectory sample was opened. All 26 selected electronic-false records report malformed partial XML, and no SCF iteration log is available. The observable first threshold crossing is not the first failed electronic or ionic step. The clean control false alarms and the weak lead time of the short-contact signal preclude a general early-stop guarantee.

[Paired Li–Si study](../verification/paired/README.md) · [Follow-up submission](../issue-followup.md)
