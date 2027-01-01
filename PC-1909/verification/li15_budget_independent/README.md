# Independent Li15Si4 audit replay

Run both commands from the project root. The five [public summary files](../li15_budget/coordination_README.md) are embedded in [summaries](summaries/) and the [paired archive](../paired/Li15Si4_02_p_summary.txt). The source audit checks their original hashes against [the baseline](../li15_budget/source_baseline.txt). Missing optional local provenance documents are identified in the header. The saved historical output includes those documents' original hashes.

    python -B verification/li15_budget_independent/audit_source.py
    python -B verification/li15_budget_independent/check_total_histogram.py

`audit_source.py` is a separate standard-library implementation of the matched-start Li15Si4 audit. `check_total_histogram.py` independently recomputes the total-budget oracle from a cost frequency table. Both replays match the copied coordination outputs byte for byte after local path normalization.

The analysis remains an archived ionic-step envelope and does not establish equal CPU, SCF or GNoME compute cost.
