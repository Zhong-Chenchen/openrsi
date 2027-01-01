#!/bin/sh
set -e
cd "$(dirname "$0")/../.."
export OMP_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
export MKL_NUM_THREADS=1
export PYTHONNOUSERSITE=1
if [ -z "$NP_PY" ]; then NP_PY=python3; fi
BASE=verification/trajectory_followup
STAGE="private-cache/trajectory-check-$(date -u +%Y%m%dT%H%M%SZ)-$$"
mkdir -p "$STAGE/expected"
for name in selection.csv silica_selection.csv silica04_selection.csv features.csv silica_features.csv silica04_features.csv contact_details.csv; do
    cp "$BASE/$name" "$STAGE/expected/$name"
done

run_case() {
    name=$1
    script=$2
    interpreter=$3
    if ! "$interpreter" -B "$BASE/$script" > "$STAGE/$name" 2> "$STAGE/$name.err"; then
        cat "$STAGE/$name.err" >&2
        return 1
    fi
    if ! cmp "$STAGE/$name" "$BASE/$name"; then
        echo "FAIL: $name differs from the recorded output" >&2
        return 1
    fi
    echo "PASS: $script matches $name"
    cat "$STAGE/$name"
}

run_case download_verification.txt verify_downloads.py python3
run_case selection_output.txt select_pairs.py python3
run_case silica_selection_output.txt select_silica.py python3
run_case silica04_selection_output.txt select_silica04.py python3
run_case metric_check.txt check_metric.py python3
run_case analysis_output.txt analyze.py python3
run_case identity_check.txt check_identity.py python3
run_case temporal_check.txt check_temporal.py python3
run_case policy_output.txt policy_replay.py python3
run_case counterexample_output.txt counterexample.py python3
run_case silica_output.txt analyze_silica.py python3
run_case silica_check.txt check_silica.py python3
run_case silica_explore_output.txt silica_explore.py python3
run_case silica03_leads_output.txt silica03_leads.py python3
run_case silica04_output.txt silica04_analyze.py python3
run_case matching_check.txt check_matching.py python3
run_case label_audit_output.txt audit_labels.py python3
run_case nonfinite_audit_output.txt nonfinite_audit.py python3
run_case contact_synthetic_check.txt check_contact_synthetic.py python3
run_case contact_details_output.txt contact_details.py python3
run_case contact_independent_check.txt check_contact_numpy.py "$NP_PY"
for name in selection.csv silica_selection.csv silica04_selection.csv features.csv silica_features.csv silica04_features.csv contact_details.csv; do
    cmp "$BASE/$name" "$STAGE/expected/$name"
    echo "PASS: generated $name matches recorded data"
done
echo 'TRAJECTORY FOLLOW-UP CHECK PASS'
