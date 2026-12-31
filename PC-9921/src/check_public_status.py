"""Read-only, time-stamped recheck of the official public records and issues."""
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import re
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://openrsi.foundation/openrsi-physics/"
PATTERN = re.compile(r"(?<![\w-])PC-0*9921(?!\d)", re.I)
RUN_ID = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")


def read(url, name):
    req = Request(url, headers={"User-Agent":"PC-9921-public-record-review"})
    with urlopen(req, timeout=120) as f:
        raw = f.read()
    # Preserve the raw public response locally; only the small summary is committed.
    target = ROOT/"sources"/"status-refresh"/RUN_ID/(name+".json")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(raw)
    return json.loads(raw), hashlib.sha256(raw).hexdigest()


def main():
    now = datetime.now(timezone.utc).isoformat()
    accepted, ah = read(SITE+"data/commons_contributions.json","accepted")
    index, ih = read(SITE+"data/records/index.json","index")
    graph, gh = read(SITE+"data/records/graph.json","graph")
    results, rh = read(SITE+"data/commons/results.json","results")
    ids = {"PC-9921","PC-009921"}
    solutions = [x for x in accepted["solutions"].values() if x.get("problem") in ids]
    records = [x for x in index["problems"] if x.get("id") in ids]
    problem_indices = [i for i,p in enumerate(results["problems"]) if p[0] in ids]
    rows = [row for row in results["rows"] if row[1] in problem_indices]
    issues = []
    counts = {}
    hashes = {"accepted":ah,"index":ih,"graph":gh,"results":rh}
    for token in ("PC-9921","PC-009921","Early-warning skill of a noise-driven tipping"):
        query = 'repo:OpenRSI-Foundation/physics-commons is:issue "'+token+'"'
        url = "https://api.github.com/search/issues?"+urlencode({"q":query,"per_page":100})
        label = "github-"+str(len(counts)+1)
        hit, hashes[label] = read(url,label)
        if hit["incomplete_results"] or hit["total_count"] > 100:
            raise RuntimeError("Incomplete GitHub query: "+token)
        counts[token] = hit["total_count"]
        for issue in hit["items"]:
            text = issue.get("title","")+"\n"+(issue.get("body") or "")
            if PATTERN.search(text) or token.startswith("Early-warning"):
                issues.append({k:issue[k] for k in ("number","title","html_url","state","updated_at")})
    issues = list({v["number"]:v for v in issues}.values())
    issue_ids = {r[0] for r in rows}
    edges = [edge for edge in graph["edges"] if edge[0] in issue_ids or edge[1] in issue_ids]
    report = {"checked_utc":now,"accepted":solutions,"record_index":records,
              "short_result_rows":rows,"thread_edges":edges,"github_query_counts":counts,
              "matching_github_issues":issues,"source_sha256":hashes}
    (ROOT/"results/public-status.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report,indent=2))
    if solutions or records or rows or edges or issues:
        print("ATTENTION: inspect matching materials before claiming novelty")
    else:
        print("PASS: no exact problem matches in accepted results, records, threads or all-state issue searches")


if __name__ == "__main__":
    main()
