#!/usr/bin/env python3
"""Extract the 41-object table from the opened 2412.19665 source."""
from __future__ import annotations
import csv, re, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = ROOT / "data/raw/cosmo.tex"
OUT = ROOT / "data/agn_table.csv"

def pm(s: str):
    m = re.search(r"(-?\d+(?:\.\d+)?)\s*\\pm\s*(\d+(?:\.\d+)?)", s)
    if not m:
        raise ValueError(f"not pm: {s}")
    return float(m.group(1)), float(m.group(2))

def lag(s: str):
    m = re.search(r"(-?\d+(?:\.\d+)?)\s*\^\{\+?([0-9]+(?:\.[0-9]+)?)\}\s*_\{\-?([0-9]+(?:\.[0-9]+)?)\}", s)
    if not m:
        raise ValueError(f"not lag: {s}")
    return float(m.group(1)), float(m.group(2)), float(m.group(3))

def main():
    text = SRC.read_text()
    i = text.index(r"\label{tab:HalphaQSO}")
    j = text.index(r"\bottomrule\bottomrule", i)
    rows = []
    for line_no, line in enumerate(text[i:j].splitlines(), start=text[:i].count("\n")+1):
        if "&" not in line or not line.rstrip().endswith(r"\\"):
            continue
        if line.lstrip().startswith(("Object", r"\midrule")):
            continue
        fields = [x.strip() for x in line.rstrip().rstrip(r"\\").split("&")]
        if len(fields) != 9:
            continue
        # cosmo.tex contains a literal backslash before ``tnote`` (not a tab).
        # Strip the table footnote marker before name matching.
        name = re.sub(r"\\tnote\{[^}]*\}", "", fields[0]).strip()
        z = float(fields[1])
        fha, efha = pm(fields[2]); lha, elha = pm(fields[3])
        f5100, ef5100 = pm(fields[4]); l5100, el5100 = pm(fields[5])
        tha, tha_up, tha_dn = lag(fields[6]); thb, thb_up, thb_dn = lag(fields[7])
        rows.append(dict(name=name, z=z, logF_Ha=fha, elogF_Ha=efha, logL_Ha_printed=lha,
                         elogL_Ha_printed=elha, logF_5100=f5100, elogF_5100=ef5100,
                         logL_5100_printed=l5100, elogL_5100_printed=el5100,
                         tau_Ha=tha, tau_Ha_up=tha_up, tau_Ha_dn=tha_dn,
                         tau_Hb=thb, tau_Hb_up=thb_up, tau_Hb_dn=thb_dn,
                         source_line=line_no))
    assert len(rows) == 41, len(rows)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        w.writeheader(); w.writerows(rows)
    print(f"wrote data/agn_table.csv ({len(rows)} rows)")

if __name__ == "__main__":
    main()
