"""Read-only refresh of the relevant Commons and GitHub issue indexes.

Store only hashes and problem-matched metadata, rather than mirroring the
bulk data or unrelated issue text.  The two GitHub queries include all states.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import urllib.parse
import urllib.request


BASE = "https://openrsi.foundation/openrsi-physics/"
LABEL = re.compile(r"(?<![\w-])PC-(?:00)?1355(?!\d)", re.IGNORECASE)
SOURCE = re.compile(r"2307\.09327", re.IGNORECASE)


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "PC1355-read-only-research"})
    with urllib.request.urlopen(request, timeout=60) as response:
        body = response.read()
    return json.loads(body), hashlib.sha256(body).hexdigest()


def select_object(value):
    text = json.dumps(value, ensure_ascii=False)
    return bool(LABEL.search(text) or SOURCE.search(text))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    endpoints = {
        "accepted": BASE + "data/commons_contributions.json",
        "index": BASE + "data/records/index.json",
        "graph": BASE + "data/records/graph.json",
        "results": BASE + "data/commons/results.json",
    }
    output = {"checked_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
              "endpoints": {}, "github": {}}
    for name, url in endpoints.items():
        data, sha = fetch(url)
        if name == "accepted":
            matches = [{"number": k, "problem": v.get("problem"), "url": v.get("url"),
                        "title": v.get("title")} for k, v in data["solutions"].items()
                       if select_object(v)]
        elif name == "index":
            matches = [v for v in data["problems"] if select_object(v)]
        elif name == "graph":
            matches = [v for section in ("threads", "edges") for v in data[section]
                       if select_object(v)]
        else:
            matches = [v for v in data["rows"] if select_object(v)]
        output["endpoints"][name] = {"url": url, "sha256": sha,
                                     "matches": matches}
        print(name, "matches", len(matches), flush=True)
    for term in ("PC-1355", "PC-001355", '"2307.09327"'):
        query = 'repo:OpenRSI-Foundation/physics-commons is:issue ' + ('"'+term+'"' if term[0] != '"' else term)
        url = "https://api.github.com/search/issues?" + urllib.parse.urlencode({"q": query, "per_page": 100})
        data, sha = fetch(url)
        if data.get("incomplete_results") or data["total_count"] > len(data["items"]):
            raise ValueError("GitHub search incomplete or exceeds one page")
        matches = [{k: item.get(k) for k in ("number", "title", "state", "html_url", "updated_at")}
                   for item in data["items"] if select_object(item.get("title", "") + "\n" + (item.get("body") or ""))]
        output["github"][term] = {"url": url, "sha256": sha,
                                  "search_hits": data["total_count"], "matches": matches}
        print("github", term, "search hits", data["total_count"], "literal matches", len(matches), flush=True)
    args.out.write_text(json.dumps(output, indent=2, ensure_ascii=False) + "\n")
    print("Read-only duplicate refresh completed", flush=True)


if __name__ == "__main__":
    main()
