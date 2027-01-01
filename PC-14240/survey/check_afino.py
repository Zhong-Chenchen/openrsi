#!/usr/bin/env python3
"""Audit AFINO statistics from upstream CSV, independently of scraped HTML."""
import argparse
from collections import Counter
from datetime import datetime, timedelta
import csv
import hashlib
import json
from pathlib import Path
from scipy.stats import spearmanr

SHA = "9304f14cc40f02994c3e1f7d34922ad1144c40a4fa40053d379e8716ee8e0443"


def read_csv(path):
    with path.open(newline="",encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--master",type=Path,required=True)
    parser.add_argument("--html-csv",type=Path)
    parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    digest=hashlib.sha256(args.master.read_bytes()).hexdigest()
    if digest != SHA: raise ValueError("Source CSV hash mismatch")
    source=read_csv(args.master)
    chosen=[]
    for r in source:
        if not ("20110101" <= r["Date"] <= "20181231" and r["Instrument"] == "GOES" and
                r["Wavelength"] == "1-8A" and r["GOES_class"][:1] in ("M","X")):
            continue
        start=datetime.strptime(r["Date"]+r["Start_time"],"%Y%m%d%H%M%S")
        end=datetime.strptime(r["Date"]+r["End_time"],"%Y%m%d%H%M%S")
        if end<start: end+=timedelta(days=1)
        duration=int((end-start).total_seconds())
        if duration>=400:
            item=dict(r); item["duration"]=duration; chosen.append(item)
    detected=[r for r in chosen if r["Detection"]=="Yes" and r["period"]]
    period=[float(r["period"]) for r in detected]
    duration=[r["duration"] for r in detected]
    flux=[float(r["GOES_class"][1:]) * (10 if r["GOES_class"][0]=="X" else 1) for r in detected]
    result={"source_sha256":digest,"source_rows":len(source),"selected":len(chosen),
            "labels":dict(Counter(x["Detection"] for x in chosen)),
            "detected_with_period":len(detected),
            "spearman_period_duration":float(spearmanr(period,duration).statistic),
            "spearman_period_class":float(spearmanr(period,flux).statistic)}
    if args.html_csv:
        other=read_csv(args.html_csv)
        keys=["Date","Start_time","End_time"]
        def k(r): return tuple(r[x] for x in keys)
        master={k(r):r for r in source}
        if len(master)!=len(source): raise ValueError("Duplicate date/start/end keys in master")
        otherkeys=[(r["date"],r["start"],r["end"]) for r in other]
        if len(set(otherkeys))!=len(otherkeys):raise ValueError("Duplicate keys in HTML scrape")
        if set(master)!=set(otherkeys):
            raise AssertionError(f"Different event keys: source-only={len(set(master)-set(otherkeys))}, html-only={len(set(otherkeys)-set(master))}")
        mismatch=[]
        for a, key in zip(other,otherkeys):
            b=master[key]
            checks=[(a["class"],b["GOES_class"]),(a["instrument"],b["Instrument"]),
                    (a["waveband"],b["Wavelength"]),(a["detection"],b["Detection"]),
                    (a["period_s"],b["period"]),(a["flags"],b["Flags"])]
            if any(x!=y for x,y in checks): mismatch.append(key)
        if mismatch:raise AssertionError(f"Different event fields: {mismatch[:5]}")
        result["html_scrape_comparison"]={"events":len(other),"mismatched_keys_or_fields":0}
    text=json.dumps(result,indent=2)+"\n"
    if args.output:args.output.write_text(text,encoding="utf-8")
    print(text,end="")


if __name__=="__main__":main()
