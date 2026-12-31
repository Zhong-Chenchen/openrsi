"""Check the requested issue-template order, local links, and redaction."""
import json
from pathlib import Path
import re


HEADINGS = [
    "Problem", "Which open part does this address?",
    "Earlier submissions this builds on", "Result", "Claim", "Checker verdict",
    "Materials", "AI trajectory", "Sources used", "Tools used",
    "AI models and settings", "Harness", "Approximate AI working time",
    "Tokens or cost", "Contributors", "Notes", "Confirmation", "Credit consent",
]


def check_issue(path):
    issue = path.read_text()
    assert issue.startswith("# [PC-91649] Solution: ")
    assert re.findall(r"^### (.+)$", issue, re.MULTILINE) == HEADINGS
    assert issue.count("- [ ] ") == 4 and "- [x]" not in issue.lower()
    assert "no checking program for this problem" in issue
    assert "Chen Zhong | Wuhan University | | | solver" in issue
    print("PASS issue: title, 18 ordered fields, 4 unchecked confirmations")

def main():
    documents = [Path("README.md"), Path("log.md")]
    draft = Path("issue.md")
    if draft.exists():
        check_issue(draft)
        documents.append(draft)
    documents += sorted(Path("submission").glob("*.md"))
    missing = []
    for document in documents:
        for destination in re.findall(r"\]\(([^)]+)\)", document.read_text()):
            if destination.startswith(("https://", "http://", "#", "mailto:")):
                continue
            relative = destination.split("#", 1)[0]
            if relative and not (document.parent/relative).exists():
                missing.append((str(document), destination))
    assert not missing, missing
    print("PASS local Markdown links in", len(documents), "documents")

    private_prefix = "/"+"home/"
    checked = 0
    for extension in ("*.md", "*.txt", "*.json"):
        for path in Path(".").rglob(extension):
            if ".git" in path.parts:
                continue
            assert private_prefix not in path.read_text(), str(path)
            checked += 1
    print("PASS private home paths absent from", checked, "text artifacts")
    status = json.loads(Path("sources/dedup-final.json").read_text())
    found = {x["number"]: x for x in status["PC-91649"]["issues"]}
    assert "accepted" in found[16738]["labels"]
    print("PASS final public search records accepted issue 16738")
    print("PASS research-package checks")


if __name__ == "__main__":
    main()
