"""Check the solution draft against the 18-field Physics Commons form."""
import argparse
from pathlib import Path
import re


FIELDS = [
    "Problem", "Which open part does this address?", "Earlier submissions this builds on",
    "Result", "Claim", "Checker verdict", "Materials", "AI trajectory", "Sources used",
    "Tools used", "AI models and settings", "Harness", "Approximate AI working time",
    "Tokens or cost", "Contributors", "Notes", "Confirmation", "Credit consent",
]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--template", type=Path, help="optional cached official solution.yml")
    args = p.parse_args()
    text = Path("issue.md").read_text()
    lines = text.splitlines()
    assert lines[0].startswith("# [PC-1355] Solution: ")
    headings = re.findall(r"^### (.+)$", text, flags=re.MULTILINE)
    assert headings == FIELDS, (headings, FIELDS)
    assert text.count("- [ ]") == 4 and "- [x]" not in text.lower()
    assert "Chen Zhong | Wuhan University | | | solver" in text
    verdict = text.split("### Checker verdict\n", 1)[1].split("\n### ", 1)[0].strip()
    assert verdict == "no checking program for this problem"
    result = text.split("### Result\n", 1)[1].split("\n### ", 1)[0].strip()
    # Ignore decimal points before counting sentence-ending punctuation.
    sentence_text = re.sub(r"(?<=\d)\.(?=\d)", "", result)
    assert 1 <= len(re.findall(r"[.!?](?:\s|$)", sentence_text)) <= 3
    if args.template:
        import yaml
        template = yaml.safe_load(args.template.read_text())
        labels = [item["attributes"]["label"] for item in template["body"]
                  if "label" in item.get("attributes", {})]
        assert labels == FIELDS, (labels, FIELDS)
        print("Official cached solution.yml labels match all 18 headings")
    for path in ("submission/README.md", "submission/paper.md", "data/README.md",
                 "results/README.md", "README.md", "methods.md", "log.md"):
        assert Path(path).is_file(), path
    print("Title, 18 ordered fields, 1–3 result sentences, checker verdict, credit and four pending boxes passed")


if __name__ == "__main__":
    main()
