# Exploratory snapshot. Run one level above PC-1641. See log.md for interpretation.
from pathlib import Path
import math, json
for fn in ["base","fine60","halfdt"]:
 data=json.loads(Path("PC-1641/results/galerkin_tradeoff_"+fn+".json").read_text())
 w=data["window"]; a=data["parameters"]["alpha"]; M=w["M"]; A=w["A"]
 print(fn)
 for row in w["rows"]:
    lam=row["lambda"]; r=row["r"]; c=row["c"]; d=(row["e"]/2 + c+r-1)
    sd=[]
    for fac in (0,1):
        d0=w["D0_over_A"]; ellS=row["ell_S"]; ellB=row["ell_B"]
        c0=fac*8*a*M*M/A
        H=d0+lam-c0
        T=c+r-2*ellS-c0*r
        W=1+2*d-3*ellB-lam-c0*r*r
        def ok(m):
             return H*(W+3*m)>=max(T-2*m,0)**2
        lo,hi=0,1
        for _ in range(80):
            if ok((lo+hi)/2): hi=(lo+hi)/2
            else: lo=(lo+hi)/2
        sd.append(round(hi,6))
    print(row["K"],sd, round(row["directional_max_over_A"],6))
