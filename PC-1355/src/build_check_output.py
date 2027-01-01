"""Assemble complete relevant verification logs into one review entry."""
from pathlib import Path


def main():
    files = [
        "results/takeover-replay-check.log",
        "results/takeover-sampler-check.log",
        "results/takeover-geometry-check.log",
        "results/baseline-coverage-audit.log",
        "results/age-cp-135510.log", "results/age-rp-135510.log",
        "results/age-cp-135511.log", "results/age-rp-135511.log",
        "results/final-data-audit.log", "results/lineage-audit.log",
        "results/tiled-bicrystal.log",
        "results/orientation-original.log", "results/orientation-replicate.log",
        "results/orientation-verified.log", "results/combine-age.log",
        "results/final-coverage-audit.log", "results/reanalysis-audit.log", "results/manifest-check.log",
        "results/aging-report.log", "results/form-audit.log",
        "results/duplicate-final.log", "results/duplicate-final.json",
        "results/review_relax.txt", "results/review_nulls.txt",
        "results/review_sizes.txt", "results/verify_review.txt",
    ]
    result = ["PC-1355: no checking program for this problem\n",
              "The following are complete local verification outputs, not an official verdict.\n"]
    for name in files:
        content = Path(name).read_text()
        if not content.strip():
            raise ValueError(f"empty verification output: {name}")
        result.append(f"\n===== {name} =====\n")
        result.append(content)
        if not content.endswith("\n"):
            result.append("\n")
    Path("check_output.txt").write_text("".join(result))
    print("Wrote check_output.txt with", len(files), "complete output sections")


if __name__ == "__main__":
    main()
