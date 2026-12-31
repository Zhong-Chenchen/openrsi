"""Read-only refresh of the public duplicate-check sources for PC-91649.

Only concise relevant metadata are retained. No credentials are used and no
third-party bulk data are saved. An unsuccessful source is reported as an
error, never as an empty result.
"""
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
import sys


SITE = "https://openrsi.foundation/openrsi-physics/"
GITHUB = "https://api.github.com/"
LABELS = ("PC-91649", "PC-091649")


def get(url):
    request = Request(url, headers={"User-Agent": "PC-91649-read-only-audit",
                                    "Accept": "application/json, text/html"})
    with urlopen(request, timeout=45) as response:
        return response.read()


def exact_label(x):
    return isinstance(x, str) and x.upper() in LABELS


def search_issues(query):
    params = urlencode({"q": "repo:OpenRSI-Foundation/physics-commons is:issue "+query,
                        "per_page": "100"})
    data = json.loads(get(GITHUB+"search/issues?"+params))
    return {"total_count": data["total_count"],
            "incomplete_results": data["incomplete_results"],
            "issues": [dict({k: x.get(k) for k in
                        ("number", "title", "state", "html_url", "updated_at")},
                        labels=[label["name"] for label in x.get("labels", [])])
                       for x in data["items"]]}


def main():
    result = {"checked_utc": datetime.now(timezone.utc).isoformat(), "sources": {}}

    def attempt(name, func):
        try:
            result["sources"][name] = {"ok": True, "data": func()}
        except Exception as exc:
            result["sources"][name] = {"ok": False, "error": str(exc)}
        print(name, json.dumps(result["sources"][name], ensure_ascii=False), flush=True)

    def page():
        data = get(SITE+"commons/p/PC-091649/")
        return {"bytes": len(data), "sha256": sha256(data).hexdigest(),
                "has_problem_label": b"PC-91649" in data}

    def contributions():
        data = json.loads(get(SITE+"data/commons_contributions.json"))
        return [{"issue": v.get("issue"), "problem": v.get("problem"),
                 "result": v.get("result"), "status": v.get("status"),
                 "url": v.get("url")} for v in data["solutions"].values()
                if exact_label(v.get("problem"))]

    def records():
        data = json.loads(get(SITE+"data/records/index.json"))
        return {"updated": data.get("updated"),
                "matches": [p for p in data["problems"] if exact_label(p.get("id"))]}

    def compact_results():
        data = json.loads(get(SITE+"data/commons/results.json"))
        return {"problem_entries": [p for p in data["problems"]
                                    if any(label in str(p).upper() for label in LABELS)]}

    def graph():
        data = json.loads(get(SITE+"data/records/graph.json"))
        return {"matching_thread_entries": [t for t in data.get("threads", [])
                if any(label in str(t).upper() for label in LABELS)]}

    def issue():
        data = json.loads(get(GITHUB+"repos/OpenRSI-Foundation/physics-commons/issues/16459"))
        comments = json.loads(get(data["comments_url"]))
        return {"number": data["number"], "title": data["title"],
                "state": data["state"], "updated_at": data["updated_at"],
                "comments": len(comments), "url": data["html_url"]}

    attempt("problem_page", page)
    attempt("accepted_solutions", contributions)
    attempt("records", records)
    attempt("results", compact_results)
    attempt("threads", graph)
    attempt("github_PC-91649_all_states", lambda: search_issues('"PC-91649"'))
    attempt("github_PC-091649_all_states", lambda: search_issues('"PC-091649"'))
    attempt("github_Bargmann_real_basis_all_states", lambda: search_issues('"Bargmann" "real"'))
    attempt("original_problem_issue", issue)
    result["all_sources_ok"] = all(x["ok"] for x in result["sources"].values())
    Path("sources/dedup-refresh.json").write_text(json.dumps(result, indent=2, ensure_ascii=False)+"\n")
    print("all_sources_ok", result["all_sources_ok"])
    return 0 if result["all_sources_ok"] else 1


if __name__ == "__main__":
    if sys.argv[1:] == ["--github-only"]:
        last = {"checked_utc": datetime.now(timezone.utc).isoformat(),
                "PC-91649": search_issues('"PC-91649"'),
                "PC-091649": search_issues('"PC-091649"')}
        Path("sources/dedup-final.json").write_text(json.dumps(last, indent=2)+"\n")
        print(json.dumps(last, indent=2))
    elif not sys.argv[1:]:
        raise SystemExit(main())
    else:
        raise SystemExit("usage: refresh_status.py [--github-only]")
