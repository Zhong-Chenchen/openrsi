"""Check tied weighted quantiles and seed provenance against saved results."""

from hashlib import sha256
import json
from pathlib import Path
import tempfile

from london_2021_exact_bootstrap import (
    TOTAL_ORDERED_DRAWS,
    digest,
    discrete_quantile,
    validate_seed_metadata,
)


def expect_value_error(function, *args):
    try:
        function(*args)
    except ValueError:
        return
    raise AssertionError("Expected invalid metadata to be rejected")


def main():
    total = TOTAL_ORDERED_DRAWS
    tied = [{"estimates": [0.0], "weight": 1},
            {"estimates": [0.0], "weight": total - 1}]
    for numerator in (1, 39):
        assert discrete_quantile(tied, 0, numerator) == {
            "value": 0.0, "mass_below": 0, "mass_through": total, "denominator": total}

    middle_tie = [{"estimates": [1.0], "weight": total - 700000},
                  {"estimates": [0.0], "weight": 200000},
                  {"estimates": [-1.0], "weight": 100000},
                  {"estimates": [0.0], "weight": 400000}]
    assert discrete_quantile(middle_tie, 0, 1) == {
        "value": 0.0, "mass_below": 100000, "mass_through": 700000, "denominator": total}
    assert discrete_quantile(middle_tie, 0, 39) == {
        "value": 1.0, "mass_below": 700000, "mass_through": total, "denominator": total}

    Path(".cache").mkdir(exist_ok=True)
    directory = Path(tempfile.mkdtemp(prefix="seed-metadata-", dir=".cache"))
    source = directory / "input.txt"
    altered_source = directory / "altered_input.txt"
    source.write_text("original input\n")
    altered_source.write_text("changed input\n")
    metadata = {"type": "metadata", "reps": 500, "support": "common_stable",
                "block_count": 8, "draws_per_replicate": 8,
                "sources_sha256": {str(source): digest(source)}}
    validate_seed_metadata(metadata, [source])
    altered_metadata = dict(metadata, sources_sha256={str(source): digest(altered_source)})
    expect_value_error(validate_seed_metadata, altered_metadata, [source])
    altered_metadata = dict(metadata, block_count=7)
    expect_value_error(validate_seed_metadata, altered_metadata, [source])

    journal = Path("results/london_2021_exact_bootstrap.jsonl")
    summary_path = Path("results/london_2021_exact_bootstrap_full.json")
    rows = [json.loads(line) for line in journal.read_text().splitlines()]
    header, records = rows[0], rows[1:]
    summary = json.loads(summary_path.read_text())
    assert sha256(journal.read_bytes()).hexdigest() == summary["journal_sha256"]
    assert len(records) == 6435 and sum(row["weight"] for row in records) == total
    for index, name in enumerate(header["model_order"]):
        for numerator in (1, 39):
            expected = summary["quantiles"][name][str(numerator / 40)]
            assert discrete_quantile(records, index, numerator) == expected

    print(json.dumps({"tied_quantile_cases": 4, "metadata_cases": 3,
                      "saved_records": len(records), "saved_quantiles": 4,
                      "journal_sha256": sha256(journal.read_bytes()).hexdigest(),
                      "summary_sha256": sha256(summary_path.read_bytes()).hexdigest(),
                      "scope": "Boundary cases and saved values only; no model refits."}, indent=2))


if __name__ == "__main__":
    main()
